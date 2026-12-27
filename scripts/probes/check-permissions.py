"""Inspect effective deployed role documents without dumping environments."""

import json

import boto3

options = dict(endpoint_url='http://localhost:4566', region_name='us-east-1',
               aws_access_key_id='test', aws_secret_access_key='test')
client = boto3.client('lambda', **options)
iam = boto3.client('iam', **options)
dynamo = boto3.client('dynamodb', **options)
table = dynamo.describe_table(TableName='chargers-local')['Table']
print('table', table['TableName'], table['KeySchema'])
print('indexes', [(i['IndexName'], i['KeySchema'], i['Projection'])
                   for i in table['GlobalSecondaryIndexes']])
for name, expected in (
    ('syncChargers', {'dynamodb:Scan': {table['TableArn']},
                      'dynamodb:BatchWriteItem': {table['TableArn']}}),
    ('getChargers', {'dynamodb:Query': {table['TableArn'] + '/index/TownIndex'},
                     'dynamodb:Scan': {table['TableArn']}}),
    ('getCharger', {'dynamodb:GetItem': {table['TableArn']}}),
):
    config = client.get_function_configuration(
        FunctionName='ev-chargers-local-' + name)
    role = config['Role'].split('/')[-1]
    grants = {}
    policies = iam.list_role_policies(RoleName=role)['PolicyNames']
    for policy in policies:
        doc = iam.get_role_policy(RoleName=role, PolicyName=policy)['PolicyDocument']
        if isinstance(doc, str):
            import urllib.parse
            doc = json.loads(urllib.parse.unquote(doc))
        for statement in doc['Statement']:
            values = statement['Action']
            values = [values] if isinstance(values, str) else values
            db = {a for a in values if a.startswith('dynamodb:')}
            if db:
                if not (statement['Effect'] == 'Allow'):
                    raise RuntimeError("Verification failed at original line 41")
                targets = statement['Resource']
                for action in db:
                    grants.setdefault(action, set()).update([targets] if isinstance(targets, str) else targets)
    if not (grants == expected):
        raise RuntimeError("Verification failed at original line 45")
    if not (not iam.list_attached_role_policies(RoleName=role)['AttachedPolicies']):
        raise RuntimeError("Verification failed at original line 46")
    print(name, 'DynamoDB grants', grants)
    print(name, 'hasOCMKey', 'OCM_API_KEY' in config['Environment']['Variables'])
    if not (('OCM_API_KEY' in config['Environment']['Variables']) == (name == 'syncChargers')):
        raise RuntimeError("Verification failed at original line 49")
print('policy configuration verified; not a real-AWS IAM enforcement test')
