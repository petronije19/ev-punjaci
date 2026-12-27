"""One actual invocation must produce one completion event in MiniStack logs."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import base64
import json
import time

import boto3

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
started = int(time.time() * 1000)
response = boto3.client('lambda', **options).invoke(
    FunctionName='ev-chargers-local-syncChargers', LogType='Tail', Payload=b'{}')
result = json.loads(response['Payload'].read())
assert not response.get('FunctionError'), result
print('sync result', result)
logs = boto3.client('logs', **options).filter_log_events(
    logGroupName='/aws/lambda/ev-chargers-local-syncChargers', startTime=started,
)['events']
completion = [e for e in logs if 'sync_complete trigger=manual' in e['message']]
assert len(completion) == 1, [e['message'] for e in logs]
print('completion events', len(completion))
print(completion[0]['message'].strip())
