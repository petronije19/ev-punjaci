# EV punjači u Srbiji: instructions for AI agents

University project: a web map of EV chargers in Serbia on a local AWS emulator. Every agent (Codex, ChatGPT, Claude Code,
Gemini) follows this file and the skill `evidence-driven-cloud-project` (`.agents/skills/`). If the skill did not load by
itself, open its `SKILL.md` and follow it.

- **Requirements:** `docs/ZADATAK.md` (checklist) and `projekat.pdf` (original; it wins if they differ).
- **Deadline:** 2026-12-30 at 12:00, by e-mail. Oral defense the same day, on the student's own computer.
- **Goal:** all minimum requirements first, then 2 to 4 extensions done well. A student who can explain every line.

## Language
- Talk to the student in Serbian, Latin script, short and concrete. Explain each new cloud term once.
- Page text and `README.md`: Serbian. Code, comments, tests, commits: English, like the starter.

## Do not do
- Do not put the Open Charge Map key anywhere except `.env`. Never ask for it in chat, print it, or read it out of `.env`
  into your context. If it leaks, tell the student to make a new key.
- Do not deploy to real AWS. Everything runs on MiniStack.
- Do not run `npm audit fix --force`, and do not upgrade Serverless v3 or pinned images without approval.
- Do not copy another student's solution. Record any borrowed code and its licence in the README.
- AI use is allowed according to Petar's explicit report on 2026-12-26 of the lecturers' instructions in class.
  The PDF itself is silent. Record actual AI use and student verification in `docs/AI_USAGE.md`; never invent either.
  Codex works with Petar; Claude independently reviews each major stage; Gemini gives a second opinion when needed.

## Environment (from the course starter)
| Part | Value |
|---|---|
| Emulator | MiniStack `1.5.41`, `localhost:4566`, state in memory only |
| Console | StackDeck, `http://localhost:4577` |
| Lambda | Python 3.11, `boto3`; HTTP with the standard library `urllib.request` |
| Infrastructure | `serverless.yml`, Serverless 3.40.0, `serverless-localstack` |
| Page | plain HTML, CSS, JavaScript, Leaflet 1.9.4; no build step |
| Node | through `./bin/npm` (Docker), so Node does not have to be installed |

```sh
docker compose up -d
./bin/npm install
./bin/npm run deploy
./bin/npm run invoke -- syncChargers
./bin/npm run upload
./bin/npm run url
./bin/npm run logs -- syncChargers
bash scripts/check-no-secrets.sh        # before every commit
```

Style reference: lesson `07/07-shop` in github.com/filhebriv/matf26-materijali (CORS, bucket, bucket policy, upload script,
README form). Keep the starter's file layout and style: short functions, short comments that say why.

## Target architecture (proposal; confirm it in the plan)
1. EventBridge schedule → `syncChargers` → Open Charge Map → DynamoDB table `chargers-local`.
2. Browser → API Gateway HTTP API `GET /chargers?town=` → `getChargers` → Query on the index `TownIndex`.
3. Browser → S3 website bucket `ev-chargers-web-local` with the page.

The browser never calls Open Charge Map.

