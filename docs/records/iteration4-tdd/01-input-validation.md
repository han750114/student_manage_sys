# TDD work sheet 1: input and record validation

Status: unassigned; personal execution not recorded.
Member: __________  Actual date: __________  Reviewer: __________

## Scope and understanding

Own validation of identifier containers, course fields/slots, student limits,
enrollment references/duplicates, preference keys, finite weights and limits.
Read `_validate_courses`, `_validate_preferences`, `_validate_weights` and
`validate_search_request` in modules/schedule_search.py. Explain why validation
must finish before indexing, set construction or arithmetic.

Cases: F7ValidationTests (9 methods). Prioritize wrong identifier containers,
`[8, 'z']` slots, malformed enrollments, NaN/infinite weights and boolean limits.
Use a normal valid request, boundary weekday 7/period c and invalid input that
returns `ok=False` rather than raising an unexpected exception.

## Shared reference evidence

[Validation Red](../iteration4-evidence/red-validation.txt): 9 methods, 25 subtest
failures and 5 errors. [Validation Green](../iteration4-evidence/green-validation.txt):
10 methods passed, including the pre-existing enrollment regression.
These are this session's AI-assisted outputs, not this member's personal work.

## Personal Requirement -> Test -> Red -> Green -> Refactor -> Regression

- Requirement: describe the actual new requirement/remaining defect and expected error behavior.
- Test: test path/name, normal/boundary/error inputs and manually derived expected results.
- Red: exact command, date, version/hash, failing assertion and actual saved output path.
- Green: smallest actual change, function/lines, why it resolves that failure, command/output.
- Refactor: actual structural improvement and why behavior is preserved.
- Regression: affected command below, full-suite command and real output/counts.

```powershell
python -B -X utf8 -m unittest tests.test_f7.F7ValidationTests -v
python -B -X utf8 -m unittest discover -s tests -v
```

## Personal explanation and review

- Input / Process / Output / Boundary or Error Case:
- Actual contribution versus AI/shared work:
- AI prompt, advice accepted/rejected, reason and verification:
- Reviewer findings, changes and retest:
- Personal reflection and unresolved issues:

Current existing tests already pass. A rerun is regression evidence; a new
personal TDD cycle requires a real unmet behavior, not deliberately broken code.
