# skillterm community registry

[![CI](https://github.com/agentskillspro/skillterm-registry/actions/workflows/registry.yml/badge.svg)](https://github.com/agentskillspro/skillterm-registry/actions/workflows/registry.yml)
[![License](https://img.shields.io/github/license/agentskillspro/skillterm-registry)](LICENSE)

**Ready-made Agent Skills that make your coding agent fluent in popular CLIs.** Free, open, no account needed.

Each skill is a `SKILL.md` (plus optional `references/`) that agents like Claude Code and Codex load automatically when you work with that tool, so they use the real flags instead of guessing.

```bash
skillterm search kubernetes      # find a skill
skillterm install kubectl        # install it where your agent reads skills
```

Don't have skillterm? `brew install agentskillspro/tap/skillterm`, or build it with `cargo install --locked --git https://github.com/agentskillspro/skillterm skillterm` (it isn't on crates.io or npm yet). See [skillterm.agentskillspro.com](https://skillterm.agentskillspro.com).

Every file is listed in [`index.json`](index.json) with its SHA-256, pinned to a commit, and `skillterm install` checks each hash before anything reaches your skills folder.

## Skills

| Skill | Teaches your agent |
|---|---|
<!-- skills-table -->
| [`aws`](skills/aws/SKILL.md) | AWS CLI v2 (`aws`) for managing Amazon Web Services from the shell: S3 uploads/downloads/sync, EC2 instances, IAM roles and policies, STS identity and role assumption, Lambda invoke/deploy, CloudWatch Logs tail, CloudFormation stack deploy/delete, ECR docker login, EKS kubeconfig, SSM sessions, DynamoDB, tagging, profiles, SSO login and credentials |
| [`curl`](skills/curl/SKILL.md) | curl (v8.5) transfers data to or from a server using URLs over HTTP(S), FTP(S), SFTP, SCP, SMTP, IMAP, MQTT, WebSocket and more |
| [`docker`](skills/docker/SKILL.md) | Docker CLI (client for the Docker daemon) for building images, running and managing containers, and moving images to and from registries |
| [`ffmpeg`](skills/ffmpeg/SKILL.md) | FFmpeg universal media converter: transcode, cut, trim, convert, resize, compress and remux video and audio files |
| [`gh`](skills/gh/SKILL.md) | GitHub CLI (gh) for working with GitHub from the terminal: pull requests, issues, repositories, releases, GitHub Actions runs and workflows, gists, secrets and variables, labels, searches, Projects, codespaces, and raw REST/GraphQL calls via `gh api` |
| [`git`](skills/git/SKILL.md) | Git distributed version control CLI (git 2.43) |
| [`jq`](skills/jq/SKILL.md) | Command-line JSON processor (jq 1.7) |
| [`kubectl`](skills/kubectl/SKILL.md) | kubectl is the Kubernetes command-line client |
| [`rsync`](skills/rsync/SKILL.md) | rsync is a fast file-copying tool for local copies, remote copies over SSH, and rsync daemons |
| [`stripe`](skills/stripe/SKILL.md) | Stripe CLI (`stripe`) for building, testing and managing a Stripe integration from the terminal |
| [`tar`](skills/tar/SKILL.md) | GNU tar archiving utility for bundling files and directories into a single archive (.tar, .tar.gz/.tgz, .tar.bz2, .tar.xz, .tar.zst) and listing, extracting, comparing, appending to or deleting from archives |
| [`terraform`](skills/terraform/SKILL.md) | HashiCorp Terraform CLI for infrastructure as code (IaC) |

## Contribute a skill

1. Make one from the tool's own docs: `skillterm generate <tool>` (or write it by hand).
2. Check it reads well and the commands are correct. Remove anything you haven't verified.
3. Copy the folder to `skills/<name>/` in a fork of this repository and open a pull request.

CI validates every pull request: the folder name matches the frontmatter `name`, the description is present (max 1024 characters), only `SKILL.md` and `references/*.md` are included, no symlinks, files are UTF-8 and under 256 KB, and links into `references/` resolve. After merge, CI rebuilds `index.json`.

```bash
pip install pyyaml
python3 scripts/registry.py validate
```

## Run your own registry

Any folder or static host with an `index.json` works as a private team registry, so your team's agents learn your internal CLIs too:

```bash
skillterm index ~/work/team-skills          # writes index.json next to skills/
```

```toml
# ~/.skillterm/config.toml
[[registries]]
name = "team"
kind = "index"
url = "~/work/team-skills/index.json"
```

## License

Skills are MIT licensed unless a skill's frontmatter says otherwise.
