# Retained execution evidence

Since 2026-11-24 the core's receipts are the in-memory defaults with the
mocks ("Recording receipts" below). The sections dated before then also
describe receipts of other stores and turn backends, providers of the core's
interfaces: those receipts stay recorded and verified, under the names they
were recorded with.

`python-hooks-33d1f4.xml` retains all 55 selected scenario outcomes from:

```sh
ROOMKIT_TEST_TURN_BACKEND=memory PYTHONPATH=src python -m pytest tests/conformance -k hooks -n 0 --junitxml=python-hooks.xml
```

The run used a clean checkout at `33d1f4415e2a5697cbe5b4f6cb8413ee05f33363`,
Linux, Python 3.13.3, pytest 9.1.1 and pytest-asyncio 1.4.0, with the memory store
and explicitly selected in-process turns (`ROOMKIT_TEST_TURN_BACKEND=memory`). Its copied corpus is
`38d677a02ac811d4aaad2dbaf3ac97ee5bfc9fd5`; the clauses were reviewed against
RFC commit `5f60000e713e9d8bfee526d08009bb4322667ff8`. The `-k hooks` expression
also selects cases outside the hooks directory whose names contain "hooks".

The JUnit artifact preserves every selected testcase's class, name and outcome.
Volatile suite metadata (host, timestamp, durations and local paths) is omitted.
All 55 cases passed; none was skipped, failed or errored. The receipt in
`evidence.json` records all three source commits; the checker reads the
outcomes from this report and their hashes from the corpus at its corpus
commit. Its validator checks the implementation's actual scenario copy as well
as the specs source.

This is evidence of that selected run at those versions. It does not establish
complete coverage of a source unit, other stores, Redis turns, Python's later
commits, specialized tests, or Rust. See the separate mapping and execution
states in [the report](../coverage.md).


## Static permission matrices and hooks

`python-permissions-ecf9bc5.xml` retains all 81 selected scenario outcomes from:

```sh
ROOMKIT_TEST_TURN_BACKEND=memory PYTHONPATH=src python -m pytest tests/conformance -k 'permissions or hooks' -n 0 --junitxml=python-permissions.xml
```

The run used the clean Python commit
`ecf9bc5f7e92a440413b2518e799afce31bd5042`, Linux, Python 3.13.3, pytest 9.1.1
and pytest-asyncio 1.4.0, the memory store and in-process turns. Both the copied
corpus and reviewed RFC are from `7a684109f1e416f793f6425adaff5617f5b86af4`.
All 81 cases passed, with no skips, failures or errors. The selection includes
both new access/mute matrices and the existing permissions and hooks cases;
it refreshes the pilot's scenario results without executing its specialized
wrong-payload test. Host, timestamp and duration metadata is removed, preserving
every testcase's class, name and outcome. The same scope limits above apply.

## Visibility grammar and private history

`python-visibility-8fb44e9.xml` retains all 89 selected scenario outcomes from:

```sh
ROOMKIT_TEST_TURN_BACKEND=memory PYTHONPATH=src uv run --active --no-sync pytest tests/conformance -k 'permissions or hooks' --junitxml=python-visibility.xml -q
```

The run used clean Python commit `8fb44e947b1c2e6d6b74de18bc28cd921cd47726`,
Linux, Python 3.13.3, pytest 9.1.1 and pytest-asyncio 1.4.0, an existing activated
virtual environment, the memory store and in-process turns. Both the copied
corpus and reviewed RFC are from `a27e1eee5d85a6aed74b89aa162dee4aa7b2f011`.
The command records a portable output filename; its machine-local destination
and virtual-environment path are omitted. The artifact retains every testcase's
class, name and outcome, and removes host, timestamp, duration and local-path
attributes before publication. All 89 cases passed without skips or errors.

This selection refreshes the permission and hook scenario evidence, including
the eight visibility/history scenarios. It does not execute specialized Python
tests, other stores or Rust. A complete static clause mapping and a passed
execution receipt are separate checks; neither establishes whole-framework
conformance. The broader visibility units remain partially mapped.

## Response scopes and refused/deleted history

`python-response-history-3e4e215.xml` retains all 102 selected scenario outcomes from:

```sh
ROOMKIT_TEST_TURN_BACKEND=memory PYTHONPATH=src uv run --active --no-sync pytest tests/conformance -k 'permissions or hooks or a-sent-event-keeps-its-answer-scope or a-greeting-stays-within' --junitxml=python-response-history.xml -q
```

The run used clean Python commit `3e4e215c3ca0b9efcce4c7e5f84be3dfb7d7fd9e`,
Linux, Python 3.13.3, pytest 9.1.1 and pytest-asyncio 1.4.0, the activated
virtual environment, memory store and in-process turns. The copied corpus and
reviewed RFC are from `836945ce526c19b04fee39d8b2dca01c828bb2b9`.
Every selected case passed; none was skipped, failed or errored. Only portable
case identity and outcome attributes are retained; hostnames, timestamps,
durations and local paths were removed before publication.

The selection includes the eleven response/history scenarios, the extended
injection scope case and the existing greeting proof, as well as the prior
permissions/hooks selection. Specialized Python and Rust tests, voice record
creation, other stores and distributed turns are outside this receipt. Their
source mappings do not become passed executions through this artifact.

## Hook injection passes

`python-hook-injections-a6daaf1.xml` retains all 55 selected scenario outcomes from:

```sh
ROOMKIT_TEST_TURN_BACKEND=memory PYTHONPATH=src uv run --active --no-sync pytest tests/conformance/test_conformance.py -k 'inject or a-challenge' -q --junitxml=python-hook-injections.xml
```

The run used clean Python commit `a6daaf1391214c917936b1b37f50b5e2f7c88e20`,
with the memory store and in-process turns. The copied corpus and reviewed RFC
are from `175c13890427434e6d2e9ed7611ef2c8b109f3a5`. Every selected case passed,
with no skips or errors. Host, timestamps, durations and local paths are removed;
testcase names, classes and outcomes are retained. The command records a portable
output filename instead of its local artifact destination.

The selection covers the new injection scenarios and related existing cases. It
does not prove specialized Python fault injection or warning assertions, Rust
execution, other stores, or the remaining obligations of the partial RFC clauses.


## Remaining injection obligations

`python-injection-obligations-d8cc647.xml` retains the 37 exact scenario IDs named by the receipt's
`command` in `evidence.json`, run on clean Python commit
`d8cc647ca46e0dc75664bc6966567f5914da3b10`. The copied corpus and reviewed RFC are
`df7bcc9d8d9659e56d41d91f55ea692a7aa7ee54`. All 37 passed, with no skips, failures or
errors, on the memory store, in-process turns and asyncio. The run used Linux,
Python 3.13.3, pytest 9.1.1 and pytest-asyncio 1.4.0 with the existing virtual
environment. The artifact removes host, timestamp, duration and local-path
attributes, preserving every testcase's class, name and outcome.

This selection covers injection passes, forbidden instruction injections and
eligibility at broadcast, delivery, verification and identity challenge calls.
It does not execute the specialized trigger-policy matrices or silent voice
contexts, other stores, distributed turns or Rust. RK-9.4-004 and RK-9.4-006
remain partially mapped; a successful receipt does not expand that scope.


## Core shutdown and pre-commit deadlines

`python-core-close-final-corpus-e89dc28.xml` retains the clean run on Python
`e89dc28e3b09d708ad1448125585d3e8bf99b657`, copied corpus and reviewed RFC
`f7ce8cf4e8b8bcda1381a739093c3a53a09701cc`. The command in the receipts runs
`tests/conformance` and `tests/test_precommit_timeout.py`, with in-process turns
and one pytest worker. All 2,168 tests pass without skips or errors.

The receipts identify 1,739 memory scenarios and 380 SQLite scenarios. Auxiliary
runner and native deadline tests in the retained artifact are not scenario
receipts. PostgreSQL and Rust checks are recorded separately. The mapping of
shutdown and processing deadlines remains partial: no execution fills a missing
assertion or proves an untested lifecycle entry point. Volatile host, timestamp,
duration and local-path metadata is removed from the artifact.


## Core shutdown answers

`python-core-shutdown-answers-a7fac2f.xml` retains the clean run on Python
`a7fac2fc0e63bb82f18b7ef78557aca383840521`, with copied corpus and reviewed RFC
`14a09d13f65d1ff01101da3e053c991462f4bce4`. The command in `evidence.json`
runs `tests/conformance` with in-process turns and one pytest worker.
All 2,210 cases pass without skips, failures or errors: 1,784 memory scenarios,
393 SQLite scenarios and 33 auxiliary runner cases. Only the scenarios enter
the execution receipts. Host, timestamp, duration and local-path attributes
are removed; testcase classes, names and outcomes are preserved.

