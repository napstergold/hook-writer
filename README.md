<div align="center">
  <img src=".github/assets/hookproof.svg" alt="HookProof: attention that repays the click" width="100%" />

  <p><strong>Evidence-led hooks for Claude Code, Codex, and any agent that supports the Agent Skills format.</strong></p>

  <p>
    <a href="https://github.com/napstergold/hookproof/actions/workflows/test.yml"><img src="https://github.com/napstergold/hookproof/actions/workflows/test.yml/badge.svg" alt="Tests" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0B5E3B.svg" alt="MIT License" /></a>
    <a href="https://agentskills.io"><img src="https://img.shields.io/badge/Agent%20Skills-compatible-85C093.svg" alt="Agent Skills compatible" /></a>
  </p>

  <p><a href="https://crescade.com/hooks">Website</a> · <a href="#install">Install</a> · <a href="#what-it-does">How it works</a> · <a href="CONTRIBUTING.md">Contribute</a></p>
</div>

## Attention is only useful when the right person keeps going

HookProof treats a hook as the first link in a promise chain:

```text
packaging -> opening -> first proof -> body -> payoff -> action
```

The skill mines angles before wording, separates observed facts from inference, creates structurally different candidates, and checks whether the body and offer repay the opening. It optimizes for qualified action, not retention or click-through rate in isolation.

## What it does

| Layer | What HookProof checks |
| --- | --- |
| Angle | Is the underlying idea worth attention? |
| Hook Genome | Do candidates differ by driver, disclosure, proof, and modality? |
| SCOPE+ | Is the hook specific, consequential, easy to process, and supported? |
| Promise chain | Do packaging, opening, proof, payoff, and action agree? |
| Format | Does the asset work natively as video, text, carousel, visual, or ad? |
| Learning | Did the test improve qualified action or only a vanity metric? |

It supports short-form and long-form video, LinkedIn and X posts, threads, carousels, thumbnails, first frames, static visuals, UGC, founder content, and paid social.

## Install

### Agent Skills CLI

```bash
npx skills add napstergold/hookproof
```

The CLI detects compatible agents and installs the skill in the right location.

### Claude Code plugin

```text
/plugin marketplace add napstergold/hookproof
/plugin install hookproof
```

### Clone and copy

```bash
git clone https://github.com/napstergold/hookproof.git
cp -R hookproof/skills/write-high-retention-social-content .agents/skills/
```

## Use it

Invoke the skill directly or ask for the outcome in plain language:

```text
Use $write-high-retention-social-content to turn this interview into a LinkedIn post.

Create three Reel openings that use different proof and disclosure structures.

Audit this title, thumbnail, and cold open for promise drift.

Diagnose why the highest-retention video produced the fewest qualified trials.
```

The skill chooses the lightest useful operating mode: Rapid, Studio, Packaging, Diagnosis, Repurpose, or Experiment.

## Deterministic tools

HookProof includes small Python tools with no third-party dependencies:

```bash
python scripts/score_hook.py --help
python scripts/validate_copy.py draft.txt
python scripts/audit_hook_slate.py slate.json
python scripts/calculate_ab_sample_size.py --help
python scripts/analyze_performance.py performance.csv
python scripts/validate_package.py .
```

Run them from `skills/write-high-retention-social-content/`.

## Included files

- a 312-line core skill with progressive references for each format;
- Hook Genome and SCOPE+ scoring guidance;
- hook, visual, voice, and experiment brief templates;
- a performance-memory CSV schema;
- 12 behavioral eval cases and a hard-failure rubric;
- 44 unit and structural tests.

## Test

```bash
cd skills/write-high-retention-social-content
python3 -m unittest discover -s tests -v
python3 scripts/validate_package.py .
```

HookProof does not send telemetry, require API keys, or make network requests. The bundled tools use the Python standard library.

## License

MIT. See [LICENSE](LICENSE).
