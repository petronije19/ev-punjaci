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
for name, expected, resource in (
    ('syncChargers', {'dynamodb:Scan', 'dynamodb:BatchWriteItem'}, table['TableArn']),
    ('getChargers', {'dynamodb:Query'}, table['TableArn'] + '/index/TownIndex'),
):
    try:
        config = client.get_function_configuration(
            FunctionName='ev-chargers-local-' + name)
    except client.exceptions.ResourceNotFoundException:
        continue
    role = config['Role'].split('/')[-1]
    actions = set()
    resources = set()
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
                assert statement['Effect'] == 'Allow'
                actions.update(db)
                targets = statement['Resource']
                resources.update([targets] if isinstance(targets, str) else targets)
    assert actions == expected, (name, actions)
    assert resources == {resource}, (name, resources)
    assert not iam.list_attached_role_policies(RoleName=role)['AttachedPolicies']
    print(name, 'DynamoDB actions', sorted(actions), 'resources', sorted(resources))
    print(name, 'hasOCMKey', 'OCM_API_KEY' in config['Environment']['Variables'])
    if name == 'getChargers':
        assert 'OCM_API_KEY' not in config['Environment']['Variables']
print('policy configuration verified; not a real-AWS IAM enforcement test')