The new assertions cover an answer's observer closing the kit after a channel
response or an AFTER_BROADCAST send. The native retained-cursor witness in
`tests/test_kit_close_own_answer.py` is referenced as source evidence and is not
executed by this command. It supplies a temporal premise that an un-gated
scenario cannot establish on several workers. This receipt neither certifies
Rust execution nor closes the remaining shutdown annex, other stores or remote
executor variants. The linked RFC requirement remains partially covered.

## Discussion task names

`python-task-names-1280f23.xml` retains the clean run on Python
`1280f23489f044354d552703d99dcadf3eefc08e`, with copied corpus and reviewed RFC
`d5ee856f626f4266ff18f1bb3a0b8c682cba6fa5`. All 2,213 cases pass without skips,
failures or errors: 1,787 memory scenarios, 393 SQLite scenarios and 33 auxiliary
runner cases. Only the scenarios enter the execution receipts. Host, timestamp,
duration and local-path attributes are removed; classes, names and outcomes
are preserved.

The three added scenarios cover a relayed result and both task-status tool
installations naming a discussion worker by its handle, while internal task
records retain channel ids. They ran on memory only. The composite discussion
requirement remains partially covered; this receipt does not certify Rust,
remote executors or the remaining task-result paths.

The command records a portable output filename in place of its machine-local
destination. The same normalization applies to the four command arguments in
the earlier `python-core-shutdown-boundaries-0aa9b53` and
`python-core-shutdown-answers-a7fac2f` receipts. Only output destinations were
normalized; their retained XML, results and fingerprints are unchanged.

## Local executor and named room hooks

`python-kit-executor-43d2f2e.xml` retains the clean run on Python
`43d2f2e29020481721bddc422901276a4f8f8bde`, with copied corpus
`8e9a51f0a132f679cbfd6d6832e6dc8f1c7bf1a4` and reviewed RFC
`17d793e75512f562bc879329b94089a6c0fd59c2`. The run follows the approved
clarification that enabling the same name again preserves one activation and
its order; collisions with another room-hook registration remain refused.
The scenario corpus is unchanged by that clarification.

The receipts' command runs `tests/conformance` with in-process turns, asyncio
and one pytest worker. All 2,395 cases pass without skips, failures or errors:
1,899 memory scenarios, 409 SQLite scenarios and 87 auxiliary runner cases.
Only scenarios enter the two receipts; the nine new named-hook cases are
memory only. The XML keeps testcase identity and outcome, with host, timestamp
and local-path attributes removed and durations normalized to zero.

The links remain partial. This run does not certify the paired native API tests,
Rust, remote executors, real PostgreSQL or all lifecycle methods of the local
executor. The 75 previously published receipts remain unchanged.

## Configurable ACP external handlers

`python-acp-external-handler-5a7a968.xml` retains the scenario cases from the
clean run on Python `5a7a9683cd8c74bac850002cd4adfcc5a6e3dd25`, with copied
corpus `dd54079dc0fbce8f92ced67e317886f23fc75004`. Its RFC text is the one at
`07f7bf2b9ca7dd77b9bcbee91ad7c76bd34ea38a`; `dd54079` was the specs checkout
used for validation. All 2,107 memory scenarios and 567 SQLite scenarios
passed. The XML retains 2,675 cases from the shared-runner module, including
its corpus-copy check. The two receipts certify only the 2,674 scenario cases;
other native tests and PostgreSQL skips from the raw run are excluded.

The 43 added handler scenarios cover permission choices, policy admission,
unsupported overrides, reports and their failures. Five independently reviewed
RFC links remain partial: 76 assertions across 38 scenarios. These receipts
certify neither native handler lifecycle/concurrency tests, Rust execution,
Redis turns, PostgreSQL nor complete ACP conformance. All 114 earlier receipts
and 124 earlier links are preserved unchanged.

Three separate receipts retain the successful CI run
[43422098549](https://github.com/roomkit-live/roomkit/actions/runs/43422098549)
on that same Python commit, imported from its `integration-junit` artifact
with the official CI workflow verifier: 446 distinct PostgreSQL scenarios
passed; Redis turn mode passed 2,095 memory scenarios (12 skipped) and 558
SQLite scenarios (9 skipped). The skips retain their outcomes and receive no
execution credit. These CI receipts do not certify remote executors in another
process, real process death, native service tests or Rust. The earlier CI run
on the parent commit exposed reversed response rows in a native SQLite/Redis
verification test; the passing run retained here does not establish that this
intermittent issue has been fixed.

## Recording receipts

`conformance/record.py` writes every receipt from a JUnit report; none is
edited by hand. It records a Python report at the `python_commit` of
`evidence.json` only: whoever moves that commit moves it first, then records.
It reads the corpus the implementation copied (`tests/conformance/SPECS_COMMIT`
in roomkit, `conformance/SPECS_COMMIT` in roomkit-rs, at the recorded commit)
and the last commit of `roomkit-rfc.md`, which must match the checkout's RFC.

**The core's receipts are the in-memory defaults with the mocks**, since the
maintainer's decision of 2026-11-24 (TRACEABILITY.md, « Execution
receipts »): one Python receipt, backend `memory`, and roomkit-rs's two
`memory` passes. A store, a lock manager or a turn backend other than the
in-memory default is a provider of an interface the core holds: a pass of
the corpus on it is that provider's own test, which its implementation's CI
keeps running, and it is no longer recorded here. The sections below dated
before that decision describe receipts of such passes as well: they stay
recorded, unchanged, and are still verified, and so do the importer's rules
for them (`record.py ci` among them). Neither the importer nor the checker
refuses a new receipt of another backend: whoever records keeps the rule.

The retained report keeps only the testcases of the runner module of the
recorded backend (`tests.conformance.test_conformance`), each with its class,
its name and its outcome; a skip, failure or error keeps pytest's `type` and
`message`, with the directories of local paths cut out of the message. Hosts,
timestamps, durations, file and line attributes, properties, captured output
and tracebacks are dropped, and the suite counts are recomputed from the
cases kept. The command's `--junitxml` path becomes its file name. The
backend becomes one receipt, `<name>-<commit>-<backend>`. Its results, every
scenario case of that backend in the report with its outcome and the
scenario's hash at the copied corpus (a scenario with several cases in the
report takes the worst of them), are not stored: the checker reads them from
the retained report and the corpus. The receipt records their `counts` by
outcome and `results_sha256`, their fingerprint, and the check fails when the
report and the corpus no longer give those results. The import is refused
when the backend has no case in the report; when the command selects a
distributed turn mode, or names the turn-mode variable where its words cannot
tell it (a wrapper such as `flock` or `sh -c` around it: record the command
without its wrapper); when the command still names a local path; when the
implementation's copy of a scenario differs from the corpus; when the receipt
id is already recorded; or when the retained file exists with other content.

A local run is recorded with `record.py junit`, the command that ran after
`--`. The core's Python receipt, then the report regenerated:

```sh
uv run --no-project --python 3.13 --with jsonschema==4.26.0 \
  python conformance/record.py junit --python-repo ../roomkit \
  --junit ../roomkit/python-conformance.xml --name python-<lot> \
  --backend memory \
  -- env ROOMKIT_TEST_TURN_BACKEND=memory uv run pytest \
     tests/conformance -q --junitxml=python-conformance.xml
uv run --no-project --python 3.13 --with jsonschema==4.26.0 \
  python conformance/check.py --strict --traceability --update-traceability \
  --python-repo ../roomkit --rust-repo ../roomkit-rs
```

A roomkit-rs run is recorded with `record.py rust`, at the commit the
roomkit-rs checkout is on, a commit of roomkit-rs's main (CI reads only its
history): each `--junit` file, one pass of the runner, becomes
`rust-<commit>-<backend>-<runtime>.xml` and the receipt of the same name, with
the commit's first seven characters and `+` and `_` written `-`. The runner
writes the commit it ran at and whether tracked files differed from it; the
import is refused unless that is the checkout's commit, clean, so a file an
earlier run left is never recorded at a later commit. It is also refused when
the checkout has uncommitted changes to tracked files, when a file holds no
pass or several, when the pass left out a scenario of the copy
(`ROOMKIT_CONFORMANCE_FILTER` runs are not recorded), and for the reasons
above. The checker refuses a Rust receipt with a `scenario_filter`, or whose
id or file is not named after its commit, backend and runtime. The memory
runner's two passes come from one command, run with no distributed turn
backend configured:

