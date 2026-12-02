# TDD work sheet 5: CLI and system integration

Status: unassigned; personal execution not recorded.
Member: __________  Actual date: __________  Reviewer: __________

## Scope and understanding

Own main.py's F7 prompts, complete result display, shared grid printer, opt-in
zero-minimum input, read-only demo and compatibility entry point. Explain why
the core never calls input(), why paths are relative to the program and why a
recommendation must pass F2 checks again before enrollment.

Cases: F7CliTests (9 methods). Use temporary stores, compare file bytes before
and after searching/restarting, verify error recovery and test the demo from a
different working directory. Include applicable activity clocks and an unrelated
activity that should not prompt for clocks. Never replace production JSON.

## Shared reference evidence

[CLI Red](../iteration4-evidence/red-cli.txt): 9 methods, 8 failures.
[Initial integration attempt](../iteration4-evidence/cli-integration-attempt.txt):
1 remaining failure because F5's parser rejected F7's explicit minimum zero.
[Integrated Green](../iteration4-evidence/green-integration.txt): 44 passed across
core and CLI. These are this session's shared AI-assisted outputs, not evidence
that this member personally performed the work.

## Personal Requirement -> Test -> Red -> Green -> Refactor -> Regression

- Requirement: real unmet interaction/integration behavior and expected user output.
- Test: temporary data, named test, exact input sequence and expected output/files.
- Red: exact command, date, version/hash, actual failure and saved output path.
- Green: smallest integration change and passing output/file comparison.
- Refactor: actual shared-presentation/input improvement; verify existing F3/F5 callers.
- Regression: commands below, actual counts, output paths and data-integrity check.

```powershell
python -B -X utf8 -m unittest tests.test_f7_cli -v
python -B -X utf8 -m unittest discover -s tests -v
python -B -X utf8 -m modules.F7
```

## Personal explanation and review

- Input / Process / Output / Boundary or Error Case:
- Actual contribution versus AI/shared work:
- AI prompt, accepted/rejected advice, reason and verification:
- Non-author review findings, corrections and retest:
- Personal reflection and remaining issues:

Existing integration tests pass. A new personal TDD cycle must begin with a real
unmet behavior; a demonstration or rerun alone is not Red/Green development.