## Known facts and traps
**Checked on 2026-12-26 on MiniStack 1.5.41** (small probe, not this project's code; repeat as tests here):
- A scheduled rule `rate(1 minute)` fired first after about one minute, not at deploy. So the start script must invoke
  `syncChargers` once itself, or the page is empty at first.
- One Query returned 1,670 of 3,000 items and a `LastEvaluatedKey`. Reading one page silently loses chargers.
- An item without `town` is stored but is missing from `TownIndex`. An empty string as `town` is rejected.
- A Python `float` is rejected. The same key twice in one batch is rejected (`batch_writer(overwrite_by_pkeys=[...])`
  removes duplicates).
- CORS answered only the allowed origin. `POST` must be added to `allowedMethods` if manual refresh is built.
- `serverless package` writes the key from `.env` in plain text into `.serverless/`. That folder must stay ignored and must
  never be copied into evidence or the submission.

**From documentation and data:**
- Open Charge Map accepts the key in the `X-API-Key` header. Prefer that to `?key=`, so the key cannot end up in a logged URL.
- Open Charge Map asks clients to cache and not to poll tightly. The course diagram uses `rate(5 minutes)`. Discuss the
  interval in the plan and make it easy to change.
- Users on the Open Charge Map forum reported receiving fewer results than `maxresults` asked for. Log the received count,
  and treat a count equal to the limit as "possibly cut off".
- The starter says postal codes 11000-11999 belong to Belgrade. That is not correct: 11300 is Smederevo, 11320 Velika Plana,
  11420 Smederevska Palanka, while 11306 is Grocka, in Belgrade. The `11` prefix alone puts chargers in the wrong town.

**Think through, decide and test:**
- Normalization: `Beograd`, ` BEOGRAD `, `Београд`, `Belgrade`, `Novi Sad `, `Нови   Сад`, `Niš`/`Nis`/`Ниш`,
  `Čačak`/`Чачак`, `Novi Sad Municipality`, `Градска општина Гроцка`, `None`, empty, spaces only, composed and decomposed
  `č`. `đ` does not decompose with NFKD, so it needs its own rule. Petar approved an explicit alias: `Inđija`, `Indjija`,
  `Indija` and `Инђија` all match `indjija`.
- Belgrade municipalities map to `Beograd`; bare Palilula is ambiguous with Niš and uses coordinates.
  Niš municipalities and canonical settlements (Sremčica→Beograd, Futog→Novi Sad) are listed in the static reference.
  The page names the canonical result city; popups preserve the source town.
- One OCM download per refresh, maxresults=10000; the earlier two-limit comparison is research, not the runtime protocol.
  Reject the entire import before writes on HTTP/JSON/top-level failure, empty response, reaching the limit,
  >20% invalid raw rows, or a >20% target-count drop against the complete pre-write Scan count.
- Skip and log individual invalid rows. Preserve existing items whose known ID occurs in an invalid row.
  Deduplicate deterministically: valid row first, newest valid UTC DateLastStatusUpdate, then lexically smallest canonical JSON.
  Finish all upserts before deleting absent IDs. No __sync_state__ record or persistent last-success counter.
  Sync IAM needs only Scan and BatchWriteItem. Scan-count recovery can block after partial errors; see README and work/plan.md.
- Better town is required in stages 2 and 3, before the API: usable source text wins, otherwise use a pure nearest-city function
  and a small attributed static coordinate list. Track townSource and label coordinate-derived towns in popups.
  The maximum is 15 km after the municipal-seat revision; source audit and differences are in work/municipal-reference-review.md
  and work/municipal-remeasurement.md. Bare Palilula requires coordinate disambiguation between Belgrade and Niš.
- `IsRecentlyVerified` can be missing. Missing is not the same as "Ne". `NumberOfPoints` and the sum of
  `Connections[].Quantity` can differ (see `docs/ocm-primer.json`). Petar confirmed complete Quantity sums as connectors,
  otherwise N/A, and NumberOfPoints separately as charging places.
- Leaflet popups: build DOM nodes with `textContent`. The data comes from strangers.
- `*.localhost` names may not resolve in a terminal. For scripts, call `localhost:4566` with a `Host: <api-id>.execute-api.localhost:4566` header.
- The API id changes at every restart of MiniStack, so the start script must print the full page address with `?api=`.

## Stages
Each stage ends with evidence, learning notes, and a commit on its working branch.
Petar checks before merging into main. Learning is scheduled for 2026-12-29 and never blocks work.

| Stage | Result | Aim to finish |
|---|---|---|
| 0 | Repository, identity, baseline run of the starter, secret check | 12-26 |
| 1 | Architecture, research, spec, plan, tasks. **Gate A** | 12-27 midday |
| 2 | Normalization and conversion of one charger, unit tests | 12-27 |
| 3 | Table, `syncChargers`, schedule, permissions, run on MiniStack | 12-27 |
| 4 | `getChargers`, API, CORS | 12-28 midday |
| 5 | Page, bucket, upload; **all minimum requirements work** | 12-28 |
| 6 | Extensions, one at a time, each a finished stage | 12-29 midday |
| 7 | One-command start, README, fresh-clone rehearsal, mock defense | 12-29 evening |
| 8 | Final checklist, e-mail. **Gate C** | 12-30 before 10:00 |

If time runs short, drop extensions, never verification or the fresh-clone rehearsal.

Suggested extensions, best learning value for the time: **Bolji grad** (fixes the postal code problem), **Cela Srbija**
(a justified Scan with pagination, and its IAM permission), **Grupisanje markera**, then **Detalji punjača** (GetItem by id)
if there is time. The student chooses in the plan. The assignment recommends using cloud services over page-only solutions.

## Tests
Python is not required on the student's machine, so run `pytest` in a `python:3.11` container (for example a `test` service
under a Compose profile). Put the exact, verified command in this file once it exists:

