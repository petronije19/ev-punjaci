"""Inspect the actual local S3 website, object types and public read policy."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import json
import urllib.request

import boto3

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
s3 = boto3.client('s3', **options)
bucket = 'ev-chargers-web-local'
assert s3.get_bucket_website(Bucket=bucket)['IndexDocument']['Suffix'] == 'index.html'
policy = json.loads(s3.get_bucket_policy(Bucket=bucket)['Policy'])
assert len(policy['Statement']) == 1
statement = policy['Statement'][0]
assert statement['Effect'] == 'Allow'
assert statement['Principal'] == '*'
assert statement['Action'] == 's3:GetObject'
assert statement['Resource'] == f'arn:aws:s3:::{bucket}/*'
print('website index and public GetObject-only policy verified')
for name, mime in (
    ('index.html', 'text/html'), ('style.css', 'text/css'),
    ('app.js', 'text/javascript'), ('charger-view.js', 'text/javascript'),
):
    result = s3.head_object(Bucket=bucket, Key=name)
    assert result['ContentType'].startswith(mime), result['ContentType']
    request = urllib.request.Request(
        'http://localhost:4566/' + name,
        headers={'Host': bucket + '.s3-website.localhost:4566'},
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        assert response.status == 200
        assert response.headers['Content-Type'].startswith(mime)
        print(name, response.status, response.headers['Content-Type'], len(response.read()))
print('S3 website verified on MiniStack; no real-AWS deployment')
