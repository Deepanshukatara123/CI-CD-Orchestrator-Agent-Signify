# Copilot Instructions for DevOps Agent

## Project Context

This is a **prompt-driven DevOps automation agent** that takes natural language input prefixed with `@devops` and creates Azure DevOps repositories, scaffolds code, pushes commits, and sets up CI/CD pipelines.

See [README.md](../README.md) for full architecture and usage. This file captures agent-critical behaviour and conventions.

## Agentic Architecture

This solution uses a **composable skill architecture** exposed through a Python CLI and VS Code Copilot agent definitions.

### Agent & Skills (`.github/`)

| File | Role |
|------|------|
| [.github/agents/devops-agent.agent.md](agents/devops-agent.agent.md) | Main orchestrator agent — routes user requests to skills |
| [.github/skills/prompt-parser/SKILL.md](skills/prompt-parser/SKILL.md) | Skill 1: Parse `@devops` prompt into structured config |
| [.github/skills/ado-manager/SKILL.md](skills/ado-manager/SKILL.md) | Skill 2: Azure DevOps repo/pipeline operations via `az` CLI |
| [.github/skills/scaffolder/SKILL.md](skills/scaffolder/SKILL.md) | Skill 3: Template-based code scaffolding with fallback |

### Python Backend

| File | Role |
|------|------|
| [agent.py](../agent.py) | Main orchestrator entry point — 5-phase execution |
| [modules/prompt_parser.py](../modules/prompt_parser.py) | Skill 1 implementation — NLP parsing of @devops prompts |
| [modules/ado_manager.py](../modules/ado_manager.py) | Skill 2 implementation — ADO operations via `az` CLI |
| [modules/scaffolder.py](../modules/scaffolder.py) | Skill 3 implementation — template copy or minimal scaffold |

### Supporting Files

| File | Role |
|------|------|
| [.github/instructions/modules.instructions.md](instructions/modules.instructions.md) | Code editing rules for `modules/` files |
| [.github/workflows/ci.yml](workflows/ci.yml) | CI: lint + test on push/PR |
| [.github/workflows/run-agent.yml](workflows/run-agent.yml) | Manual: run agent via GitHub Actions |
| [AGENTS.md](../AGENTS.md) | Agent definition, skills, and invocation |
| [CONSUMER.md](../CONSUMER.md) | Consumer guide — how to use the agent |
| [templates/](../templates/) | Pre-built project templates |
| [tests/](../tests/) | Unit tests (pytest) |

## Coding Conventions

- Python 3.10+ with type hints
- No external pip dependencies (stdlib only: `subprocess`, `json`, `shutil`, `re`, `argparse`)
- Cross-platform: must work on Windows, macOS, and Linux
- On Windows, `az` and `git` are `.cmd` wrappers — always use `shell=True` on Windows
- Console output uses `[OK]`, `[!!]`, `[..]`, `[DRY]`, `[STEP]` markers — no emojis or Unicode
- All `az` and `git` subprocess calls go through the `_run()` helper in `ado_manager.py`

## Agent Design Principles

1. **Idempotent** — Running the agent twice with the same prompt reuses existing repos and skips existing pipelines
2. **Graceful fallback** — Unknown templates produce a minimal scaffold (README + .gitignore) instead of failing
3. **Dry-run first** — Always supports `--dry-run` to preview the plan before executing
4. **Cross-platform** — Detects Windows and adjusts subprocess calls accordingly
5. **No secrets in code** — Auth via `az login` or `AZURE_DEVOPS_EXT_PAT` env var

## How to Use the Agent

### Via VS Code Copilot Chat

Invoke the `devops-agent` agent by name. It reads the SKILL.md files and runs `agent.py`:

```
@devops-agent create project LuminaShop with Angular frontend and .NET API
@devops-agent scaffold a new project with 3 repos in MyOrg/MyProject
@devops-agent dry run: create project Demo with React frontend
```

### Via CLI Directly

```bash
# Full execution (all 5 phases)
python3 agent.py --prompt "@devops Create a project called LuminaShop. Set up: 1. lumina-ui - Angular 19 frontend 2. lumina-backend - .NET 9 API" --organization "https://dev.azure.com/MyOrg" --project "MyProject"

# Dry run (parse and preview only)
python3 agent.py --prompt "@devops ..." --organization "..." --project "..." --dry-run

# Custom branch
python3 agent.py --prompt "@devops ..." --organization "..." --project "..." --branch develop
```

## Build & Test Commands

```bash
# No pip install needed — stdlib only
# Run tests
pip install pytest
pytest tests/ -v

# Lint
pip install flake8
flake8 agent.py modules/ --max-line-length 120
```

## Project-specific conventions

### Idempotent operations
Repos are checked before creation — if already exists, reused. Pipelines are checked before creation — if already exists, skipped. The agent is safe to re-run with the same prompt.

### Template matching is by exact name
The scaffolder matches `templates/<repo-name>/` exactly. There is no fuzzy matching or tech-stack-based lookup. The repo name in the prompt must match a folder under `templates/`.

### Pipeline trigger is main-only
All `azure-pipelines.yml` in templates trigger **only on merges to `main`**. Do not change to `[main, develop, feature/*]`.

### Console output markers
Use these markers for consistency — no emojis or Unicode:
- `[OK]` — success
- `[!!]` — error
- `[..]` — info/skip
- `[DRY]` — dry-run preview
- `[STEP]` — phase marker

### Cross-platform subprocess calls
On Windows, `az` and `git` are `.cmd` wrappers. All subprocess calls go through `_run()` which applies `shell=True` on Windows via `_SHELL = platform.system() == "Windows"`.

## Anti-patterns

- Adding docstrings, comments, or type annotations to code you didn't change.
- Calling `python` directly in terminal commands on dev machines (use `python3` or the full path).
- Hardcoding org/PAT/project values in code or templates.
- Adding external pip dependencies — this project is stdlib-only.
- Combining multiple repos into a single prompt without numbered items.
- Suppressing or removing the `[!!]` error output from `_run()` — it surfaces real `az` CLI errors.
- Adding a new skill without updating BOTH the SKILL.md and the AGENTS.md.

