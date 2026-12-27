"""Check the deployed HTTP API through its real MiniStack host routing."""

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
    if not (status == 200):
        raise RuntimeError("Verification failed at original line 52")
    if not (header(headers, 'Access-Control-Allow-Origin') == origin):
        raise RuntimeError("Verification failed at original line 53")
    if not (body['town'] == 'beograd' and body['townLabel'] == 'Beograd'):
        raise RuntimeError("Verification failed at original line 54")
    ids = sorted(i['chargerId'] for i in body['chargers'])
    if not (body['count'] == len(ids) and ids):
        raise RuntimeError("Verification failed at original line 56")
    digest = hashlib.sha256(json.dumps(ids).encode()).hexdigest()
    print('GET', town, 'status', status, 'count', len(ids), 'id_hash', digest)
    results.append(ids)
if not (results[0] == results[1] == results[2]):
    raise RuntimeError("Verification failed at original line 60")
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
if not (results[0] == expected):
    raise RuntimeError("Verification failed at original line 71")
print('independent complete table Scan', len(items), 'Beograd IDs', len(expected))
status, headers, body = request({'town': 'Palilula'})
if not (status == 400 and body['code'] == 'AMBIGUOUS_TOWN'):
    raise RuntimeError("Verification failed at original line 74")
if not ('Beogradu' in body['message'] and 'Nišu' in body['message']):
    raise RuntimeError("Verification failed at original line 75")
print('Palilula', status, body)
status, _, body = request({})
if not (status == 400):
    raise RuntimeError("Verification failed at original line 78")
print('missing town', status, body)
status, _, body = request({'town': 'Nepostojeći grad'})
if not (status == 200 and body['count'] == 0 and body['chargers'] == []):
    raise RuntimeError("Verification failed at original line 81")
print('unknown town', status, 'count', body['count'])
status, headers, _ = request({'town': 'Beograd'}, request_origin='https://example.org')
if not (status == 200):
    raise RuntimeError("Verification failed at original line 84")
if not (header(headers, 'Access-Control-Allow-Origin') is None):
    raise RuntimeError("Verification failed at original line 85")
print('disallowed origin: no Access-Control-Allow-Origin')
status, headers, _ = request({}, method='OPTIONS', extra={
    'Access-Control-Request-Method': 'GET',
    'Access-Control-Request-Headers': 'content-type',
})
if not (status in (200, 204)):
    raise RuntimeError("Verification failed at original line 91")
if not (header(headers, 'Access-Control-Allow-Origin') == origin):
    raise RuntimeError("Verification failed at original line 92")
methods = header(headers, 'Access-Control-Allow-Methods')
if not ('GET' in methods and 'POST' not in methods and '*' not in methods):
    raise RuntimeError("Verification failed at original line 94")
print('preflight', status, 'origin', origin, 'methods', methods)
print('CORS verified as HTTP headers; browser/UI verification belongs to stage5')

status, _, body = request({'all': 'true'})
if not (status == 200 and body['townLabel'] == 'Cela Srbija'):
    raise RuntimeError("Verification failed at original line 99")
if not (body['count'] == len(items)):
    raise RuntimeError("Verification failed at original line 100")
if not (sorted(i['chargerId'] for i in body['chargers']) == sorted(i['chargerId'] for i in items)):
    raise RuntimeError("Verification failed at original line 101")
unknown = {i['chargerId'] for i in items if not i.get('town')}
if not (unknown <= {i['chargerId'] for i in body['chargers']}):
    raise RuntimeError("Verification failed at original line 103")
print('national Scan vs API IDs identical, count', body['count'], 'unknown town', len(unknown))
