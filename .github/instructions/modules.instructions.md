---
applyTo: "modules/**"
description: "Instructions for working with the DevOps Agent Python modules. Loaded when editing modules/ files."
---

# DevOps Agent — Module Code Instructions

## Agentic Architecture

This solution uses a composable skill architecture. The `.github/` folder defines the **agentic interface** (agent + skills + instructions) that drives the Python modules:

```
.github/                              modules/
├── agents/devops-agent.agent.md       ←→  agent.py (orchestrator entry point)
├── skills/prompt-parser/SKILL.md      ←→  prompt_parser.py
├── skills/ado-manager/SKILL.md        ←→  ado_manager.py
├── skills/scaffolder/SKILL.md         ←→  scaffolder.py
├── instructions/modules.instructions.md  (this file)
└── copilot-instructions.md            (workspace-wide context)
```

The agent definition routes user requests → reads the right SKILL.md → runs `agent.py` → chains output through 5 phases.

## Skill → Module Mapping

| Skill | Module | Purpose |
|-------|--------|---------|
| 1. Prompt Parser | `modules/prompt_parser.py` | NLP parsing of `@devops` prompts → structured config |
| 2. ADO Manager | `modules/ado_manager.py` | Azure DevOps repo/pipeline operations via `az` CLI |
| 3. Scaffolder | `modules/scaffolder.py` | Template-based code generation with fallback |

Agent entry point: `agent.py` (run via `python agent.py`)

## Conventions

- Python 3.10+ with type hints
- No external pip dependencies — stdlib only (`subprocess`, `json`, `shutil`, `re`, `argparse`)
- Cross-platform: `_SHELL = platform.system() == "Windows"` for `.cmd` wrappers
- Console output uses `[OK]`, `[!!]`, `[..]`, `[DRY]`, `[STEP]` markers — no emojis
- All `az` and `git` subprocess calls go through the `_run()` helper in `ado_manager.py`
- Function naming pattern: `verb_noun()` (e.g., `new_ado_repository()`, `invoke_scaffolding()`)
- No secrets or hardcoded org/PAT values in code

## When Editing Modules

If you modify a Python module, also update the corresponding SKILL.md in `.github/skills/` to keep parameters, functions, and output descriptions in sync.

| Module | SKILL.md |
|--------|----------|
| `modules/prompt_parser.py` | `.github/skills/prompt-parser/SKILL.md` |
| `modules/ado_manager.py` | `.github/skills/ado-manager/SKILL.md` |
| `modules/scaffolder.py` | `.github/skills/scaffolder/SKILL.md` |

## Design Principles

1. **Idempotent** — Reuse existing repos, skip existing pipelines
2. **Graceful fallback** — Unknown templates produce minimal scaffold instead of failing
3. **Dry-run first** — Always support `--dry-run` to preview without executing
4. **Cross-platform** — Detect Windows and adjust subprocess calls
5. **No secrets in code** — Auth via `az login` or `AZURE_DEVOPS_EXT_PAT`

## Adding New Skills

1. Create `modules/<skill_name>.py` with functions following `verb_noun()` pattern
2. Create `.github/skills/<skill-name>/SKILL.md` with the skill definition
3. Wire into `agent.py` as a new phase
4. Update the agent definition in `.github/agents/devops-agent.agent.md`
5. Update `AGENTS.md` and `CONSUMER.md`