```sh
uv run --no-project --python 3.13 --with jsonschema==4.26.0 \
  python conformance/record.py rust --rust-repo ../roomkit-rs \
  --junit ../roomkit-rs/target/conformance/memory-current_thread.xml \
  --junit ../roomkit-rs/target/conformance/memory-multi_thread_4.xml \
  -- env ROOMKIT_CONFORMANCE_JUNIT=target/conformance \
     cargo test -p roomkit --test conformance
```

The scenarios with `setup.executors` run in the memory passes of both
runners: roomkit-rs's on nodes of a distributed turn backend that share an
in-memory broker and registry, Python's on its in-memory turn backend, and
on such nodes for a setup with `processes` or an executor in a process of
its own. A pass that runs them across another backend's transport is that
backend's own test, not a receipt of the core.

## PostgreSQL and the Redis turn mode

`python-postgres-scenarios-6dc6edb.xml` retains the 447 cases of roomkit CI run
43363231272 on Python `6dc6edb3f58722247ff9f851b686f73bf124f543`, job
Integration, step "Run the shared scenarios on PostgreSQL": PostgreSQL 16 and
Redis 7 services, Python 3.12, `pytest -n auto`, each case on a schema of its
own. The copied corpus is `9552d7f4db41c05227e2f40cb0709029a37e9788`; the
RFC is `07f7bf2b9ca7dd77b9bcbee91ad7c76bd34ea38a`. All 447 cases passed. They
are 444 scenarios: 428 `test_scenario` cases (the scenarios whose contract
writes to the store, and every scenario with other processes) and 16
`test_shared_postgres_contract` cases, three of which also run a
slow-preparation variant. The receipt
`python-postgres-scenarios-6dc6edb-postgres` records 444 passes.

`python-redis-turns-6dc6edb.xml` retains the 2,629
`tests.conformance.test_conformance` cases of CI's Redis-pass command, restricted
to `tests/conformance`, run on a clean detached checkout of the same commit:
Linux, Python 3.13.3, pytest 9.1.1, pytest-xdist 3.8.0 and pytest-asyncio 1.4.0,
and a local Redis 7.4 (the `REDIS_URL` in the command). A lock and a CPU
affinity wrapped the command; neither changes what runs, and the recorded
command leaves them out. The whole run passed 2,736
cases and skipped 468, exit 0; the 447 PostgreSQL cases skip there by design,
the Redis pass unsetting `POSTGRES_DSN`. The receipts record:

- `python-redis-turns-6dc6edb-memory-redis-turns`: 2,063 scenarios, 2,051
  passed and 12 skipped;
- `python-redis-turns-6dc6edb-sqlite-redis-turns`: 565 scenarios, 556 passed
  and 9 skipped.

They select the same scenarios as `python-acp-permissions-6dc6edb-memory` and
`-sqlite`. The 21 skips are the cases marked `in_process`: 20 whose scripted
agent's turn calls the kit it holds, and `acp/tools-observer-reentry-bound`,
whose tool observer calls its captured kit. Across Redis such a turn reaches the
room through its TurnHost (RK-10.6.5-020); the receipts say skipped, so those
scenarios have no Redis pass. CI's own Redis pass at roomkit
`781f0c9d5fd01682e4f90285d942ba74fae2e0e7` (run 43379749129), whose tree
differs only by `ci.yml`, gives the same counts for these cases.

These receipts prove the named scenarios at that commit on real PostgreSQL, and
with the kit's turns carried by Redis to its own executor in the same process.
They do not prove PostgreSQL with turns across Redis, a real process death, an
executor in another process, the specialized PostgreSQL and Redis tests (store
contracts, advisory locks, multi-process and process-death tests), which stay
source evidence, or Rust. No receipt is merged with another.


## ACP history and host context

The lot at Python `97304f75780ad5862faba722dd3c7b2083b9c0c4` uses corpus
`d8ae5d29fab9a7f06fc8e9d3b88a4e09e3566cc0`.
`python-acp-context-97304f7.xml` records 2,136 memory scenarios and 568
SQLite variants. All 28 new `acp/context-*` scenarios passed in memory;
none is a SQLite variant. The copy-integrity check is retained without
scenario credit. Native codec, concurrency and callback tests remain separate
proofs, not shared execution receipts.

