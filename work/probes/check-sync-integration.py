"""Exercise real MiniStack DynamoDB without changing the application table."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import sys
import types

import boto3

package = types.ModuleType('functions')
package.__path__ = ['/tmp/ev-chargers-functions']
sys.modules['functions'] = package
from functions.sync_chargers import synchronize

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
dynamo = boto3.resource('dynamodb', **options)
table = dynamo.create_table(
    TableName='ev-chargers-sync-integration-probe',
    KeySchema=[{'AttributeName': 'chargerId', 'KeyType': 'HASH'}],
    AttributeDefinitions=[{'AttributeName': 'chargerId', 'AttributeType': 'S'}],
    BillingMode='PAY_PER_REQUEST',
)


def row(identifier):
    return {'ID': identifier, 'AddressInfo': {
        'Town': 'Zemun', 'Latitude': 44.81, 'Longitude': 20.46}}


try:
    print('initial', synchronize(table, [row(i) for i in range(1, 6)]))
    original = table.scan()['Items']
    for rows in ([], [row(1)], [row(1), None]):
        try:
            synchronize(table, rows)
            raise AssertionError('Unsafe import accepted')
        except ValueError:
            assert table.scan()['Items'] == original
            print('rejected before mutation', len(rows), 'rows')
    broken = {'ID': 5, 'AddressInfo': {}}
    result = synchronize(table, [row(i) for i in range(1, 5)] + [broken])
    assert result['preserved'] == 1 and len(table.scan()['Items']) == 5
    print('protected invalid known ID', result)
    result = synchronize(table, [row(i) for i in range(2, 6)])
    assert result['deleted'] == 1 and len(table.scan()['Items']) == 4
    print('exact20percent drop accepted; absent deleted after writes', result)
finally:
    table.delete()
    print('owned probe table removed; chargers-local untouched')
