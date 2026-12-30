# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

This repo is the source of a single Claude Agent Skill called **`task-observer`** (marketed as "One Skill to Rule Them All"), created by Eoghan Henn / rebelytics.com and licensed CC BY 4.0. There is no application code, build step, or test suite — the repository *is* the skill's content plus its distribution/publishing automation. It's a meta-skill: it runs alongside other work, watches for corrections and recurring patterns, and logs suggestions for creating or improving *other* skills. It never modifies skills directly — it produces staged recommendations for the user to review.

## Layout

```
SKILL.md                                 # The skill itself — always-loaded core (frontmatter + body)
references/                              # Loaded on demand by SKILL.md, not up front
  skill-authoring.md                     #   taxonomy, licensing/attribution, confidentiality layers, editing rules
  weekly-review.md                       #   the comprehensive/scheduled review procedure
  environments.md                        #   activation setup, compaction behaviour, handoff-doc mode
README.md                                # Product-facing pitch, install instructions, compatibility matrix, credits
USER-GUIDE.md                            # Longer-form usage guide, Cowork-focused
.tessl-plugin/plugin.json                # Tessl plugin manifest (name, description, version) — mirrors SKILL.md frontmatter
.github/workflows/release-bundle.yml     # On GitHub release: zips SKILL.md + references/ into task-observer.skill, attaches to the release
.github/workflows/tessl-publish.yml      # On push to main: publishes the plugin via `tessl plugin publish`
one-skill-to-rule-them-all*.png          # Logo/hero images used in the README
```

**Everything a user or another agent needs is `SKILL.md` + `references/`.** README.md and USER-GUIDE.md are documentation for humans installing/using the skill; they are not loaded by the skill at runtime and never need to stay byte-identical to SKILL.md, but keep them factually consistent with it.

## The bundle contract

`SKILL.md`'s own "Bundle manifest" section states the shipped unit is `SKILL.md` plus the three files in `references/`. Whenever you edit `SKILL.md`:
- If you add/rename/remove a reference file, update the "Reference files — load on demand" section in `SKILL.md`, the "Bundle manifest" note, and `release-bundle.yml`'s `cp references/*.md` step still needs to catch it (glob is intentionally broad — new `.md` files under `references/` are picked up automatically, but renames/removals inside existing files' cross-references are not).
- Keep the YAML frontmatter (`name`, `description`) in sync with `.tessl-plugin/plugin.json`'s `name`/`description`/`version` — these are two independent files, nothing enforces sync automatically.
- Bump `.tessl-plugin/plugin.json`'s `version` when making a meaningfully new release; `tessl-publish.yml` republishes on every push to `main`, so version bumps are a manual editorial decision, not automatic.

## Release / publish automation

Two independent, unrelated pipelines fire on different triggers:

1. **`tessl-publish.yml`** — runs `tessl plugin publish` on every push to `main`. This publishes the Tessl plugin (`rebelytics/task-observer`) using `.tessl-plugin/plugin.json` metadata. Requires the `TESSL_TOKEN` secret.
2. **`release-bundle.yml`** — runs only when a GitHub Release is created. Zips `SKILL.md` + `references/*.md` into `task-observer.skill` (with the files nested under a `task-observer/` folder) and uploads it as a release asset via `gh release upload --clobber`.

There is no CI test/lint step in this repo — there's no code to test. The only thing worth verifying before pushing to `main` is that `SKILL.md` and `references/` are internally consistent (cross-references resolve, frontmatter matches `plugin.json`) since a push to `main` immediately triggers a Tessl publish.

## Editing conventions specific to this skill

- **SKILL.md is a "lean core, load-on-demand references" design.** Don't inline reference-file content back into `SKILL.md` — the whole point is keeping the always-loaded core small. If a change belongs conceptually with skill-authoring/weekly-review/environments content, put it in that reference file and only add a pointer (if needed) in `SKILL.md`.
- **Observation log format is a spec, not prose.** Large parts of `SKILL.md` (numbering discipline, log-write safety, archival rules) describe an exact procedure other agents must follow verbatim when *running* the skill (e.g. `### Observation NNN:` headers, mandatory `**Status:** OPEN` field, bounded/non-DOTALL mutations on the shared log). When editing these sections, preserve exact field names, header formats, and command examples — they're copy-pasted and executed by agents using this skill, not illustrative.
- **Attribution is load-bearing, not decorative.** `SKILL.md`'s header block and `README.md`'s License section carry the CC BY 4.0 attribution requirement (link + author name). Preserve this text if restructuring either file.
- **Don't add environment-specific instructions that assume filesystem access.** The skill explicitly supports storage-less environments (Claude.ai web/mobile chat) via "handoff doc mode" in `references/environments.md`; anything you add to core session-start behavior in `SKILL.md` needs to degrade gracefully when there's no `[workspace folder]`.
- This repo has no linter/formatter/test config — there is nothing to run before committing beyond reading the diff for consistency with the rules above.

## Known related resources

- Canonical upstream: `github.com/rebelytics/one-skill-to-rule-them-all` (this repo may be a fork/mirror — check `git remote -v` if attribution links need to point elsewhere).
- A community Codex port exists at `github.com/AllstarGER/one-skill-to-rule-them-all` — unrelated codebase, referenced only in README.md credits.