CI run [43448503184](https://github.com/roomkit-live/roomkit/actions/runs/43448503184)
on the same commit supplies three additional receipts through the official
workflow verifier: 447 PostgreSQL scenarios, 2,124 memory scenarios with Redis
turns (12 skipped), and 559 SQLite variants with Redis turns (9 skipped).
The 28 new context scenarios passed on memory with Redis turns. Skips are
preserved and never credited as passes.

The history link remains partial: its 23 reviewed assertions cover 19
scenarios. Host-contributor scenarios have execution receipts but receive no
new normative mapping here. These results do not certify a Rust remote
executor, process death, standalone ACP turns, or complete ACP/RFC compliance.
All 119 preceding receipts and 129 preceding links remain unchanged.

## ACP standing instructions (2026-11-13)

`python-acp-instructions-880e5a2.xml` records the targeted memory run of
`acp/instructions-*` on published Python `880e5a20ed13b841cbabb64ce36e99b7597c05fe`,
using corpus `79db2588615668f699cd85669c87c9cef43e323a`: 13 passing scenarios.
The four fixture validation tests in the raw run are not scenario results and
are excluded from this cleaned artifact. This is not a full-corpus, SQLite,
PostgreSQL or Redis receipt.

Two partial links carry 13 prompt-text assertions: eleven on standing
instructions (RK-6.4-040), two on literal copies of their runtime mark
(RK-6.4-020). They do not establish identity, Discussion integration, session
identifier changes, model output, native concurrency races or standalone turns.
The 124 earlier receipts and 130 earlier links remain unchanged.


## Standalone ACP instruction sessions

`python-acp-standalone-a23aa91.xml` retains 26 passing scenarios from clean Python
commit `a23aa91a5900d979480816aae7e2a1a7a2b0c435`, copied corpus
`34e9417e848eae68e7f8a8ba1c5f4e9be66bcc76`, on the memory store and in-process
turns. The receipt records the exact command and RFC revision. Its portable
JUnit report retains every selected scenario outcome and removes machine paths,
hostnames, timestamps and durations.

The scenarios exercise temporary session scope, prompt isolation, room cursor
preservation and reply catch-up, setup and copied configuration, cancellation,
invalidation, detachment and response observation before session release. Two
partial links add 18 reviewed wire/timeline assertions. Native reader and
cancellation boundaries, the active-turn observer regression, Rust and service
backends are separate checks; this receipt gives them no execution credit.
The 125 earlier receipts and 132 earlier links remain unchanged.

## Allowed-tool catalogue in a local AI turn

`python-tool-allowed-catalogue-26b34d0.xml` records 14 passing scenarios from
clean Python commit `26b34d0bf53e60838f87167103c61c3fb64459ec`, copied corpus
`7492f083892b260b1fa2b041ac6051ffda6deef5`, on the memory store and in-process
turns. The receipt pins RFC revision `48c0af4a992bc3c8b0243288ce71415dedaecd98`
and the exact command. It covers the resolved catalogue, sequential room
configuration, policy denial, round withdrawals, skill-hidden tools, generation
hook changes, and Tool Search presentation, in both streaming modes.

The partial evidence link describes only the observed getter results and wire
assertions. Native context lifetime checks, Rust runs, SQL stores and Redis
turns receive no execution credit from this receipt. Rust's two skill-gating
cases still fail during setup and remain tracked by RMK-1709.

The source reference pin advances to the receipt's Python commit. Three native
references in existing links are refreshed for two tests already changed on
Python main (RMK-1705 and RMK-1707); this adds no shared execution credit.
All 135 preceding receipts remain unchanged.


## MCP tool dictionaries and deadline witnesses

The targeted memory receipt at clean Python `2b7515cd03aff0b36ebb5818e3c0cfd303f7a941` records six passing
scenarios: four new `mcp-host/tool-dictionaries-*` cases and the two existing
MCP timeout witnesses with their caller deadlines adjusted to one second.
The copied corpus and exact command are pinned in the generated receipt.
The dictionary cases cover exact model fields, catalogue order, filtering and
pagination, connection guards, empty catalogues and absence of relisting.
The deadline cases retain their exact request/result oracles and the ten-second
harness bound; they do not certify millisecond scheduling precision.

Native ownership and fail-fast fixture tests remain separate proofs. No Rust,
SQL-store, Redis-turn or full-corpus execution credit is inferred from this
receipt. Prior receipts are retained as historical runs; none is relabeled as
an execution of the updated timeout scenarios. The new normative link remains
partial, and raw results, schema validation and served-skill consumers stay open.

## Role policy in text turns

`python-role-turns-2053261.xml` records 36 passing role-policy scenarios at
published Python commit `20532614d24f6d6f920a66e66e5fb3e3de4ddae6`, with corpus
`7edbe4928663bf4711f95aaa1fbd36c0acdd2d10`, the memory store and in-process
turns. The receipt pins the exact command and RFC revision. Both provider
modes exercise participant selection, restriction and replacement, role changes,
concurrent isolation, declarations and dispatch, allowed-name readers, skills,
scripts, Tool Search and MCP names.

The search/list cases assert positive membership and independently exclude both
a role-denied tool and a skill-gated tool from each result. Native model,
unmatched-participant and context-lifetime tests remain separate proofs. The
partial requirement link receives no additional scope from this receipt; Rust,
SQL stores, Redis turns, sandbox, planner and realtime paths are not executed
by it. All prior execution receipts remain unchanged.

## Provider-served text tool calls

`python-provider-served-470903e.xml` retains 44 passing scenarios from clean,
published Python `470903e10cf5fff7c1213fe3ec65aecd119bbdd1`, copied corpus
`c20267e7ebe8007ba41853c5537d54d1334713bc`, with the memory store and explicitly
selected in-process turns. The receipt records the pytest invocation and RFC
revision, omitting the CPU-affinity and scheduling-priority wrappers used for
the local run. Its artifact preserves testcase identity and outcome, without local
paths, hostnames, timestamps or durations.

The two partial links cover provider-owned call markers, original outcomes,
local-name collisions, reports, repeated wire ids, mixed replay, bounded copies
and stopped/cut boundaries in the two text provider modes. Native carrier and
cancellation tests remain separate source evidence. This receipt gives no
credit to Rust execution, external-tool-handler integration, media/realtime
execution, SQL stores or distributed turns, and does not complete either broad
RFC source unit. All 141 preceding execution receipts remain unchanged.

## roomkit-rs memory and SQLite passes (2026-11-17)

`rust-b085289-memory-current-thread.xml`,
`rust-b085289-memory-multi-thread-4.xml` and
`rust-b085289-sqlite-current-thread.xml` retain the three passes of roomkit-rs
`b085289744732833d9fa94bd3921e85b0b0d8cba`, a clean commit of its main whose CI
passed, run on Linux with Rust 1.99.1:

```sh
ROOMKIT_CONFORMANCE_JUNIT=target/conformance cargo test -p roomkit --test conformance
ROOMKIT_CONFORMANCE_JUNIT=target/conformance cargo test -p roomkit-sqlite --test conformance
```

The copied corpus is `50f6b54077922295c254f46fef5b18c740816187`; the RFC is
`2f35a764a425fe69453e22bdba378482673c7e34`. Each pass holds the 3083 scenarios
of the copy: 3032 passed and 51 skipped, the scenarios that need a turn
executor apart (RFC §10.6.7), and none failed. They are the first Rust
receipts. They give no credit to PostgreSQL, to roomkit-rs's later commits,
or to specialized tests. The 142 earlier execution receipts are unchanged.

## §10.4 rule links: Python and roomkit-rs passes (2026-11-18)

`python-rule-links-98a547a.xml` retains the memory and SQLite cases of one run
of clean, published Python `98a547aab38e5bf1686d9fe0cf6bc5a011568924`, on Linux
with Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0
(four workers), the memory and SQLite stores and in-process turns. The receipt
records the pytest invocation, omitting the CPU-affinity wrapper used for the
local run. All 3083 memory cases and all 630 SQLite cases passed.

`rust-f91889a-memory-current-thread.xml`,
`rust-f91889a-memory-multi-thread-4.xml` and
`rust-f91889a-sqlite-current-thread.xml` retain the three passes of roomkit-rs
`f91889a6056921e0984316dc29d585f613bc001d`, a clean commit of its main, run
with Rust 1.99.1 by the two commands of the section above. Each holds the 3083
scenarios of the copy: 3032 passed, 51 skipped (RFC §10.6.7), none failed.

Both copies are corpus `e0d8ce7c805d151e47f941503781e6fe48fde26b`, where the
scenarios testing RFC §10.4 cite its units (RMK-1775); the RFC is
`607b5456ea01a23df950c088c6faea9f8c042d57`. The evidence's `python_commit` moved
to the Python commit first; two specialized tests changed since the previous
one, and their links were reread before their hashes were pinned again: the
room-timer test injects one more callback, and the composition test opts in to
tool-call text, its assertions unchanged. These receipts give no credit to
PostgreSQL, the Redis turn mode or specialized tests. The 145 earlier execution
receipts are unchanged.

## Core rule links: Python and roomkit-rs passes (2026-11-18)

`python-rule-links-0512777.xml` retains the memory and SQLite cases of one run
of clean, published Python `05127770f2c6ed6070c92afc825cc8ea747ff440`, on Linux
with Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0
(four workers), the memory and SQLite stores and in-process turns. The receipt
records the pytest invocation, omitting the suite-lock and CPU-affinity
wrappers used for the local run. All 3085 memory cases and all 632 SQLite
cases passed.

`rust-1e9c1b4-memory-current-thread.xml`,
`rust-1e9c1b4-memory-multi-thread-4.xml` and
`rust-1e9c1b4-sqlite-current-thread.xml` retain the three passes of roomkit-rs
`1e9c1b4d4ab18239234d33001a7ca637f0ab92ac`, a clean commit of its main, run
with Rust 1.99.1 by the two commands of "roomkit-rs memory and SQLite passes
(2026-11-17)", through a local wrapper that waits for a free build slot and
memory, then sets cargo's build variables, its priority and its CPU affinity.
Each holds the 3085 scenarios of the copy: 3034 passed, 51 skipped (RFC
§10.6.7), none failed.

Both copies are corpus `426538a95ab0c52aa393a32c4a05ae405666311c`, where the
scenarios testing the core sections (5, 7, 9 and 10) cite their units
(RMK-1784); the RFC is `7862465e8e83ca752335b11089cd4571392ebc91`. The
evidence's `python_commit` moved to the Python commit first; one specialized
test changed since the previous one, and its link was reread before its hash
was pinned again: the local executor's query test also checks that a
declaration-only channel is neither hosted, declared nor taken, and what it
proves for its link is unchanged. These receipts give no credit to PostgreSQL,
the Redis turn mode or specialized tests. The 150 earlier execution receipts
are unchanged.

## Receipts after the A wave (2026-11-19)

`python-rule-links-929f9dc.xml` retains the memory and SQLite cases of one run
of clean, published Python `929f9dc7fa1cd70907b6ece5fea89f8ff7979f52`, on Linux
with Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0
(four workers), the memory and SQLite stores and in-process turns. The receipt
records the pytest invocation, omitting the suite-lock and CPU-affinity
wrappers used for the local run. All 3231 memory cases and all 654 SQLite
cases passed.

`python-postgres-scenarios-929f9dc.xml` and `python-redis-turns-929f9dc.xml`
retain the reports of roomkit CI run 44627271347 on the same commit, job
Integration (PostgreSQL 16 and Redis 7 services, Python 3.12), recorded by
`record.py ci` as "PostgreSQL and the Redis turn mode" describes. The
PostgreSQL report holds 522 cases, all passed: 519 scenarios, 503
`test_scenario` cases and 16 `test_shared_postgres_contract` scenarios, three
of which also run a slow-preparation variant. The Redis turn-mode report holds
the 3885 scenario cases of `tests.conformance.test_conformance`; the receipts
record:

- `python-redis-turns-929f9dc-memory-redis-turns`: 3231 scenarios, 3209
  passed and 22 skipped;
- `python-redis-turns-929f9dc-sqlite-redis-turns`: 654 scenarios, 643 passed
  and 11 skipped.

The 33 skipped cases are those marked `in_process`: 28 whose scripted agent's
turn calls the kit it holds, and 5 whose ACP tool observer calls its captured
kit. Across Redis such a turn reaches the room through its TurnHost
(RK-10.6.5-020); the receipts say skipped, so those cases have no Redis pass.

`rust-80c1a32-memory-current-thread.xml`,
`rust-80c1a32-memory-multi-thread-4.xml`,
`rust-80c1a32-sqlite-current-thread.xml` and
`rust-80c1a32-postgres-current-thread.xml` retain the four passes of
roomkit-rs `80c1a32a00e3d901afd8a6cc4619eac2571906f0`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)". Memory and SQLite ran by the two
commands of "roomkit-rs memory and SQLite passes (2026-11-17)"; PostgreSQL,
the first Rust receipt on that store, ran against a local PostgreSQL 16
server of its own, with trust authentication and no `REDIS_URL`:

```sh
ROOMKIT_CONFORMANCE_JUNIT=target/conformance \
  POSTGRES_DSN='postgresql://postgres@127.0.0.1:55433/postgres?sslmode=disable' \
  cargo test -p roomkit-postgres --test conformance
```

