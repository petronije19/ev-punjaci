"""Repeat the course pagination trap on an owned disposable table."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import sys
import types

import boto3

package = types.ModuleType('functions')
package.__path__ = ['/tmp/ev-chargers-functions']
sys.modules['functions'] = package
from functions.sync_chargers import _existing_ids
from functions.get_chargers import query_chargers

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
dynamo = boto3.resource('dynamodb', **options)
table = dynamo.create_table(
    TableName='ev-chargers-pagination-probe',
    BillingMode='PAY_PER_REQUEST',
    KeySchema=[{'AttributeName': 'chargerId', 'KeyType': 'HASH'}],
    AttributeDefinitions=[{'AttributeName': 'chargerId', 'AttributeType': 'S'},
                          {'AttributeName': 'town', 'AttributeType': 'S'}],
    GlobalSecondaryIndexes=[{
        'IndexName': 'TownIndex',
        'KeySchema': [{'AttributeName': 'town', 'KeyType': 'HASH'}],
        'Projection': {'ProjectionType': 'ALL'},
    }],
)
try:
    with table.batch_writer() as writer:
        for i in range(3000):
            writer.put_item(Item={
                'chargerId': str(i), 'town': 'beograd', 'padding': 'x' * 700,
            })
    page = table.scan(ProjectionExpression='chargerId', ConsistentRead=True)
    print('single Scan returned', len(page['Items']),
          'hasLastEvaluatedKey', bool(page.get('LastEvaluatedKey')))
    ids = _existing_ids(table)
    assert len(ids) == 3000
    print('production paginated Scan IDs', len(ids))
    arguments = dict(IndexName='TownIndex', KeyConditionExpression='town = :town',
                     ExpressionAttributeValues={':town': 'beograd'})
    ids = set()
    pages = 0
    while True:
        page = table.query(**arguments)
        pages += 1
        print('Query page', pages, 'returned', len(page['Items']))
        ids.update(i['chargerId'] for i in page['Items'])
        if not page.get('LastEvaluatedKey'):
            break
        arguments['ExclusiveStartKey'] = page['LastEvaluatedKey']
    assert len(ids) == 3000 and pages > 1
    print('paginated Query IDs', len(ids), 'pages', pages)
    actual = query_chargers(table, 'beograd')
    assert len(actual) == 3000
    assert {i['chargerId'] for i in actual} == ids
    print('production API query_chargers returned', len(actual))
finally:
    table.delete()
    print('owned probe table removed; application cache untouched')