`TEST COMMAND: docker compose --profile test run --rm test`

Build the test image first: `docker compose --profile test build test`. Tested on Python 3.11.18 / pytest 8.3.5;
178 tests pass through stage4 (GREEN29/combined35); stage3GREEN18 had153. Original phase2 RED/GREEN hashes36–38 are preserved; Petar subsequently approved formatting only.
Current test hashes: work/evidence/2026-12-26-51-formatted-test-hashes.sha256; identical AST proof50b and GREEN52b.

## Commit messages
- Never mention ChatGPT, Codex, Claude or AI in commit subjects or bodies.
- Never add Co-authored-by trailers for tools. Human authorship must remain truthful.
- Keep honest tool use, assistance and student verification in `docs/AI_USAGE.md`.
- Inspect the full message before committing. Never rewrite existing history without Petar's explicit approval.

## GitHub
- Only GitHub is used. The repository belongs to the student's account named at the start; ask once which account it is.
- Set identity for this repository only, so a work or other personal identity is not used by accident:
  `git config --local user.name ...` and `git config --local user.email ...`. Check with `gh auth status` and
  `git log -1 --format='%an <%ae>'` before the first push.
- The account owner signs in personally with `gh auth login`. Never ask for a password or token in chat.
- If two students work on it, both are named in the submission e-mail, both commit their own work and both are at the defense.
- `.env`, `.serverless/` and `node_modules/` stay ignored. The lecturers must be able to open the repository: public, or
  private with them added as collaborators.

## Done means
Every line in `docs/ZADATAK.md` is ticked with evidence, a fresh clone starts with one command, the secret check passes, and
the student has explained every part without help.

## Approved scope update (2026-12-26)
- Gate A approved by Petar with the amendments in `work/spec.md`, `work/plan.md` and `work/tasks.md`.
- Extension order: **Bolji grad** (stages 2/3, before API), **Cela Srbija**, **Detalji punjača**; all are approved scope.
- Schedule: one `SYNC_INTERVAL_MINUTES` setting, default 60, defense 5; prove two consecutive automatic runs.
- Connector semantics were confirmed by Petar after `work/evidence/2026-12-26-18-ocm-profile.json`.
- Git noreply identity was checked by Petar in GitHub settings. Stage 0 answers and student baseline were supplied and approved for the initial commit.

- Claude reviewed spec/plan/tasks and OCM measurements in a chat arranged by Petar; this was not a full repository/code review.
- Current instruction: initial commit50f9bfa completed and pushed to private petronije19/ev-punjaci main; stage2 was merged through PR1 after student checks55/56.
  Stage2 checks55/56 both have exit=0; Petar authorized commit, push and PR merge.
  Use municipality seats checked against official sources, canonical settlements, Niš aliases and coordinate-disambiguated Palilula.
  New maximum distance is 15 km; compare measurements before tests and proceed only if it remains justified.

- Nearest-centre results do not prove municipal membership (documented Brestovac/Leskovac versus nearest Doljevac example).
  Keep15km and provenance labels; do not add per-charger exceptions. See work/geography-limitations.md.