Each holds the 3231 scenarios of the copy: 3152 passed, 79 skipped, none
failed. The 79 are the scenarios with `setup.executors`, which roomkit-rs
runs only when `REDIS_URL` names a Redis server ("§10.6.7: this pass has no
Redis turn executor").

Both copies are corpus `5afdbf7d2c82d9a5775d2bd3811dabdf6826e667`, after the
A wave of scenarios for the core's units; the RFC is
`2bd49dcef27e996f81ec058932880f73f5a88ce1`. The evidence's `python_commit`
moved to the Python commit first; no pinned test changed since `05127770f`.
These receipts give no credit to specialized tests, to PostgreSQL with turns
across Redis, or to roomkit-rs's turn executors on Redis. The 155 earlier
execution receipts are unchanged.

## roomkit-rs Redis executor passes (2026-11-19)

`rust-773311e-memory-redis-executors-current-thread.xml`,
`rust-773311e-memory-redis-executors-multi-thread-4.xml`,
`rust-773311e-sqlite-redis-executors-current-thread.xml` and
`rust-773311e-postgres-redis-executors-current-thread.xml` retain the Redis
executor passes of roomkit-rs `773311efae440c2b2b88a37674cfc34396b1b014`, a
clean commit of its main and the first whose runner names that pass, run with
Rust 1.99.1 through the local wrapper of "Core rule links: Python and
roomkit-rs passes (2026-11-18)", against a local Redis 7.4 server of their own
(the `REDIS_URL` of each command), and, for PostgreSQL, a local PostgreSQL 16
server with trust authentication:

```sh
REDIS_URL=redis://127.0.0.1:56381 ROOMKIT_CONFORMANCE_JUNIT=target/conformance \
  cargo test -p roomkit --features redis --test conformance
REDIS_URL=redis://127.0.0.1:56381 ROOMKIT_CONFORMANCE_JUNIT=target/conformance \
  cargo test -p roomkit-sqlite --test conformance
REDIS_URL=redis://127.0.0.1:56381 ROOMKIT_CONFORMANCE_JUNIT=target/conformance \
  POSTGRES_DSN='postgresql://postgres@127.0.0.1:55434/postgres?sslmode=disable' \
  cargo test -p roomkit-postgres --test conformance
```

Each holds the 3231 scenarios of the copy, all passed. The 79 with
`setup.executors`, which the plain passes of "Receipts after the A wave
(2026-11-19)" skip, ran with the room's owner and its executors reaching
each other across that Redis, all in the test's process; every other scenario
ran in process, as in the plain passes. The copy is corpus
`5afdbf7d2c82d9a5775d2bd3811dabdf6826e667`, the plain passes' own; the RFC is
`2bd49dcef27e996f81ec058932880f73f5a88ce1`. These receipts give no credit to
the other scenarios' turns across Redis (Python's Redis turn mode), to an
executor in another process or a process death, or to specialized tests. The
164 earlier execution receipts are unchanged.

## Receipts after the B series (2026-11-21)

`python-rule-links-ddb805b.xml` retains the memory and SQLite cases of one run
of clean, published Python `ddb805bae34761ded35a5b89b0ba12aa8fa03b0e`, on Linux
with Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0
(four workers), the memory and SQLite stores and in-process turns. The receipt
records the pytest invocation, omitting the suite-lock and CPU-affinity
wrappers used for the local run. Of the 3393 memory cases, 3386 passed and 7
were skipped; of the 758 SQLite cases, 752 passed and 6 were skipped. The
skipped cases need Redis: six scenarios of independent turn owners, on both
stores ("independent turn owners require REDIS_URL"), and, on memory, the
CPU-busy turn on an executor in a process of its own ("needs the Redis turn
mode"). The Redis turn-mode receipts below run them.

`python-postgres-scenarios-ddb805b.xml` and `python-redis-turns-ddb805b.xml`
retain the reports of roomkit CI run 44848055034 on the same commit, job
Integration (PostgreSQL 16 and Redis 7 services, Python 3.12), recorded by
`record.py ci` as "PostgreSQL and the Redis turn mode" describes. The
PostgreSQL report holds 582 cases, all passed: 579 scenarios, 563
`test_scenario` cases and 16 `test_shared_postgres_contract` scenarios, three
of which also run a slow-preparation variant. The Redis turn-mode report holds
the 4151 scenario cases of `tests.conformance.test_conformance`; the receipts
record:

- `python-redis-turns-ddb805b-memory-redis-turns`: 3393 scenarios, 3371
  passed and 22 skipped;
- `python-redis-turns-ddb805b-sqlite-redis-turns`: 758 scenarios, 747 passed
  and 11 skipped.

The 33 skipped cases are those marked `in_process`, as in "Receipts after the
A wave (2026-11-19)": 28 whose scripted agent's turn calls the kit it holds,
and 5 whose ACP tool observer calls its captured kit.

`rust-cf4ec2e-memory-current-thread.xml`,
`rust-cf4ec2e-memory-multi-thread-4.xml`,
`rust-cf4ec2e-sqlite-current-thread.xml` and
`rust-cf4ec2e-postgres-current-thread.xml` retain the four plain passes of
roomkit-rs `cf4ec2e28682bfc6e6705c4b102cf500af1e3f96`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)", by the commands of "Receipts after
the A wave (2026-11-19)", PostgreSQL against a local PostgreSQL 16 server of
their own (the `POSTGRES_DSN` of its command), with no `REDIS_URL`. Each holds
the 3393 scenarios of the copy: 3237 passed, 150 skipped and 6 failed. The
150 are the 46 below and the 104 other scenarios with `setup.executors`.

