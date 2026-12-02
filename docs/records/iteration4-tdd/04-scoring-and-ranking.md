# TDD work sheet 4: scoring, weights and course grids

Status: unassigned; personal execution not recorded.
Member: __________  Actual date: __________  Reviewer: __________

## Scope and understanding

Own score_schedule, the sorting rule and render_weekly_grid. Read the formulas
in [F7 requirements](../../f7_requirements.md). The user approved retaining the
five existing metrics and default weights. Explain early-period counting,
preferred-course denominator, rounding, stable ties and all-zero weights.

Cases: all five F7ScoringTests. Hand-calculate the metric example yielding 65.42;
show why early-course A loses to B when only avoiding early periods matters,
then wins when only preferred courses matter. Include finite extreme weights,
Sunday period c and rejection of overlapping grid cells.

## Shared reference evidence

[Search/scoring Red](../iteration4-evidence/red-search.txt) includes nonfinite
results from very large finite weights and overwritten conflicting grid cells.
[Green](../iteration4-evidence/green-search.txt) verifies those corrections and
existing score/ranking coverage. These shared outputs are not a personal cycle.

## Personal Requirement -> Test -> Red -> Green -> Refactor -> Regression

- Requirement: real unmet scoring/rendering behavior; obtain confirmation before changing formulas.
- Test: name, numeric example, manually derived metrics/score/rank or grid cell.
- Red: exact command, date, version/hash, expected versus actual and output path.
- Green: minimal change and passing output; explain any numerical handling.
- Refactor: actual readability/numeric improvement with unchanged approved formulas.
- Regression: affected and full commands below, actual results and output locations.

```powershell
python -B -X utf8 -m unittest tests.test_f7.F7ScoringTests -v
python -B -X utf8 -m unittest discover -s tests -v
```

## Personal explanation and review

- Input / Process / Output / Boundary or Error Case:
- Actual contribution versus AI/shared work:
- AI prompt, accepted/rejected advice, reason and hand-calculation check:
- Non-author review findings, corrections and retest:
- Personal reflection and remaining issues:

Current tests pass. Preserve their historical attribution; write a personal Red
only for a genuine unmet behavior, rather than changing correct code to fail.
