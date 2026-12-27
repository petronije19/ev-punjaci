"""Measure shared coordinates without changing the national cache."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

from collections import defaultdict
import json

import boto3

table = boto3.resource('dynamodb', endpoint_url='http://localhost:4566',
                       region_name='us-east-1', aws_access_key_id='test',
                       aws_secret_access_key='test').Table('chargers-local')
items = []
arguments = {}
while True:
    page = table.scan(**arguments)
    items.extend(page['Items'])
    if not page.get('LastEvaluatedKey'):
        break
    arguments['ExclusiveStartKey'] = page['LastEvaluatedKey']
groups = defaultdict(list)
for item in items:
    groups[(item['latitude'], item['longitude'])].append(item['chargerId'])
shared = {str(position): sorted(ids) for position, ids in groups.items() if len(ids) > 1}
print(json.dumps({'chargers': len(items), 'shared_groups': len(shared),
                  'chargers_at_shared_coordinates': sum(map(len, shared.values())),
                  'groups': shared}, ensure_ascii=False, indent=2))