`rust-cf4ec2e-memory-redis-executors-current-thread.xml`,
`rust-cf4ec2e-memory-redis-executors-multi-thread-4.xml`,
`rust-cf4ec2e-sqlite-redis-executors-current-thread.xml` and
`rust-cf4ec2e-postgres-redis-executors-current-thread.xml` retain the Redis
executor passes of the same commit, by the commands of "roomkit-rs Redis
executor passes (2026-11-19)", against a local Redis 7.4 server of their own
(the `REDIS_URL` of each command) and, for PostgreSQL, the same PostgreSQL
server. Each holds the 3393 scenarios: 3341 passed, 46 skipped and 6 failed.
The 104 scenarios with `setup.executors` that the plain passes skip ("§10.6.7:
this pass has no Redis turn executor") ran with the room's owner and its
executors reaching each other across that Redis, all in the test's process;
every other scenario ran in process, as in the plain passes.

In every Rust receipt:

- 46 scenarios are skipped because they name a feature in `requires_features`
  that roomkit-rs's runner does not provide ("missing scenario features:
  voice" and so on): voice 17, realtime 11, conference 5, video 4,
  message_session 2, recording 2, scoring 2, conference with realtime 1,
  executor_media 1 and protocol_trace 1;
- 6 scenarios fail as the known failures the runner lists, which the suite
  expects to fail ("known failure: RMK-…" in each case's message): the two
  `reentrancy/` scenarios of a call under a lock the host holds (RMK-1828,
  §9.5.1 Reentrance), and four `tools/` scenarios whose hooks' or observers'
  context read fails (RMK-1837, §9.3 and §10.6.6).

Both copies are corpus `e627773ff7af777bc2be422a77232dc3b7bdafc7`, after the
B series of runner steps for the core's units; the RFC is
`f281e675f4c7b2f06134c92bca9cfe8e55215b61`. The evidence's `python_commit`
moved to the Python commit first. Two specialized tests changed since
`929f9dc7f`, and their links were reread before their hashes were pinned
again: each now gives the kit its close grace through the kit's public
`close_grace` option instead of patching the module's default, and what it
proves for its link is unchanged. These receipts give no credit to
specialized tests, to an executor in another process or a process death in
roomkit-rs, or to a scenario a runner skips or lists as a known failure. The
168 earlier execution receipts are unchanged.

## Receipts on the gap-free core (2026-11-21)

`python-rule-links-1bb12d0.xml` retains the memory and SQLite cases of one run
of clean, published Python `1bb12d025296ee1c5f14b82267462fc4d13104a6`, on Linux
with Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0
(four workers), the memory and SQLite stores and in-process turns, by the
command of "Receipts after the B series (2026-11-21)", without its suite-lock
and CPU-affinity wrappers. Of the 3397 memory cases, 3389 passed and 8 were
skipped; of the 759 SQLite cases, 753 passed and 6 were skipped. The skipped
cases need Redis: six scenarios of independent turn owners, on both stores
("independent turn owners require REDIS_URL"), and, on memory, two scenarios of
an executor in a process of its own ("needs the Redis turn mode"). The Redis
turn-mode receipts below run them.

`python-postgres-scenarios-1bb12d0.xml` and `python-redis-turns-1bb12d0.xml`
retain the reports of roomkit CI run 44927477781 on the same commit, job
Integration (PostgreSQL 16 and Redis 7 services, Python 3.12), recorded by
`record.py ci` as "PostgreSQL and the Redis turn mode" describes. The
PostgreSQL report holds 583 cases, all passed: 580 scenarios, 564
`test_scenario` cases and 16 `test_shared_postgres_contract` scenarios, three
of which also run a slow-preparation variant. The Redis turn-mode report holds
the 4156 scenario cases of `tests.conformance.test_conformance`; the receipts
record:

- `python-redis-turns-1bb12d0-memory-redis-turns`: 3397 scenarios, 3375
  passed and 22 skipped;
- `python-redis-turns-1bb12d0-sqlite-redis-turns`: 759 scenarios, 748 passed
  and 11 skipped.

The 33 skipped cases are those marked `in_process`, as in "Receipts after the
A wave (2026-11-19)": 28 whose scripted agent's turn calls the kit it holds,
and 5 whose ACP tool observer calls its captured kit.

`rust-70b6905-memory-current-thread.xml`,
`rust-70b6905-memory-multi-thread-4.xml`,
`rust-70b6905-sqlite-current-thread.xml` and
`rust-70b6905-postgres-current-thread.xml` retain the four plain passes of
roomkit-rs `70b690589fa75f7ac8899fb550328fad7709d41a`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)", by the commands of "Receipts after
the A wave (2026-11-19)", PostgreSQL against a local PostgreSQL 16 server of
their own (the `POSTGRES_DSN` of its command), with no `REDIS_URL`. Each holds
the 3397 scenarios of the copy: 3245 passed, 152 skipped and none failed. The
152 are the 46 below and the 106 other scenarios with `setup.executors`
("§10.6.7: this pass has no Redis turn executor").

`rust-70b6905-memory-redis-executors-current-thread.xml`,
`rust-70b6905-memory-redis-executors-multi-thread-4.xml`,
`rust-70b6905-sqlite-redis-executors-current-thread.xml` and
`rust-70b6905-postgres-redis-executors-current-thread.xml` retain the Redis
executor passes of the same commit, by the commands of "roomkit-rs Redis
executor passes (2026-11-19)", against a local Redis 7.4 server of their own
(the `REDIS_URL` of each command) and, for PostgreSQL, the same PostgreSQL
server. Each holds the 3397 scenarios: 3351 passed, 46 skipped and none
failed. The 106 scenarios with `setup.executors` that the plain passes skip
ran with the room's owner and its executors reaching each other across that
Redis, all in the test's process; every other scenario ran in process, as in
the plain passes.

In every Rust receipt, 46 scenarios are skipped because they name a feature in
`requires_features` that roomkit-rs's runner does not provide ("missing
scenario features: voice" and so on): voice 17, realtime 11, conference 5,
video 4, message_session 2, recording 2, scoring 2, conference with realtime 1,
executor_media 1 and protocol_trace 1. No scenario fails: the runners'
known-failure lists are empty at this commit, the six scenarios of RMK-1828
and RMK-1837 passing on every pass.

Both copies are corpus `a4e1fe888aa51a8784ff8ad6ccea945f3b506dcc`, the core
with no `must` gap; the RFC is `1956291a718c70dee3391258b72290d1548554c1`,
whose amended RK-10.1-104 no earlier receipt ran. The evidence's
`python_commit` moved to the Python commit first. No specialized test pinned
by a link changed since `ddb805bae34761ded35a5b89b0ba12aa8fa03b0e`, so no hash
was pinned again. These receipts give no credit to specialized tests, to an
executor in another process or a process death in roomkit-rs, or to a
scenario a runner skips. The 181 earlier execution receipts are unchanged.

## Receipts closing phases 1 to 5 (2026-11-22)

`python-rule-links-651ae82.xml` retains the memory and SQLite cases of one run
of clean, published Python `651ae82c198066cc771ad2fcfdc6995fdad25c99`, on Linux
with Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0
(four workers), the memory and SQLite stores and in-process turns, by the
command of "Receipts after the B series (2026-11-21)", without its suite-lock
and CPU-affinity wrappers. Of the 3393 memory cases, 3385 passed and 8 were
skipped; of the 760 SQLite cases, 754 passed and 6 were skipped. The skipped
cases need Redis: six scenarios of independent turn owners, on both stores
("independent turn owners require REDIS_URL"), and, on memory, two scenarios of
an executor in a process of its own ("an executor in a process of its own needs
the Redis turn mode"). The Redis turn-mode receipts below run them.

`python-postgres-scenarios-651ae82.xml` and `python-redis-turns-651ae82.xml`
retain the reports of roomkit CI run 45070246854 on the same commit, job
Integration (PostgreSQL 16 and Redis 7 services, Python 3.12), recorded by
`record.py ci` as "PostgreSQL and the Redis turn mode" describes. The
PostgreSQL report holds 584 cases, all passed: 581 scenarios, 565
`test_scenario` cases and 16 `test_shared_postgres_contract` scenarios, three
of which also run a slow-preparation variant. The Redis turn-mode report holds
the 4153 scenario cases of `tests.conformance.test_conformance`; the receipts
record:

- `python-redis-turns-651ae82-memory-redis-turns`: 3393 scenarios, 3371
  passed and 22 skipped;
- `python-redis-turns-651ae82-sqlite-redis-turns`: 760 scenarios, 749 passed
  and 11 skipped.

The 33 skipped cases are those marked `in_process`, as in "Receipts after the
A wave (2026-11-19)": 28 whose scripted agent's turn calls the kit it holds,
and 5 whose ACP tool observer calls its captured kit.

`rust-8f49956-memory-current-thread.xml`,
`rust-8f49956-memory-multi-thread-4.xml`,
`rust-8f49956-sqlite-current-thread.xml` and
`rust-8f49956-postgres-current-thread.xml` retain the four plain passes of
roomkit-rs `8f499568980516accf7c06f6110bdb4c451342b7`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)", by the commands of "Receipts after
the A wave (2026-11-19)", PostgreSQL against a local PostgreSQL 16 server of
their own (the `POSTGRES_DSN` of its command), with no `REDIS_URL`. Each holds
the 3393 scenarios of the copy: 3240 passed, 153 skipped and none failed. The
153 are the 46 below and the 107 other scenarios with `setup.executors`
("§10.6.7: this pass has no Redis turn executor").

`rust-8f49956-memory-redis-executors-current-thread.xml`,
`rust-8f49956-memory-redis-executors-multi-thread-4.xml`,
`rust-8f49956-sqlite-redis-executors-current-thread.xml` and
`rust-8f49956-postgres-redis-executors-current-thread.xml` retain the Redis
executor passes of the same commit, by the commands of "roomkit-rs Redis
executor passes (2026-11-19)", against a local Redis 7.4 server of their own
(the `REDIS_URL` of each command) and, for PostgreSQL, the same PostgreSQL
server. Each holds the 3393 scenarios: 3347 passed, 46 skipped and none
failed. The 107 scenarios with `setup.executors` that the plain passes skip
ran with the room's owner and its executors reaching each other across that
Redis, all in the test's process; every other scenario ran in process, as in
the plain passes.

In every Rust receipt, 46 scenarios are skipped because they name a feature in
`requires_features` that roomkit-rs's runner does not provide ("missing
scenario features: voice" and so on): voice 17, realtime 11, conference 5,
video 4, message_session 2, recording 2, scoring 2, conference with realtime 1,
executor_media 1 and protocol_trace 1. No scenario fails: the runners'
known-failure lists are empty at this commit.

Both copies are corpus `bd9fc0c3f2eeeff6f41b91c0ea589e55a7508502`, after the
text and services sections were split into units with a level and cited, the
RFC amendments of that work, and the corpus lost its vendor names; the RFC is
`b3dbced626d0f2c52312833a710f3755e2508a3e`. The evidence's `python_commit`
moved to the Python commit first. One specialized test pinned by a link
changed since
`1bb12d025296ee1c5f14b82267462fc4d13104a6`, and its link was reread before its
hash was pinned again: its streamed round ends with the closed stop reason
`tool_calls` instead of a provider's own word, and what it proves for its link
is unchanged. These receipts give no credit to specialized tests, to an
executor in another process or a process death in roomkit-rs, or to a
scenario a runner skips. The 194 earlier execution receipts are unchanged.

## Receipts closing phase 6 step 1 (2026-11-23)

`python-rule-links-91320ac.xml` retains the memory and SQLite cases of one run
of clean, published Python `91320acb5d3fb53b50ea63d69764fdacc420297b`, on Linux
with Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0
(four workers), the memory and SQLite stores and in-process turns, by the
command of "Receipts after the B series (2026-11-21)", without its suite-lock
and CPU-affinity wrappers. Of the 3393 memory cases, 3385 passed and 8 were
skipped; of the 760 SQLite cases, 754 passed and 6 were skipped. The skipped
cases need Redis: six scenarios of independent turn owners, on both stores
("independent turn owners require REDIS_URL"), and, on memory, two scenarios of
an executor in a process of its own ("an executor in a process of its own needs
the Redis turn mode"). The Redis turn-mode receipts below run them.

`python-postgres-scenarios-91320ac.xml` and `python-redis-turns-91320ac.xml`
retain the reports of roomkit CI run 45238320483 on the same commit, job
Integration (PostgreSQL 16 and Redis 7 services, Python 3.12), recorded by
`record.py ci` as "PostgreSQL and the Redis turn mode" describes. The
PostgreSQL report holds 584 cases, all passed: 581 scenarios, 565
`test_scenario` cases and 16 `test_shared_postgres_contract` scenarios, three
of which also run a slow-preparation variant. The Redis turn-mode report holds
the 4153 scenario cases of `tests.conformance.test_conformance`; the receipts
record:

- `python-redis-turns-91320ac-memory-redis-turns`: 3393 scenarios, 3371
  passed and 22 skipped;
- `python-redis-turns-91320ac-sqlite-redis-turns`: 760 scenarios, 749 passed
  and 11 skipped.

The 33 skipped cases are those marked `in_process`, as in "Receipts after the
A wave (2026-11-19)": 28 whose scripted agent's turn calls the kit it holds,
and 5 whose ACP tool observer calls its captured kit.

`rust-63dccad-memory-current-thread.xml`,
`rust-63dccad-memory-multi-thread-4.xml`,
`rust-63dccad-sqlite-current-thread.xml` and
`rust-63dccad-postgres-current-thread.xml` retain the four plain passes of
roomkit-rs `63dccadcd4c747ab7f98989f94349820fa3f805f`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)", by the commands of "Receipts after
the A wave (2026-11-19)", PostgreSQL against a local PostgreSQL 16 server of
their own (the `POSTGRES_DSN` of its command), with no `REDIS_URL`. Each holds
the 3393 scenarios of the copy: 3240 passed, 153 skipped and none failed. The
153 are the 46 below and the 107 other scenarios with `setup.executors`
("§10.6.7: this pass has no Redis turn executor").

`rust-63dccad-memory-redis-executors-current-thread.xml`,
`rust-63dccad-memory-redis-executors-multi-thread-4.xml`,
`rust-63dccad-sqlite-redis-executors-current-thread.xml` and
`rust-63dccad-postgres-redis-executors-current-thread.xml` retain the Redis
executor passes of the same commit, by the commands of "roomkit-rs Redis
executor passes (2026-11-19)", against a local Redis 7.4 server of their own
(the `REDIS_URL` of each command) and, for PostgreSQL, the same PostgreSQL
server. Each holds the 3393 scenarios: 3347 passed, 46 skipped and none
failed. The 107 scenarios with `setup.executors` that the plain passes skip
ran with the room's owner and its executors reaching each other across that
Redis, all in the test's process; every other scenario ran in process, as in
the plain passes.

In every Rust receipt, 46 scenarios are skipped because they name a feature in
`requires_features` that roomkit-rs's runner does not provide ("missing
scenario features: voice" and so on): voice 17, realtime 11, conference 5,
video 4, message_session 2, recording 2, scoring 2, conference with realtime 1,
executor_media 1 and protocol_trace 1. roomkit-rs has no code for the media
of §12 (voice, realtime voice, video, conference, recording), so it reports
those scenarios skipped, as the phase 6 plan decided. No scenario fails: the
runners' known-failure lists are empty at this commit.

Both copies are corpus `72252e243777adedd92e5eec2fac396cec4c68e0`, after §12
was split into units with a level and cited, the `phase6` gaps outside §12
were reclassed, and §12 and Appendix A lost their vendor wire and named
backends; the RFC is `9e407ff7df2c5f211915d49a37419b076014a406`. The
evidence's `python_commit` moved to the Python commit first. No specialized
test pinned by a link changed since
`651ae82c198066cc771ad2fcfdc6995fdad25c99`, so none was pinned again. These
receipts give no credit to specialized tests, to an executor in another
process or a process death in roomkit-rs, or to a scenario a runner skips. The
207 earlier execution receipts are unchanged.

## Receipts closing phase 6 step 2a (2026-11-24)

`python-rule-links-1ee7ec3.xml` retains the cases of one run of clean,
published Python `1ee7ec379dee1e17c49a1949ad7ce8756c132606`, on Linux with
Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0 (four
workers), in-process turns, by the command of "Receipts after the B series
(2026-11-21)", without its suite-lock and CPU-affinity wrappers. Its receipt,
`python-rule-links-1ee7ec3-memory`, records the 3424 memory cases: 3416 passed
and 8 were skipped. The skipped cases need a distributed turn backend: six
scenarios of independent turn owners and two of an executor in a process of
its own, each skip saying what it needs.

`rust-abb899e-memory-current-thread.xml` and
`rust-abb899e-memory-multi-thread-4.xml` retain the memory passes of
roomkit-rs `abb899e4593b0a8ff83c556d57e56f9a9d83ea07`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)", by the memory command of
"Recording receipts", with no distributed turn backend configured. Each
holds the 3424 scenarios of the copy: 3261 passed, 163 skipped and none
failed. The 163 are 56 scenarios that name a feature in `requires_features`
that roomkit-rs's runner does not provide ("missing scenario features: voice"
and so on): voice 18, realtime 12, conference 7, video 5, source_provider 3,
conference with realtime 2, message_session 2, protocol_trace 2, recording 2,
scoring 2 and executor_media 1; and the 107 other scenarios with
`setup.executors`, whose skip cites §10.6.7: the pass has no distributed turn
executor. The
runner provides none of those features; for the media of §12 (voice, realtime
voice, video, conference, recording), roomkit-rs has no code, as the phase 6
plan decided. No scenario fails: the runner's known-failure list is empty at
this commit.

