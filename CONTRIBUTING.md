# Contributing

Contributions should make the skill more reliable on real marketing work. A new rule is most useful when it comes with a prompt, an expected behavior, and a failure that can be reproduced.

## Before opening a pull request

1. Keep `SKILL.md` under 500 lines and move format-specific detail into `references/`.
2. Do not add private voice profiles, client names, credentials, or confidential performance data.
3. Add or update an eval case for behavioral changes.
4. Add a unit test for deterministic scripts.
5. Run the full local test suite.

```bash
cd skills/write-high-retention-social-content
python3 -m unittest discover -s tests -v
python3 scripts/validate_package.py .
```

Use a concise pull request description that explains the problem, the behavior change, and the evidence used to validate it.
