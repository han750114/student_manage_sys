# TDD work sheet 2: enrollments and complete schedules

Status: unassigned; personal execution not recorded.
Member: __________  Actual date: __________  Reviewer: __________

## Scope and understanding

Own the user's confirmed rule: retain enrolled courses, union them with required
courses and count complete-schedule credits/scoring exactly once. Read the fixed
selection and seat handling in search_best_schedules. Explain why an existing
student retains a full course's seat and why an explicit high maximum cannot
override the student's limit.

Primary F7SearchTests cases: enrolled_courses_are_included_in_complete_results,
existing_credits_prevent_exceeding_student_limit,
explicit_credit_limit_cannot_override_student_limit,
enrolled_required_course_counts_once_even_when_full,
fixed_course_conflicts_produce_no_solution_and_reasons.
Also retain TestF7EnrolledCourses as regression. The other search cases belong
primarily to sheet 3; running the shared class does not duplicate ownership.

Hand example: enrolled A=3 credits, candidate B=3, ceiling=5 must retain only A;
ceiling=6 permits A+B. Required A already enrolled must count only 3 credits.

## Shared reference evidence

[Search Red](../iteration4-evidence/red-search.txt) and
[Search Green](../iteration4-evidence/green-search.txt) record this session's
failure-first corrections. They do not establish this member's participation.

## Personal Requirement -> Test -> Red -> Green -> Refactor -> Regression

- Requirement: actual unmet enrollment/credit behavior, confirmed rule and impact.
- Test: named test, initial enrollments, expected complete IDs/credits and edge cases.
- Red: command, date, version/hash, expected versus actual result and saved output.
- Green: minimal change, affected function and passing command/output.
- Refactor: actual deduplication/credit/selection improvement without changed behavior.
- Regression: affected and full commands below, actual counts and output locations.

```powershell
python -B -X utf8 -m unittest tests.test_f7.F7SearchTests tests.test_f7_enrolled -v
python -B -X utf8 -m unittest discover -s tests -v
```

## Personal explanation and review

- Input / Process / Output / Boundary or Error Case:
- Actual contribution versus AI/shared work:
- AI prompt, accepted/rejected advice, reason and verification:
- Non-author review findings, corrections and retest:
- Personal reflection and remaining issues:

Current behavior is already implemented. Reading/rerunning it is understanding
or regression work; do not claim a personal Red without a genuine unmet behavior.
