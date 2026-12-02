# Iteration 4 teammate review handoff

Prepared: 2026-12-02. Status: awaiting an actual non-author teammate review.
This is a review package/checklist, not evidence that a review occurred.

## Review target

- Base: `44976a4`; review the current working-tree changes, including untracked
  F7 source/tests/docs. No new commit was requested or created.
- Core: `modules/schedule_search.py`; compatibility: `modules/F7.py`.
- Integration: F7 menu/demo and shared grid/credit input helpers in `main.py`.
- Requirements: [F7 requirements](../f7_requirements.md) and [interfaces](../f7_interfaces.md).
- Tests and actual evidence: [shared record](2026-12-02-iteration4-tdd-and-integration.md).
- Five member work sheets: [allocation](iteration4-tdd/README.md).

## Reviewer checks

- [ ] Reviewer is not the primary author of the portion being reviewed.
- [ ] Confirm fixed enrollments, required-course deduplication and effective credit ceilings.
- [ ] Verify an enrolled final seat is retained; a new full course is rejected.
- [ ] Check malformed records/options return errors and preserve original data.
- [ ] Explain backtracking take/skip branches and compare with the independent oracle.
- [ ] Reproduce dated activity, half-open boundary and missing-clock cases.
- [ ] Calculate one default score manually and reverse a ranking using weights.
- [ ] Run menu 7, inspect full course grids, retry an error and verify no files changed.
- [ ] Run F7 tests and full regression using the commands in tests/README.md.
- [ ] Review each member's real TDD evidence; do not treat shared AI logs as five personal cycles.
- [ ] Record actual findings, fixes, retest output and acceptance decision below.

## Actual review record to complete

- Reviewer name / reviewed scope / primary author:
- Review date and exact commit or working-file hashes:
- Commands executed and actual output locations:
- Findings with file/function pointers:
- Corrections and verification:
- Decision and remaining issues:

No name, date of a completed review, feedback or acceptance is prefilled.
