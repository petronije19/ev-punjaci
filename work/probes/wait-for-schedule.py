"""Observe two real scheduled completions; never invokes the function."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

import datetime
import time

import boto3

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
logs = boto3.client('logs', **options)
events = boto3.client('events', **options)
started = time.monotonic()
while time.monotonic() - started < 900:
    response = logs.filter_log_events(
        logGroupName='/aws/lambda/ev-chargers-local-syncChargers')
    messages = response['events']
    while response.get('nextToken'):
        response = logs.filter_log_events(
            logGroupName='/aws/lambda/ev-chargers-local-syncChargers',
            nextToken=response['nextToken'])
        messages.extend(response['events'])
    scheduled = sorted(
        (m for m in messages if 'sync_complete trigger=scheduled' in m['message']),
        key=lambda m: m['timestamp'],
    )
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'scheduled completions', len(scheduled), flush=True)
    if len(scheduled) >= 2:
        first, second = scheduled[-2:]
        seconds = (second['timestamp'] - first['timestamp']) / 1000
        rule = events.describe_rule(Name='ev-chargers-local-sync')
        assert rule['ScheduleExpression'] == 'rate(5 minutes)'
        assert 270 <= seconds <= 330, seconds
        assert not any(
            'sync_failed' in m['message']
            and first['timestamp'] <= m['timestamp'] <= second['timestamp']
            for m in messages
        )
        for message in (first, second):
            print('AUTOMATIC', datetime.datetime.fromtimestamp(
                message['timestamp'] / 1000, datetime.timezone.utc).isoformat(),
                message['message'].strip(), flush=True)
        print('interval_seconds', seconds, 'rule', rule['ScheduleExpression'],
              'no manual invoke in this observer', flush=True)
        break
    time.sleep(15)
else:
    raise RuntimeError('Two five-minute automatic runs were not observed')
