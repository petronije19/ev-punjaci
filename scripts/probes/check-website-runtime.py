"""Inspect the actual local S3 website, object types and public read policy."""

import json
import urllib.request

import boto3

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
s3 = boto3.client('s3', **options)
bucket = 'ev-chargers-web-local'
if not (s3.get_bucket_website(Bucket=bucket)['IndexDocument']['Suffix'] == 'index.html'):
    raise RuntimeError("Verification failed at original line 15")
policy = json.loads(s3.get_bucket_policy(Bucket=bucket)['Policy'])
if not (len(policy['Statement']) == 1):
    raise RuntimeError("Verification failed at original line 17")
statement = policy['Statement'][0]
if not (statement['Effect'] == 'Allow'):
    raise RuntimeError("Verification failed at original line 19")
if not (statement['Principal'] == '*'):
    raise RuntimeError("Verification failed at original line 20")
if not (statement['Action'] == 's3:GetObject'):
    raise RuntimeError("Verification failed at original line 21")
if not (statement['Resource'] == f'arn:aws:s3:::{bucket}/*'):
    raise RuntimeError("Verification failed at original line 22")
print('website index and public GetObject-only policy verified')
for name, mime in (
    ('index.html', 'text/html'), ('style.css', 'text/css'),
    ('app.js', 'text/javascript'), ('charger-view.js', 'text/javascript'),
):
    result = s3.head_object(Bucket=bucket, Key=name)
    if not (result['ContentType'].startswith(mime)):
        raise RuntimeError("Verification failed at original line 29")
    request = urllib.request.Request(
        'http://localhost:4566/' + name,
        headers={'Host': bucket + '.s3-website.localhost:4566'},
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        if not (response.status == 200):
            raise RuntimeError("Verification failed at original line 35")
        if not (response.headers['Content-Type'].startswith(mime)):
            raise RuntimeError("Verification failed at original line 36")
        print(name, response.status, response.headers['Content-Type'], len(response.read()))
print('S3 website verified on MiniStack; no real-AWS deployment')
