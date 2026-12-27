"""Read deployed settings and cache without exposing Lambda environment values."""

import datetime
import json
import sys

import boto3

OPTIONS = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
table = boto3.resource('dynamodb', **OPTIONS).Table('chargers-local')
items = []
arguments = {}
while True:
    page = table.scan(**arguments)
    items.extend(page['Items'])
    if not page.get('LastEvaluatedKey'):
        break
    arguments['ExclusiveStartKey'] = page['LastEvaluatedKey']
print('UTC', datetime.datetime.now(datetime.timezone.utc).isoformat())
print('count', len(items))
if not (items and all(i['chargerId'] != '__sync_state__' for i in items)):
    raise RuntimeError("Verification failed at original line 25")
print('townSource', {s: sum(i['townSource'] == s for i in items)
                     for s in ('text', 'coordinates', 'unknown')})
events = boto3.client('events', **OPTIONS)
rules = events.list_rules()['Rules']
print('rules', [(r['Name'], r.get('ScheduleExpression'), r['State']) for r in rules])
if len(sys.argv) > 1:
    rule = next(r for r in rules if r['Name'] == 'ev-chargers-local-sync')
    if not (rule['ScheduleExpression'] == f'rate({int(sys.argv[1])} minutes)'):
        raise RuntimeError("Verification failed at original line 33")
    if not (rule['State'] == 'ENABLED'):
        raise RuntimeError("Verification failed at original line 34")
client = boto3.client('lambda', **OPTIONS)
for name in ('syncChargers', 'getChargers'):
    function = 'ev-chargers-local-' + name
    try:
        config = client.get_function_configuration(FunctionName=function)
    except client.exceptions.ResourceNotFoundException:
        continue
    print(name, 'runtime', config['Runtime'], 'timeout', config['Timeout'],
          'memory', config['MemorySize'], 'hasKey',
          'OCM_API_KEY' in config.get('Environment', {}).get('Variables', {}))
    concurrency = client.get_function_concurrency(
        FunctionName=function).get('ReservedConcurrentExecutions')
    print(name, 'reservedConcurrency', concurrency)
    if name == 'syncChargers':
        if not (concurrency == 1):
            raise RuntimeError("Verification failed at original line 49")
    if name == 'getChargers':
        if not ('OCM_API_KEY' not in config.get('Environment', {}).get('Variables', {})):
            raise RuntimeError("Verification failed at original line 51")
logs = boto3.client('logs', **OPTIONS)
for event in logs.filter_log_events(
    logGroupName='/aws/lambda/ev-chargers-local-syncChargers')['events']:
    if 'sync_complete' in event['message'] or 'sync_failed' in event['message']:
        print('LOG', datetime.datetime.fromtimestamp(
            event['timestamp'] / 1000, datetime.timezone.utc).isoformat(),
            event['message'].strip())
