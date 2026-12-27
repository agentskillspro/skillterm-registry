# Contributing to skillterm-registry

Thanks for helping. A skill here is one Markdown file (plus optional reference pages) that teaches coding agents to use a CLI correctly. You don't need to know Rust to contribute, but you do need to know the CLI: the most valuable thing you bring is checking that every command in the skill actually works.

Looking for something to write? See the issues labelled [`skill-request`](https://github.com/agentskillspro/skillterm-registry/issues?q=is%3Aissue+is%3Aopen+label%3Askill-request) or [`good first issue`](https://github.com/agentskillspro/skillterm-registry/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). Comment on one to claim it.

## Add a skill

### 1. Folder layout

```
skills/
  <name>/
    SKILL.md                 # required, ideally under 500 lines
    references/
      <topic>.md             # optional, e.g. options.md, troubleshooting.md
```

- `<name>` is the command's name, in lowercase letters, digits, `-`, `_` or `.` (for example `duckdb`, `helm`). It must equal the frontmatter `name`.
- Only `SKILL.md` and `references/<topic>.md` are allowed (topic names: lowercase letters, digits, `-`, `_`). At most 20 files, each UTF-8 text under 256 KB. No symlinks.
- Every link from `SKILL.md` into `references/` must point at a file that exists.
- Every file in `references/` must be linked from `SKILL.md`.

### 2. Frontmatter

```markdown
---
name: duckdb
description: |
  DuckDB CLI (duckdb 1.x) for querying CSV, Parquet and JSON files with SQL ... Use when the user wants to ... Triggers on: duckdb, query a CSV with SQL, parquet, ...
metadata:
  version: "1.0.0"
  tool: duckdb
  tool-version: "1.1"
  generated: "2026-12-14"
  generator: "skillterm 0.1.0"
  argument-hint: "[options] [database-file]"
  tags:
    - sql
    - data
    - cli
---
```

- Required: `name` and `description` (at most 1,024 characters). The description says what the tool is, what the skill helps with, **when to use it**, and the words that should trigger it. Look at `skills/jq/SKILL.md` for the pattern.
- Recommended, under `metadata`: `version` (of the skill; bump it when you change the skill) as a quoted `MAJOR.MINOR.PATCH` string (for example, `version: "1.0.0"`). A top-level `version` is also accepted and follows the same format. Either field may be omitted. Also recommended: `tool-version` (the CLI version you checked against), `generated`, `generator` (if you used `skillterm generate`), `argument-hint` and `tags`.

#### What reaches the index?

The [index builder](scripts/registry.py) publishes these fields from `metadata` in each `index.json` entry:

| Field | If omitted |
| --- | --- |
| `version` | Top-level `version`, then `"1.0.0"` |
| `tool` | Skill folder name. Set `metadata.tool` when the CLI or product has a different name. |
| `tags` | Top-level `tags`, then an empty list |
| `author`, `license` | The corresponding top-level field, if present. Otherwise the builder omits that field. |

The builder also records the skill name, description, directory path and file list. `tool-version`, `generated`, `generator` and `argument-hint` stay in `SKILL.md`. For example, the DuckDB entry above publishes skill version `1.0.0`. Readers can find the tested CLI version `1.1` in the skill’s frontmatter.

### 3. Write it

The quickest start is to generate a draft from the tool's own documentation, then edit it:

```sh
skillterm generate duckdb                                  # from duckdb --help and its man page
skillterm generate fly --from-url https://fly.io/docs/flyctl/   # not installed? use its docs
```

skillterm uses an LLM you already have (Claude Code, Codex, Ollama or an API key; see `skillterm doctor`). To install skillterm: `brew install agentskillspro/tap/skillterm`, or `cargo install --locked --git https://github.com/agentskillspro/skillterm skillterm`. Writing the skill by hand is fine too.

Then check it: run the commands, fix flags that are wrong for the version you name, and remove anything you haven't verified. Put long option tables and troubleshooting in `references/`.

### 4. Check it locally

```sh
pip install pyyaml==6.0.2
python3 scripts/registry.py validate
```

This is exactly what CI runs. To try the skill in your agent, copy the folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex), or run `skillterm install ./skills/<name>`.

### 5. Open a pull request

Fill in the pull request checklist. CI (`.github/workflows/registry.yml`) runs `scripts/registry.py validate`, which checks that:

- the folder name matches the frontmatter `name`, and the description is present and at most 1,024 characters;
- only `SKILL.md` and `references/*.md` are included, with no symlinks;
- files are UTF-8 and under 256 KB, with at most 20 per skill;
- `SKILL.md` isn't far over 500 lines, and its links into `references/` resolve.

Don't edit `index.json`: after merge, CI rebuilds it, pinned to the merge commit with a SHA-256 for every file, so `skillterm install` can verify each download. A maintainer reads the skill before merging and may ask you to confirm specific commands.

## Other ways to help

- **Request a skill** for a CLI with the "Request a skill" issue form.
- **Report a problem** with an existing skill (a wrong flag, an outdated command, or it doesn't fire) with the "Report a problem with a skill" form.
- **Answer questions** in [Discussions Q&A](https://github.com/agentskillspro/skillterm-registry/discussions/categories/q-a).

## Licence

Skills are MIT licensed unless a skill's frontmatter says otherwise. By contributing, you agree to license your skill under MIT.

## Security

Never report a security problem in a public issue, pull request or discussion. Open this repository's **Security** tab and choose **Report a vulnerability** instead. That includes a skill that tells an agent to run something destructive or send data somewhere.

## Releasing

1. Move the `[Unreleased]` entries in `CHANGELOG.md` under a new
   `## [X.Y.Z] - YYYY-MM-DD` heading.
2. Merge to `main`, then tag that commit `vX.Y.Z` and push the tag.
3. The `Release` workflow creates the GitHub Release from that changelog
   section. It fails if the section is missing.

## More

- AgentSkillsPro [contributing guide](https://github.com/agentskillspro/.github/blob/main/CONTRIBUTING.md) and [Code of Conduct](https://github.com/agentskillspro/.github/blob/main/CODE_OF_CONDUCT.md)
- [Call for contributors](https://github.com/agentskillspro/.github/discussions/3) and the [Open Source Mentorship Programme](https://github.com/agentskillspro/.github/discussions/2)
- The [AgentSkillsPro roadmap board](https://github.com/orgs/agentskillspro/projects/1)
