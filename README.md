<div align="center">
  <img src=".github/assets/hook-writer.svg" alt="Hook Writer: hooks, scripts, and captions that deliver what they promise" width="100%" />

  <p><strong>Write better hooks, scripts, and captions with Claude Code, Codex, and any agent that supports Agent Skills.</strong></p>

  <p>
    <a href="https://github.com/napstergold/hook-writer/actions/workflows/test.yml"><img src="https://github.com/napstergold/hook-writer/actions/workflows/test.yml/badge.svg" alt="Tests" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0B5E3B.svg" alt="MIT License" /></a>
    <a href="https://agentskills.io"><img src="https://img.shields.io/badge/Agent%20Skills-compatible-85C093.svg" alt="Agent Skills compatible" /></a>
  </p>

  <p><a href="https://crescade.com/hooks">See examples</a> · <a href="#install">Install</a> · <a href="#use-it">Use it</a> · <a href="#whats-inside">What's inside</a> · <a href="CONTRIBUTING.md">Contribute</a></p>
</div>

## Turn a rough idea into a hook worth reading

Give Hook Writer an interview, transcript, draft, campaign, or half-formed idea. It finds the strongest angle, writes hooks that fit the platform, and makes sure the rest of the content delivers what the opening promised.

Use it for social posts, short videos, YouTube, carousels, ads, thumbnails, landing pages, and founder content.

## New in 1.2

- **Seven platform and craft playbooks:** Reels, TikTok, YouTube Shorts, hooks, ideas, captions and CTAs, and short-form scripts, with templates and checklists.
- **A line-by-line script pass:** find the first line that gives viewers no reason to hear the next one.
- **Clear trust rules:** platform benchmarks are treated as things to verify, never as facts to quote.

## Before → after

**Before**

> Something big is happening in AI, and almost nobody has noticed.

**After**

> We replaced three manual research steps with one agent workflow. The surprising part was which step still needed a human.

The rewrite names the subject, shows the value, and creates a real reason to continue—without fake suspense.

## Install

### Agent Skills CLI

```bash
npx skills add napstergold/hook-writer
```

### Claude Code plugin

```text
/plugin marketplace add napstergold/hook-writer
/plugin install hook-writer
```

### Clone and copy

```bash
git clone https://github.com/napstergold/hook-writer.git
cp -R hook-writer/skills/write-better-hooks .agents/skills/
```

## Use it

```text
Use $write-better-hooks to turn this interview into a LinkedIn post.

Write five Reel openings from this transcript and recommend the strongest one.

Improve this headline without using clickbait.

Audit this title, thumbnail, and opening. Tell me where the promise breaks.

Go through this Reel script line by line and find where viewers will leave.

Build three content pillars for my niche and ten ideas I can film this week.

This Short got views but no subscribers. What should I test first?
```

## What you get

- the strongest publishable hook first;
- genuinely different alternatives—not synonym swaps;
- hooks rebuilt for each platform;
- a check that the body and CTA deliver on the opening;
- warnings for claims that need proof;
- optional testing and performance-analysis tools.

## What's inside

| Part | Use it for |
|---|---|
| [Core skill](skills/write-better-hooks/SKILL.md) | Angle, hook, proof, payoff, scoring, and diagnosis |
| [Attention principles](skills/write-better-hooks/references/attention-principles.md) | Line-by-line scripts, open questions, viewer doubts |
| [Format guides](skills/write-better-hooks/references) | Short and long video, posts, carousels, thumbnails, testing |
| [Field guide](skills/write-better-hooks/references/field-guide/index.md) | Playbooks for Reels, TikTok, Shorts, ideas, captions, and CTAs |
| [Tools](skills/write-better-hooks/scripts) | Hook scoring, copy checks, sample size, performance analysis |

The agent opens only the parts a task needs.

## Built for real marketing work

Hook Writer includes 15 behavioral evals, 48 tests, reusable briefs, and small Python tools for scoring hooks and analyzing experiments. It sends no telemetry, needs no API keys, and uses only the Python standard library.

```bash
cd skills/write-better-hooks
python3 -m unittest discover -s tests -v
python3 scripts/validate_package.py .
```

## License

MIT. See [LICENSE](LICENSE).

The field guide is adapted from [vyralcontent/content-skills](https://github.com/vyralcontent/content-skills) under its own [MIT license](skills/write-better-hooks/references/field-guide/LICENSE.txt), with its promotional sections removed. The attention principles were informed by [content-principles](https://github.com/aiwithremy/content-principles) by Remy Gaskell and are written from scratch. Neither author endorses this project.