## Current workflow (Petar, 2026-12-27; overrides earlier skill gates)
- Do not wait for exam answers. Put questions, simple study answers and code locations for every stage in local work/defense.md; learning is on December29. Never label supplied study material as independent answers.
- docs/AI_USAGE.md and work/defense.md are local, ignored and untracked. Keep existing history unchanged.
- Commit and push working branches autonomously after full tests and secret checks. Merge main only after Petar checks.
- Stage2 merge via pull request is explicitly approved based on student evidence55/56. Stages3/4 each need a branch and tests first; stop after stage4 for Petar's verification, without merging them.

## Stage3 implementation notes
- Runtime downloads compact=false once (measurement04b/21); connector/provider names are included without a reference cache.
- MiniStack CloudFormation did not apply reserved concurrency. bin/npm run deploy also runs scripts/set-local-concurrency.sh and checks1 via local Lambda API.
- An explicit stdout logger preserves sync validation/completion messages in this emulator.
- Textual Zlatibor can differ from coordinate-derived Čajetina; no per-charger exceptions.
- Stage5 must ask for Beograd/Niš on bare Palilula and link dataProviderUrl only for http:// or https://.

Provereno završno faza3:19 exit0, dva automatska sync-a15:45:50.079/15:50:50.099UTC, razmak300.02s, oba128bezgreške. Deploy24 i runtime25 potvrđuju povratak na rate60minutes i reservedConcurrency1. Role/schema26 potvrđuje Sync samoScan+BatchWriteItem na chargers-local; to nije AWS enforcement test. Faza3 spremna za nezavisnu Petrovuproveru; radna grana se commituje/pushuje bez merge-a u main po novom pravilu. Faza4 dalje zasebno, API pre UI-ja.

## Current stage5 instructions (Petar, 2026-12-27)
- Student40 ends with exit=0. Claude read the stages3/4 functions/serverless/scripts diff without executing code; approved corrections A are commit dbaaa68.
- PR2 merged into main. CLI retarget of PR3 failed; PR3 merged into its former base. Follow-up PR4 brought the same approved code into main without rewriting history. Base main is bd5386f.
- Current branch feature/charger-map is stage5. Commit/push autonomously after tests/secrets; do not merge stage5. Stop after page/S3/browser verification.
- Public ID parser: charger_data.parse_charger_id. Logger uses an existing ancestor handler or one stdout handler, avoiding duplicate root output.
- scripts/sync-schedule.cjs validates positive whole minutes before deployment and generates singular1/plural5/60. Actual MiniStack values verified, restored60.
- Temporary checks live in work/: check-stages-three-four.sh and check-stage-five.sh. Stage7 must consolidate a permanent checker and include set-local-concurrency.sh in the start flow.
- Minimal pokreni.sh now covers the required single-command startup; it includes the concurrency workaround through bin/npm deploy. Starts70/72 pass; fresh clone87/88 passed twice and89 stayed clean. Stage7 still repeats the final rehearsal after extensions.
- Page: defaultBeograd, safe DOM popups, full/partialQuantity distinction, source town and coordinates label, explicit keyboard Enter/Space, request counter checked after JSON.
- S3 address must include /index.html?api=... because bare MiniStack bucket root gives a REST listing. ./bin/npm run url prints the complete address.
- Tests: docker compose --profile test run --rm test (188 Python); ./bin/npm test (46 Node). Browser uses existing Chrome159/Node22 CDP only, with no new dependency. Full check: bash work/check-stage-five.sh (automatically saves caller evidence).
- Hash manifests51/17/27/41/55/64/69 remain unchanged. Browser71 passed, stable desktop/mobile screenshots73 inspected; combined90 exit0.
- Existing evidence is immutable. Local docs/AI_USAGE.md and work/defense.md stay ignored and untracked. Record new review as a claim from Petar, never invent student checks or independent execution.

- Stage5 PR5 is open; core app commit a91de72 passed fresh-clone startup twice (87/88) and integrity89. Temporary clone/env/package output was removed. Docker cannot see this sandbox/tmp bind (85/86), so disposable clones use ignored work/.local.
- Stronger Enter regression75 first failed; explicit input keydown/requestSubmit with !isComposing fixed it. Identical test76hash passes78. The final checker includes both real browser cases and stable screenshots;90exit0.

