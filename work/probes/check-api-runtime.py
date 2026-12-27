"""Check the deployed HTTP API through its real MiniStack host routing."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import hashlib
import json
import urllib.error
import urllib.parse
import urllib.request

import boto3

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
client = boto3.client('apigatewayv2', **options)
api = next(a for a in client.get_apis()['Items']
           if a['Name'] == 'local-ev-chargers')
api_id = api['ApiId']
origin = 'http://ev-chargers-web-local.s3-website.localhost:4566'
print('api_id', api_id)
print('api_url', f'http://{api_id}.execute-api.localhost:4566/chargers')
print('cors_config', json.dumps(api.get('CorsConfiguration')))


def request(parameters, *, request_origin=origin, method='GET', extra=None):
    query = urllib.parse.urlencode(parameters)
    headers = {'Host': f'{api_id}.execute-api.localhost:4566',
               'Origin': request_origin}
    headers.update(extra or {})
    req = urllib.request.Request(
        'http://localhost:4566/chargers?' + query,
        headers=headers, method=method,
    )
    try:
        response = urllib.request.urlopen(req, timeout=15)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        raw = response.read()
        body = json.loads(raw) if raw else None
        return response.status, dict(response.headers), body


def header(headers, name):
    return next((v for k, v in headers.items() if k.lower() == name.lower()), None)


results = []
for town in ('Beograd', 'Београд', 'Zemun'):
    status, headers, body = request({'town': town})
    assert status == 200, (status, body)
    assert header(headers, 'Access-Control-Allow-Origin') == origin, headers
    assert body['town'] == 'beograd' and body['townLabel'] == 'Beograd'
    ids = sorted(i['chargerId'] for i in body['chargers'])
    assert body['count'] == len(ids) and ids
    digest = hashlib.sha256(json.dumps(ids).encode()).hexdigest()
    print('GET', town, 'status', status, 'count', len(ids), 'id_hash', digest)
    results.append(ids)
assert results[0] == results[1] == results[2]
table = boto3.resource('dynamodb', **options).Table('chargers-local')
items = []
arguments = {}
while True:
    page = table.scan(**arguments)
    items.extend(page['Items'])
    if not page.get('LastEvaluatedKey'):
        break
    arguments['ExclusiveStartKey'] = page['LastEvaluatedKey']
expected = sorted(i['chargerId'] for i in items if i.get('town') == 'beograd')
assert results[0] == expected
print('independent complete table Scan', len(items), 'Beograd IDs', len(expected))
status, headers, body = request({'town': 'Palilula'})
assert status == 400 and body['code'] == 'AMBIGUOUS_TOWN'
assert 'Beogradu' in body['message'] and 'Nišu' in body['message']
print('Palilula', status, body)
status, _, body = request({})
assert status == 400
print('missing town', status, body)
status, _, body = request({'town': 'Nepostojeći grad'})
assert status == 200 and body['count'] == 0 and body['chargers'] == []
print('unknown town', status, 'count', body['count'])
status, headers, _ = request({'town': 'Beograd'}, request_origin='https://example.org')
assert status == 200
assert header(headers, 'Access-Control-Allow-Origin') is None, headers
print('disallowed origin: no Access-Control-Allow-Origin')
status, headers, _ = request({}, method='OPTIONS', extra={
    'Access-Control-Request-Method': 'GET',
    'Access-Control-Request-Headers': 'content-type',
})
assert status in (200, 204), status
assert header(headers, 'Access-Control-Allow-Origin') == origin, headers
methods = header(headers, 'Access-Control-Allow-Methods')
assert 'GET' in methods and 'POST' not in methods and '*' not in methods
print('preflight', status, 'origin', origin, 'methods', methods)
print('CORS verified as HTTP headers; browser/UI verification belongs to stage5')

status, _, body = request({'all': 'true'})
assert status == 200 and body['townLabel'] == 'Cela Srbija'
assert body['count'] == len(items)
assert sorted(i['chargerId'] for i in body['chargers']) == sorted(i['chargerId'] for i in items)
unknown = {i['chargerId'] for i in items if not i.get('town')}
assert unknown <= {i['chargerId'] for i in body['chargers']}
print('national Scan vs API IDs identical, count', body['count'], 'unknown town', len(unknown))