Both copies are corpus `8dd82ebeeda59d8302668beac7230f14309b782a`, after the
core's close gaps were closed with new runner steps and scenarios, the §12
suspects were probed, §12, a few units of §6 and Appendix A were amended, and
a streamed text came to name the row it follows; the RFC is
`4293f85da70f4637dc7254eabd2d1f52330812c0`. The evidence's `python_commit`
moved to the Python commit first. No specialized test pinned by a link
changed since `91320acb5d3fb53b50ea63d69764fdacc420297b`, so none was pinned
again. These receipts give no credit to a store or a turn backend other than
the in-memory defaults, to specialized tests or to a scenario a runner skips;
the cases of another store the Python report also holds are not recorded. The 220 earlier
execution receipts are unchanged.

## Receipts after the voice and realtime families (2026-11-25)

`python-rule-links-452ae63.xml` retains the cases of one run of clean,
published Python `452ae6397f70661e0ec0f2c8db3000398f904c41`, on Linux with
Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0 (four
workers), in-process turns, by the command of "Receipts after the B series
(2026-11-21)", without its suite-lock and CPU-affinity wrappers. Its receipt,
`python-rule-links-452ae63-memory`, records the 3719 memory cases: 3710 passed
and 9 were skipped. The skipped cases need a distributed turn backend: seven
scenarios of independent turn owners and two of an executor in a process of
its own, each skip saying what it needs.

`rust-01f8c78-memory-current-thread.xml` and
`rust-01f8c78-memory-multi-thread-4.xml` retain the memory passes of
roomkit-rs `01f8c789fb590ee393f20518f8cda906013a2938`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)", by the memory command of
"Recording receipts", with no distributed turn backend configured. Each
holds the 3719 scenarios of the copy: 3265 passed, 454 skipped and none
failed. The 454 are 339 scenarios that name a feature in `requires_features`
that roomkit-rs's runner does not provide ("missing scenario features: voice"
and so on): voice 175, realtime 111, conference 12, video 12, conference with
realtime 7, recording 6, call_recovery with realtime 3, source_provider 3,
message_session 2, protocol_trace 2, scoring 2, recording with voice 2,
executor_media 1 and realtime with voice 1; and the 115 other scenarios with
`setup.executors`, whose skip cites §10.6.7: the pass has no distributed turn
executor. The runner provides none of those features; for the media of §12
(voice, realtime voice, video, conference, recording), roomkit-rs has no
code, as the phase 6 plan decided. No scenario fails: the runner's
known-failure list is empty at this commit.

