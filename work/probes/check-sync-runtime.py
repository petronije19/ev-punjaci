"""Read deployed settings and cache without exposing Lambda environment values."""
import datetime
import json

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
print('townSource', {s: sum(i['townSource'] == s for i in items)
                     for s in ('text', 'coordinates', 'unknown')})
events = boto3.client('events', **OPTIONS)
print('rules', [(r['Name'], r.get('ScheduleExpression'), r['State'])
                for r in events.list_rules()['Rules']])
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
    print(name, 'reservedConcurrency', client.get_function_concurrency(
        FunctionName=function).get('ReservedConcurrentExecutions'))
logs = boto3.client('logs', **OPTIONS)
for event in logs.filter_log_events(
    logGroupName='/aws/lambda/ev-chargers-local-syncChargers')['events']:
    if 'sync_complete' in event['message'] or 'sync_failed' in event['message']:
        print('LOG', datetime.datetime.fromtimestamp(
            event['timestamp'] / 1000, datetime.timezone.utc).isoformat(),
            event['message'].strip())
