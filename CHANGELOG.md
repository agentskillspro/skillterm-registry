# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- The validator reports reference files that SKILL.md never links to (#17).
- Twelve seed skills for popular CLIs: aws, curl, docker, ffmpeg, gh, git, jq,
  kubectl, rsync, stripe, tar and terraform.
- A validator and index builder (`scripts/registry.py`); CI rebuilds
  `index.json` on main, pinned to the commit that holds the skill files, so
  every `skillterm install` is reproducible and hash-verified.
- Documentation for building a team registry with `skillterm index`.
- A guide to adding a skill, issue forms and a pull request template.

### Fixed
- index.json and CONTRIBUTING.md agree on which metadata fields are published (#18).
- The validator checks ./references/ links and links between reference files (#16).
- The validator rejects unquoted or non-SemVer skill versions, which YAML could turn into the wrong number (#14).

[Unreleased]: https://github.com/agentskillspro/skillterm-registry/commits/main
