#!/usr/bin/env bash
# MiniStack's CloudFormation path does not apply ReservedConcurrentExecutions.
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose exec -T ministack python - <<'PY'
import boto3

client = boto3.client(
    'lambda', endpoint_url='http://localhost:4566', region_name='us-east-1',
    aws_access_key_id='test', aws_secret_access_key='test',
)
name = 'ev-chargers-local-syncChargers'
client.put_function_concurrency(FunctionName=name, ReservedConcurrentExecutions=1)
actual = client.get_function_concurrency(FunctionName=name)
if actual.get('ReservedConcurrentExecutions') != 1:
    raise SystemExit('Concurrency check failed: expected 1; repeat the local deploy.')
print('MiniStack sync reserved concurrency=1')
PY
