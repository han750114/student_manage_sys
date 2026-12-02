# Iteration 4 integration and shared TDD evidence

Date: 2026-12-02. Starting commit: `44976a4`.
This is a shared execution record of this AI-assisted session, not a completed
personal TDD report for any teammate. No commits, pushes, team meeting, human
review feedback or original F7 TDD history are claimed.

## Request and confirmed decisions

The user requested all corrections from the Iteration 4 review, tests, CLI,
requirements, TDD evidence and progress documentation. They then confirmed:

1. Retain enrolled courses and recommend complete schedules. Existing required
   courses count once; total credits and scoring include the retained courses.
   Searching does not add/drop courses or save data.
2. Retain the existing scoring formulas/default weights and allow overrides.
3. Split the TDD work into five documents for different teammates to write.

These are session decisions, not evidence of a team meeting or formal approval.

## Five personal work sheets

See the [allocation index](iteration4-tdd/README.md). Each sheet has a distinct
scope, source/test pointers, shared evidence references and blank fields for the
assigned member's actual Requirement/Test/Red/Green/Refactor/Regression work.
Member names, personal participation, command output and reviewer feedback must
be supplied by the people who actually perform that work.

| Sheet | Scope |
|---|---|
| [01](iteration4-tdd/01-input-validation.md) | Input and record validation |
| [02](iteration4-tdd/02-enrolled-schedules.md) | Retained enrollments and complete-schedule credits |
| [03](iteration4-tdd/03-search-constraints.md) | Feasible combinations, no solutions and dated activity constraints |
| [04](iteration4-tdd/04-scoring-and-ranking.md) | Scoring, adjustable weights and safe course grids |
| [05](iteration4-tdd/05-cli-integration.md) | Menu, read-only behavior, error recovery and demonstration |

## Architecture review and corrections

The existing F1-F6 architecture was retained. The prior F7 mixed pure search with
file loading/display and was inaccessible from main.py. The implementation now
lives in `modules/schedule_search.py`, with `modules/F7.py` preserving public
imports. The distinct filename also avoids Windows case-only naming conflicts.
main.py owns all interaction and demo loading. Shared course validation, activity
projection and F3 indices/grid presentation are reused.

Corrections cover malformed inputs, finite weights, retained-course credit
limits, existing required/full courses, contradictory fixed selections, no-solution
reasons, deterministic sorting, safe grid construction and cwd-independent demo
loading. JSON schema and production data remain unchanged.

## Actual failure-first sequence

Logs are retained under [iteration4-evidence](iteration4-evidence/README.md).
Counts below are unittest methods; subtest failures are reported separately.
Tests for existing functionality are regression coverage, not retroactive proof
of TDD for the original F7 developer. The failure-first sequence here concerns
new corrections/integration performed in this session.

| Stage | Command/test selection | Actual result | Evidence |
|---|---|---|---|
| Baseline | `python -B -X utf8 -m unittest discover -s tests -v` | 236 passed | [baseline](iteration4-evidence/baseline.txt), [initial hashes](iteration4-evidence/baseline.json) |
| Validation Red | `python -B -X utf8 -m unittest tests.test_f7.F7ValidationTests -v` | 9 methods; 25 subtest failures, 5 errors | [Red](iteration4-evidence/red-validation.txt) |
| Validation Green | `python -B -X utf8 -m unittest tests.test_f7.F7ValidationTests tests.test_f7_enrolled -v` | 10 passed | [Green](iteration4-evidence/green-validation.txt) |
| Search/score Red | `python -B -X utf8 -m unittest tests.test_f7.F7SearchTests tests.test_f7.F7ScoringTests -v` | 19 methods; 9 failures | [Red](iteration4-evidence/red-search.txt) |
| Search/score Green | `python -B -X utf8 -m unittest tests.test_f7 tests.test_f7_enrolled -v` | 29 passed, before six activity cases were added | [Green](iteration4-evidence/green-search.txt) |
| CLI Red | `python -B -X utf8 -m unittest tests.test_f7_cli -v` | 9 methods; 8 failures | [Red](iteration4-evidence/red-cli.txt) |
| CLI integration attempt | Same CLI command after initial implementation | 8 passed, 1 failed: explicit zero minimum rejected by existing F5 parser | [Attempt](iteration4-evidence/cli-integration-attempt.txt) |
| Integrated Green | `python -B -X utf8 -m unittest tests.test_f7 tests.test_f7_enrolled tests.test_f7_cli -v` | 44 passed, including six activity cases | [Green](iteration4-evidence/green-integration.txt), [stage hashes](iteration4-evidence/green-integration.json) |
| Refactor | Same F7 selection after cached suffix bounds/shared grid display | 44 passed | [Refactor](iteration4-evidence/refactor.txt) |
| Regression | `python -B -X utf8 -m unittest discover -s tests -v` | 279 passed | [Standard](iteration4-evidence/regression.txt) |
| Extended regression | `python -B -X utf8 -m unittest discover -s tests -p '*test*.py' -q` | 329 passed | [Expanded](iteration4-evidence/regression-expanded.txt) |
| Demo | `python -B -X utf8 -m modules.F7` | Exit 0; ranked complete grids displayed | [Demo](iteration4-evidence/demo.txt) |

Green added explicit record/request validation, a fixed enrollment/required union,
complete credit/scoring calculations, seat retention, failure explanations and
the menu/demo. F7 permits minimum zero without changing F5's existing default.
Refactor cached suffix-credit sums and reused the same grid printer for F3/F7.
No historical Red/Green source snapshots were invented; recorded console output
and the initial commit identify the real session checkpoints. The captured hashes
identify the initial and integrated working files, not additional Git commits.

## AI collaboration and review findings

The initial review identified missing menu integration, incomplete validation,
uncounted enrolled credits, self-conflicting required courses, limited tests and
missing TDD/specification evidence. The user accepted completing those items.
The implementation follows their two explicit rule selections above.

Independent checks include a five-solution exhaustive oracle and a weight change
that reverses the top recommendation. Tests compare temporary-store bytes before
and after search and after restart. The demo also runs from another directory.
An initial CLI attempt exposed F5's positive-minimum parser mismatch; an opt-in
F7 zero-minimum path corrected it while the full suite guards existing callers.
During implementation, a case-only module naming attempt conflicted on Windows;
the distinct `schedule_search.py` name and compatibility wrapper resolved it.

## Completion boundary and next iteration

The tested working version implements F7 requirements and CLI. Formal teammate
review, team meeting evidence, each member's own TDD work and final team acceptance
remain pending. Use the [review handoff](2026-12-02-iteration4-review-handoff.md).
F4/F5 known limitations in their existing interface document remain separate.
F8 two-algorithm comparison and 8/12/16-course experiments are next-iteration work;
this iteration's demo and completed-leaf count do not establish F8 acceptance.

Documentation QA read back 15 changed/new Markdown files as UTF-8, rendered them
to HTML and inspected heading/table/code-block structure and local link targets.
No missing targets, unclosed fences or replacement characters were found.
All five production JSON SHA-256 values match the baseline. See
[document/data checks](iteration4-evidence/document-checks.json).
