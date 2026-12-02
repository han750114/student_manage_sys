# TDD work sheet 3: feasible search and activity constraints

Status: unassigned; personal execution not recorded.
Member: __________  Actual date: __________  Reviewer: __________

## Scope and understanding

Own candidate filtering, take/skip backtracking, no-solution explanations, limits
and independent feasible-set verification. Include dated activities via shared
project_activities. Explain the cached remaining-credit upper bound and why its
pruning cannot remove a feasible solution. Do not claim F8 algorithm comparison.

Primary cases: F7SearchTests excluding the enrollment-specific cases assigned
to sheet 2; especially matches_independent_exhaustive_oracle,
required_full_or_conflicting_courses_are_infeasible,
no_solution_explains_unattainable_minimum and limit_does_not_change_feasible_count.
Also own F7ActivityTests: partial overlap, applicable week, touching endpoint,
cancelled/unrelated activity, invalid clocks/date and fixed-course conflict.

Derive one small complete solution set by hand or independent combinations,
then compare unordered course-ID sets. For activity boundaries, use explicit
synthetic clocks and distinguish them from actual school period times.

## Shared reference evidence

[Search Red](../iteration4-evidence/red-search.txt),
[Search Green](../iteration4-evidence/green-search.txt) and
[Integrated Green](../iteration4-evidence/green-integration.txt) are shared
AI-assisted evidence. The six activity tests were added as regression coverage;
no separate activity Red stage is claimed in those logs.

## Personal Requirement -> Test -> Red -> Green -> Refactor -> Regression

- Requirement: real unmet search/activity behavior and expected feasible set.
- Test: name, normal/boundary/conflict inputs, explicit dates/clocks, hand oracle.
- Red: exact command, date, version/hash, actual failure and saved output.
- Green: minimum implementation, pruning/conflict explanation and passing output.
- Refactor: actual improvement and proof/check that feasible sets remain unchanged.
- Regression: commands below, actual counts and output paths.

```powershell
python -B -X utf8 -m unittest tests.test_f7.F7SearchTests tests.test_f7.F7ActivityTests -v
python -B -X utf8 -m unittest discover -s tests -v
```

## Personal explanation and review

- Input / Process / Output / Boundary or Error Case:
- Actual contribution versus AI/shared work:
- AI prompt, accepted/rejected advice, reason and independent verification:
- Non-author review findings, corrections and retest:
- Personal reflection and remaining issues:

Existing tests pass. Choose a real new requirement or remaining defect for a
personal failure-first cycle; rerunning or historical replay must be labeled so.
