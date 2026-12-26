# Serverless review checklist

Mark each line: yes with evidence, no, or not applicable with a reason. Confirm service behaviour in the official AWS
documentation before relying on it.

## Data (DynamoDB)
- Access patterns were written before keys and indexes.
- A frequent question uses Query or GetItem. Every Scan has a written reason and a known data size.
- Query and Scan follow `LastEvaluatedKey` until it is absent.
- Numbers are written as `Decimal`, built from `str(value)`.
- Index key attributes are never empty strings. It is known what happens to items without the index key.
- Batch writes contain no duplicate keys. Unprocessed items are retried (the boto3 `batch_writer` does this).
- Normalization is one function, used on both write and read.
- There is a decision for records that disappear from the source.

## Functions (Lambda)
- One responsibility per function. Logic is in small pure functions; the handler only connects them.
- Clients are created outside the handler. Timeout and memory are set on purpose.
- Every outgoing HTTP call has a timeout shorter than the function's timeout.
- Running the same event twice gives the same result (schedulers may deliver more than once).
- A failed or suspiciously empty download never deletes or overwrites good data.
- Errors are logged with context and are visible as failures. Nothing is silently swallowed.

## API
- Input is validated: missing, empty, too long, unexpected. Invalid input gives 400, unknown id gives 404.
- Errors return a short JSON message without stack traces or internals.
- CORS allows only the page's own origin and only the methods in use.

## Security
- IAM: only the operations the code calls, only on this table and its indexes. No `*` actions.
- Secrets are in ignored files or a secret store. Not in code, Git history, logs, evidence, the page or API responses.
- The secret is sent in a header rather than in the URL when the service allows it.
- External text is shown with `textContent`, never `innerHTML`. Links from external data are checked for http(s).
- The public bucket allows reading objects only.

## Frontend
- Loading, empty result, error and success states are all visible and understandable.
- Missing values are shown clearly. `0` and `false` are values, not missing data.
- An older, slower response cannot overwrite a newer search.
- Works at phone width and with the keyboard. Form fields have labels.
- Map and data attribution is visible.

## Delivery
- One command goes from a fresh clone to a running application and can be run twice.
- It stops at the first error with a clear message, and checks prerequisites first.
- Versions are pinned, and the lock file is committed.
- The README was followed literally in a new, empty folder.