Both copies are corpus `33d218450de9cdb5655007b7ad846250c8d55fdb`, after the
media scenarios of phase 6 step 2b (voice, bridge, realtime, video,
recording and conference) were added and §12 was amended with them, and
after amendments of §10.6, §19.7.3, §23.3 and §23.4;
the RFC is `f14cac4ce3db5003d064637d794fd5bbb86db8f4`. The evidence's
`python_commit` moved to the Python commit first. No specialized test pinned
by a link changed since `1ee7ec379dee1e17c49a1949ad7ce8756c132606`, so none
was pinned again. These receipts give no credit to a store or a turn backend
other than the in-memory defaults, to specialized tests or to a scenario a
runner skips; the cases of another store the Python report also holds are
not recorded. The 223 earlier execution receipts are unchanged.

## Receipts after phase 6 step 2b (2026-11-26)

`python-rule-links-49f1236.xml` retains the cases of one run of clean,
published Python `49f123680f443c1d81841d7a194929d2f53fc03b`, on Linux with
Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0 (four
workers), in-process turns, by the command of "Receipts after the B series
(2026-11-21)", without its suite-lock and CPU-affinity wrappers. Its receipt,
`python-rule-links-49f1236-memory`, records the 3961 memory cases: all 3961
passed. The nine skipped in the previous receipts, those with `processes`
or an executor in a process of its own, needed a distributed turn backend;
they now run on nodes of one that share an in-memory broker and registry.
The 108 other scenarios with `setup.executors` run, as before, on the
in-memory turn backend.

`rust-c836db4-memory-current-thread.xml` and
`rust-c836db4-memory-multi-thread-4.xml` retain the memory passes of
roomkit-rs `c836db491c70386aab07ade0c83ddedf84da0e12`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)", by the memory command of
"Recording receipts". Each holds the 3961 scenarios of the copy: 3381
passed, 580 skipped and none failed. The 580 name a feature in
`requires_features` that roomkit-rs's runner does not provide ("missing
scenario features: voice" and so on): voice 184, conference 156, realtime
117, conference with realtime 43, video 30, recording 17, conference with
recording 6, video with voice 5, call_recovery with realtime 3,
source_provider 3, recording with voice 3, message_session 2,
protocol_trace 2, scoring 2, capture_source with realtime 2, executor_media
1, conference with realtime and recording 1, realtime with video 1,
realtime with recording 1 and realtime with voice 1. The runner provides
none of those features; for the media of §12 (voice, realtime voice, video,
conference, recording, capture), roomkit-rs has no code, as the phase 6
plan decided. The 115 scenarios with `setup.executors` and no such feature,
which the previous memory passes skipped (§10.6.7), now run and pass, on
nodes of a distributed turn backend that share a broker and a registry of
the process. No scenario fails: the runner's known-failure list is empty at
this commit.

Both copies are corpus `a3ad90b48e7bc6e0339c04a565bdbddbe33066d9`, after the
scenarios of the conference lots, of video, AV and recording, of the voice
leftovers, of capture sources and of the virtual clock were added, and
after amendments of §12.10.4 (RK-12.10.4-145), §12.8.9 (RK-12.8.9-005),
§10.6 (RK-10.6.7-031 and RK-10.6.9-011) and §6.4 (RK-6.4-544); the RFC is
`a3ad90b48e7bc6e0339c04a565bdbddbe33066d9`. The evidence's `python_commit`
moved to the Python commit first. No specialized test pinned by a link
changed since `452ae6397f70661e0ec0f2c8db3000398f904c41`, so none was pinned
again. These receipts give no credit to a store or a turn backend other
than the in-memory defaults, to specialized tests or to a scenario a runner
skips; the cases of another store the Python report also holds are not
recorded. The 226 earlier execution receipts are unchanged.

## Receipts closing the plan of the 841 gaps (2026-11-29)

`python-rule-links-abe0d8f.xml` retains the cases of one run of clean,
published Python `abe0d8f0d41e5b6d884273d8da9260d1a08795a0`, on Linux with
Python 3.14.9, pytest 9.1.1, pytest-asyncio 1.4.0 and pytest-xdist 3.8.0 (four
workers), in-process turns, by the command of "Receipts after the B series
(2026-11-21)", without its suite-lock and CPU-affinity wrappers. Its receipt,
`python-rule-links-abe0d8f-memory`, records the 4652 memory cases: all 4652
passed. The runner's known-failure list is empty at this commit.

`rust-3eec63f-memory-current-thread.xml` and
`rust-3eec63f-memory-multi-thread-4.xml` retain the memory passes of
roomkit-rs `3eec63f610106f13c7ad0be1de05996298e0a9fd`, a clean commit of its
main, run with Rust 1.99.1 through the local wrapper of "Core rule links:
Python and roomkit-rs passes (2026-11-18)", by the memory command of
"Recording receipts". Each holds the 4652 scenarios of the copy. Both skip
791, which name a feature in `requires_features` that roomkit-rs's runner
does not provide ("missing scenario features: voice" and so on): voice 230,
realtime 208, conference 166, conference with realtime 49, video 34,
websocket_channel 20, recording 18, capture_source with realtime 11,
conference with recording 7, source_provider 7, call_recovery with realtime
6, protocol_trace 6, video with voice 5, realtime with voice 3, recording
with voice 3, classifier_dispatch 2, message_session 2, protocol_trace with
voice 2, realtime with recording 2, realtime with video 2, scoring 2, and one
each of conference with realtime and recording, conference with realtime and
voice, conference with video and voice, executor_media, protocol_trace with
realtime, and serving_arguments. The 13 scenarios that require
`transport_provider` run: the three of the email channel pass, and the ten
of the other platform types are known failures.

The runner's known-failure list names 25 scenarios at this commit, each with
the rule it breaks, and each reported as failed ("known failure: " and the
rule). On four workers all 25 fail: 3836 scenarios passed, 791 were skipped
and 25 failed. On one thread 24 fail: 3837 passed, 791 were skipped and 24
failed. The 25th, `status/a-task-the-close-cuts-reaches-the-status-hooks-before-the-store-is-sealed`
(RK-19.8-018), is a timing exception: it is listed for a failure on
several workers, the runner lets it pass on any run, and it passed on one
thread. A known failure gives no credit: the report
shows it as failed.

Both copies are corpus `79a7b8a33c32d529fea476fa42ffa831f5ba502b`, after the
scenarios of the plan of the 841 gaps outside §12 (its waves 0 to 4 and lots
X1 to X6) were added, and after amendments of §6.4 to §6.7, §8.2, §10.1,
§10.5, §13.1, §13.5, §14.1, §17.2, §17.6, §19.7, §21.2, §23.1, §23.3, §24.7
and Appendix A (A.1 to A.10 and A.13); the RFC is
`24ca9e2d6ed4b474cd0b681fea2817603e416cc2`. The evidence's `python_commit`
moved to the Python commit first. Four specialized tests pinned by links
changed since `49f123680f443c1d81841d7a194929d2f53fc03b`; each was reread
against its link, still shows what the link says, and was pinned again: the
three tests of `phase4-mcp-discovery` and `phase4-mcp-host-access` now read
the MCP Python SDK 2's names and result shapes, and the tool-dictionary
test of `phase4-mcp-tool-dictionaries` now expects the discovery request
sent before `initialize`. A fifth,
`tests/test_store_sqlite.py::TestPersistence::test_duplicate_index_is_rejected_by_database`
of `core-event-index-allocation`, was deleted, as the test that covers it
now runs on every store; by the maintainer's decision, the link names that
test instead,
`tests/test_store_binding_contract.py::test_an_event_at_a_held_index_is_refused`.
These receipts give no credit to a store or a turn backend other than the
in-memory defaults, to specialized tests, to a scenario a runner skips or to
a known failure; the cases of another store the Python report also holds are
not recorded. The 229 earlier execution receipts are unchanged.

## Voice recognition modes, 2026-12-16

The three in-memory runs at RFC and corpus commit
`2668f67c46fe635cdd8d736c5847c427903326ef` include all six
`voice/stt-mode-*` scenarios. Each passes in Python at `7cfbb1b` and in
Rust at `076f2ed` on both the current-thread runtime and four workers.
The partial-transcription hook holds the two preview cases until the
recognizer has produced a provisional result. The room then sees either
one confirmed turn or none when the final is empty.

Python passed all 4,942 scenarios. Each Rust pass reports 4,938 passes,
three known failures and one skip. The same two MCP schema failures, one
regeneration event ordering failure and missing `serving_arguments` feature
appear in the preceding Rust reports at `3d98b4a`. The recorded runs use
scripted recognizers. They do not measure inference latency or audio playback.