## Current authorization: Playwright and stage6
- Student180227 passed and Petar manually checked the page on his laptop. PR5 merge is authorized.
- @playwright/test is approved as an exactly pinned devDependency with the exact matching official Docker image; nothing new installs on the host. Research locators/assertions/projects/webServer/trace/Docker before implementation.
- Use e2e/ desktop/mobile projects, role/label locators, auto-waiting assertions, zero retries, no skip/only/waitForTimeout. Use the actual S3/API *.localhost origins in the container. Stub OSM tiles locally and retain failure traces/screenshots outside Git. Compare real data dynamically, never freeze source counts.
- Playwright gets its own branch/PR and stays outside main pending review. Seed a stage6 integration branch from it. Each approved extension gets a child branch/PR, test first, and may merge into stage6 automatically after tests/secrets. Do not merge stage6 into main.
- Extension order now: BetterTown already complete; AllSerbia, Leaflet.markercluster (exact CDN pin), ChargerDetails. Only approved libraries may be added.
- Stop after stage6; leave local app running. Journals remain local and learning29.12 never blocks commits.

## Petar's steering before stage6: PDF-first layout correction
- Re-read PDF sections2/3 and audit every sentence in docs/ZADATAK with code/page/test/evidence/status. PDF overrides every other decision. The previous sidebar search was not literally at the top.
- Finish/save the current Playwright step, then use a separate layout branch and RED tests before changes; do not start stage6 until layout correction is complete.
- Move search to the top bar beside the brand, results/status immediately below; remove sidebar/hero/mapbadge/phone-only dot. Full-width flexible map with visible footer. Reserve space for AllSerbia.
- Use SVG lightning in logo/markers, body/popup/status >=14px, secondary >=12px and text contrast >=4.5. Formal Serbian vi throughout.
- Missing/unresponsive API must explain the address/start script; add a bounded fetch timeout. Enable wheel zoom; remove redundant input Enter handling if native form works.
- Leaflet and later markercluster need computed SRI and crossorigin; prove browser loading. No new library beyond the two approvals. Preserve before/after desktop/mobile and popup screenshots.
- Existing tests may change only for authorized layout/text differences, with recorded reasons. Do not alter expected data/safety behavior. Startup/README remain unfinished acceptance items until stage7 despite preliminary implementations.
- Petar authorizes merge of successful Playwright and layout PRs into main, then stage6 child branches merge only into its integration branch. Final stop after6, app running at60minutes.

## Current stage6 checkpoint (supersedes historical branch/status notes)
- UI PR7 is merged into main b1d61e5. Stage6 integration feature/stage-six contains AllSerbia PR8 and marker clustering PR9; details are on feature/charger-details. Stage6 must NOT merge main without Petar's next approval.
- Runtime probe correction: MiniStack sets PYTHONOPTIMIZE=2. Always use `docker compose exec -T -e PYTHONOPTIMIZE=0 ministack python -` for assertions; every probe now fails early when __debug__ is false. Old probe exit0 alone did not prove asserts. Repeated138/140 and guard141 are valid; preserve historical evidence unchanged. Unit/Node/Playwright unaffected.
- Markercluster1.5.3 is an approved exact CDN pin with computedSRI128 and MIT attribution. Zero coincident coordinates in snapshot127, controlled3ID browser case proves spiderfy/access.
- All-view scans only the explicit small national cache; town Query remains. DetailRole GetItem only, no OCM key. Startup/README final acceptance remains unfinished until stage7.

- Final stage6 proof:142 passed207Python/49Node, one mobile browser failure preserved; popup-only fix143 then144passed80Playwright plus all assertion-enabled runtime probes/secrets/testhashes. Final current testmanifest145; older manifests remain historical (approved all API contract and cluster layout adaptations documented). Stop after6 for Petar; do not start7 or merge integration into main.
