"""Compare the deployed detail endpoint with the actual primary-key item."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import json
import urllib.error
import urllib.request

import boto3

from decimal import Decimal

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
api = next(a for a in boto3.client('apigatewayv2', **options).get_apis()['Items']
           if a['Name'] == 'local-ev-chargers')
table = boto3.resource('dynamodb', **options).Table('chargers-local')
items = []
arguments = {}
while True:
    page = table.scan(**arguments)
    items.extend(page['Items'])
    if not page.get('LastEvaluatedKey'):
        break
    arguments['ExclusiveStartKey'] = page['LastEvaluatedKey']
assert items


def request(identifier):
    req = urllib.request.Request(
        'http://localhost:4566/chargers/' + identifier,
        headers={'Host': api['ApiId'] + '.execute-api.localhost:4566',
                 'Origin': 'http://ev-chargers-web-local.s3-website.localhost:4566'})
    try:
        response = urllib.request.urlopen(req, timeout=15)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return response.status, json.load(response)


identifier = sorted(i['chargerId'] for i in items)[0]
status, body = request(identifier)
print('existing ID', identifier, 'HTTP', status)
assert status == 200
stored = table.get_item(Key={'chargerId': identifier}, ConsistentRead=True)['Item']
assert body['charger'] == json.loads(json.dumps(stored, default=float))
print('API detail equals complete stored item; connection count', len(stored.get('connections', [])))
for identifier, expected in [('invalid', 400), ('0', 400),
                              (str(max(int(i['chargerId']) for i in items) + 1), 404)]:
    status, body = request(identifier)
    print('ID', identifier, 'HTTP', status)
    assert status == expected and body.get('message')
print('detail API verified on MiniStack, not real AWS')
