# Repository guide

Hook Writer is a cross-agent marketing skill. Keep agent-specific syntax out of `SKILL.md` unless it is placed in a clearly isolated integration file.

## Structure

- `skills/write-better-hooks/SKILL.md`: core workflow and routing
- `references/`: format and method guidance loaded on demand
- `references/field-guide/`: third-party MIT playbooks; keep the license, attribution, and trust notes
- `scripts/`: deterministic Python tools with standard-library dependencies only
- `assets/`: reusable briefs and schemas
- `evals/`: behavioral cases and scoring rubric
- `tests/`: unit and structural tests

## Rules

- Keep the frontmatter name identical to the skill directory name.
- Keep `SKILL.md` under 500 lines.
- Preserve the evidence ceiling and qualified-action objective.
- Do not add personal, client, or confidential details.
- Update tests and evals when behavior changes.

## Checks

```bash
cd skills/write-better-hooks
python3 -m unittest discover -s tests -v
python3 scripts/validate_package.py .
```
