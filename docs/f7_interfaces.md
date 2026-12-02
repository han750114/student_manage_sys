# F7 interfaces and architecture

Date: 2026-12-02. Scope: Iteration 4, v1.1 working version.
The user confirmed complete schedules retaining enrollments and the existing
scoring formulas/weights. See [requirements](f7_requirements.md).
Formal teammate review and team acceptance remain pending.

## Module boundaries

- `modules/schedule_search.py`: validation, scoring, backtracking and course grids.
- `modules/F7.py`: compatibility exports for existing callers and the module demo.
  A distinct snake_case name avoids case-only filename conflicts on Windows.
- `main.py`: all prompts, display, search menu and demo loading/presentation.
- Shared `validation.validate_course`, `scheduling.project_activities` and F3
  period/day indexing remain the source of field and clock rules.

The original architecture is retained: pure core functions receive snapshots;
only existing F1/F2/F4 write paths save data. F7 does not persist recommendations
or implement enrollment transactions. No new JSON fields or dependencies exist.

## Public functions

```python
validate_search_request(
    data, required_course_ids=None, candidate_course_ids=None,
    min_credits=0, max_credits=None, forbidden_slots=None,
    preferences=None, weights=None, student_id=None, limit=None,
) -> list[str]

search_best_schedules(
    data, required_course_ids=None, candidate_course_ids=None,
    min_credits=0, max_credits=None, forbidden_slots=None,
    preferences=None, weights=None, student_id=None,
    period_times=None, week_start=None, limit=None,
) -> dict

score_schedule(selected_courses, preferences=None, weights=None) -> dict
render_weekly_grid(selected_courses) -> list[list[dict | None]]
```

`data` requires `courses` and `enrollments`. `students` is required when selecting
a student. `activities` defaults to an empty list. Production CLI data always
passes through the shared five-store loader and full F1 schema validation.

For independent core tests, courses may omit F1 presentation fields
`teacher`, `course_type` and `classroom`; shared validation supplies temporary
defaults for those fields only. Identity, name, positive credits/capacity and
nonempty valid time_slots remain required. Students require an ID and positive
max_credits. Optional students, when present, constrain enrollment references.
These conveniences never change or write the supplied records.

Required/candidate IDs accept lists or tuples; forbidden slots also accept sets.
Repeated requested IDs are deduplicated. Repeated enrollment records are errors.
Preferences accept only `preferred_course_ids` and `early_periods`; weights accept
the five keys in `DEFAULT_WEIGHTS`. Partial weight overrides retain other defaults.
`limit=None` returns every result; nonnegative integer limits truncate display
only. `limit=0` returns an empty displayed list while preserving total_feasible.

## Results and errors

Search returns `{ok, data, errors}` without changing the snapshot.
Invalid request/record/clock input returns `ok=False, data=None` with messages.
A valid but infeasible request returns `ok=False` and an empty result payload
with reasons; a zero-length displayed list caused by `limit=0` is still success.

The payload contains:

| Field | Meaning |
|---|---|
| schedules | Ranked displayed results |
| total_feasible | All feasible schedules before limit |
| evaluated_combinations | Completed backtracking leaves, not F8 search-node metrics |
| applied_credit_bounds | Minimum and effective maximum including the student's ceiling |
| excluded_courses | Pre-filtered candidate IDs and all applicable local reasons |

Each schedule contains `course_ids` (sorted), independent `courses` copies,
`total_credits`, `score`, `metrics` and `stats`. Enrollment IDs and required IDs
form a fixed union, so credits and scoring cover the complete schedule.
No solution is silently accepted when fixed courses violate constraints.

Direct scoring/rendering raise `ValueError` for malformed records or options;
rendering also rejects overlapping courses rather than overwriting cells.
Scoring returns `{score, metrics, stats}`. Empty schedules score according to the
documented empty-metric rules and remain feasible when minimum credits is zero.

## Search and integration

Available candidates are filtered for capacity, blocked time, fixed-course
conflicts and the effective credit ceiling. Backtracking branches on take/skip,
prunes conflicts and uses cached suffix-credit bounds for minimum feasibility.
Each feasible complete selection is scored, copied and deterministically sorted.
All solutions are collected before limit, so large candidate sets can consume
exponential time/memory. F8 algorithm comparison is not claimed here.

Activities use shared half-open clock projection. Supplying a Monday restricts
activity constraints to that week; omitting it checks all dated participation
against recurring course slots, as in F2. Cancelled/unrelated activities do not
require clocks. F7 does not assume semester dates, school clocks or travel times.
Course-room assignment validity still belongs to the shared data/F2 checks;
F7 does not reschedule rooms or replace F2 acceptance before enrollment.

CLI entry: main menu `7`, then `1`. Results use the shared grid printer with F3.
The read-only demo `python -B -X utf8 -m modules.F7` loads data relative to main.py,
uses the first eight catalogue courses and first student, and displays five rows.
Participating activities requiring explicit clocks redirect the user to menu 7.
The demo is not an F8 benchmark or proof of formal acceptance.

## Verification and review

See [test plan](../tests/README.md), [TDD record](records/2026-12-02-iteration4-tdd-and-integration.md)
and [review handoff](records/2026-12-02-iteration4-review-handoff.md).
F7 has 44 passing tests; standard discovery passes 279 and expanded discovery 329.
No claim is made that the original F7 implementation used TDD; this session's
failure-first evidence covers the corrections and CLI integration.
