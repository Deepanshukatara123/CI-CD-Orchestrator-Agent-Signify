---
name: ado-manager
description: "Manage Azure DevOps operations: validate prerequisites, create repositories, push code, create pipelines. Handles existing resources gracefully (idempotent). Use when: create repo, push code, create pipeline, validate auth, check prerequisites, new repository, setup pipeline, ADO operations."
argument-hint: "Repo name, organization URL, project name, and branch"
---

# Skill 2: ADO Manager

Part of the [devops-agent](../../agents/devops-agent.agent.md) agent. This skill handles all Azure DevOps operations across Phases 2, 3, and 4.

## When to Use

- Validate that Azure CLI, Git, DevOps extension, and auth are ready (Phase 2)
- Create or reuse Azure DevOps repositories (Phase 3)
- Push scaffolded code to ADO repos (Phase 3)
- Create Azure Pipelines from YAML in repos (Phase 4)

## Functions

### `assert_ado_prerequisites(organization, project)`

Validates the full toolchain before any operations:

| Check | Action on failure |
|-------|-------------------|
| Azure CLI (`az`) installed | Exit with install instructions |
| `azure-devops` extension | Auto-installs if missing |
| Git installed | Exit with install instructions |
| Authenticated (`az account show`) | Exit: run `az login` or set PAT |
| Configure defaults | Sets org + project defaults |

### `new_ado_repository(repo_name, organization, project)`

Creates a new ADO repo or reuses an existing one.

| Scenario | Behavior |
|----------|----------|
| Repo does not exist | Creates it, returns metadata |
| Repo already exists | Reuses it, returns existing metadata (idempotent) |
| Creation fails | Prints actual error from `az` stderr, exits |

**Returns**: JSON dict with `id`, `name`, `remoteUrl`, etc.

### `push_repo_content(repo_dir, clone_url, commit_message, branch)`

Initializes git, commits all files, and pushes to ADO:

1. `git init`
2. `git remote add origin <clone_url>`
3. `git add -A`
4. `git commit -m "<message>"`
5. `git branch -M <branch>`
6. `git push -u origin <branch>` (force-push on retry if first push fails)

### `new_ado_pipeline(repo_name, pipeline_name, organization, project, yaml_path, branch)`

Creates an Azure Pipeline from a YAML file in the repo.

| Scenario | Behavior |
|----------|----------|
| Pipeline does not exist | Creates with `--skip-first-run true` |
| Pipeline already exists | Skips (idempotent) |
| Creation fails | Prints error |

**Pipeline trigger**: Configured to trigger **only on merges to `main`**.

## Required Parameters

| Parameter | Description |
|-----------|-------------|
| `organization` | ADO organization URL (e.g., `https://dev.azure.com/myorg`) |
| `project` | ADO project name |
| `repo_name` | Repository name to create/use |

## Optional Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `branch` | `main` | Branch to push to and configure pipeline on |
| `yaml_path` | `azure-pipelines.yml` | Path to pipeline YAML in the repo |

## Cross-Platform Support

On Windows, `az` and `git` are `.cmd` wrappers that require `shell=True`:

```python
_SHELL = platform.system() == "Windows"
```

All subprocess calls go through the `_run()` helper which applies this automatically.

## Authentication

Two methods supported:

1. **Azure CLI login**: `az login`
2. **PAT token**: Set `AZURE_DEVOPS_EXT_PAT` environment variable

PAT scope required: **Code (Read, Write & Manage)** + **Build (Read & Execute)**

## Output

Console markers:
- `[OK]` — Success
- `[!!]` — Error
- `[..]` — Info/skip
- `[DRY]` — Dry-run preview
- `[STEP]` — Phase marker

## Implementation

Source: [modules/ado_manager.py](../../modules/ado_manager.py)

## Chaining

- **Input from Skill 1**: `repositories[].name` → used as `repo_name`
- **Output to Skill 3**: `remoteUrl` → used as `clone_url` for git push
- **Output to Phase 4**: `repo_name` → used for pipeline creation
