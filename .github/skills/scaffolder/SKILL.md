---
name: scaffolder
description: "Template-based project code scaffolding with graceful fallback. Copies matching template or creates minimal scaffold (README + .gitignore). Use when: scaffold project, generate code, use template, create project files, copy template, minimal scaffold, unknown template."
argument-hint: "Template name matching a folder under templates/"
---

# Skill 3: Scaffolder

Part of the [devops-agent](../../agents/devops-agent.agent.md) agent. This is the third skill, used in Phase 3 after repo creation.

Copies project files from a matching template directory into the target repo, or creates a minimal scaffold if no template matches.

## When to Use

- After a repo is created on ADO and needs project files
- User wants to scaffold a specific tech stack
- Part of every agent execution (Phase 3, after repo creation)

## How It Works

1. Looks for `templates/<repo_name>/` matching the repo name exactly
2. If found → copies all files from the template into the target directory
3. If not found → creates a minimal scaffold (README.md + .gitignore)

## Functions

### `invoke_scaffolding(template_name, target_dir, templates_root)`

Main entry point. Attempts template copy, falls back to minimal scaffold.

| Scenario | Behavior |
|----------|----------|
| Template directory exists | Copies all files recursively using `shutil.copytree(dirs_exist_ok=True)` |
| Template not found | Calls `new_minimal_scaffold()` |

### `new_minimal_scaffold(target_dir, repo_name)`

Creates two files:
- `README.md` — with repo name and placeholder content
- `.gitignore` — with common ignore patterns (IDE, OS, build artifacts)

## Built-in Templates

| Template | Tech Stack | Key Files |
|----------|-----------|-----------|
| `lumina-ui` | Angular 19, TypeScript, Standalone Components | `angular.json`, `package.json`, routing, auth guard, HTTP interceptor, pages, services, `azure-pipelines.yml` |
| `lumina-backend` | .NET 9, ASP.NET Core Web API | Controllers, Services, Repositories (CSV data), Models, Dockerfile, `azure-pipelines.yml` |
| `lumina-automation` | xUnit, Playwright, RestSharp | E2E tests, API tests, Fixtures, `azure-pipelines.yml` |

### Template Pipeline Stages

All built-in templates include `azure-pipelines.yml` with:
```
Lint → Test → Build → Staging → Production
```
- Trigger: **only on merges to `main`**
- Staging: deploys automatically
- Production: requires environment approval gates

## Adding New Templates

1. Create `templates/<name>/` with all project files
2. Include `azure-pipelines.yml` for CI/CD
3. Include `.gitignore` appropriate for the tech stack
4. The scaffolder auto-discovers by exact name match against the repo name

## Minimal Scaffold Output

When no template matches:

```
<repo>/
├── README.md       # "# <repo-name>" with placeholder content
└── .gitignore      # IDE, OS, and build artifact ignores
```

## Required Parameters

| Parameter | Description |
|-----------|-------------|
| `template_name` | Name to look up in `templates/` (usually the repo name) |
| `target_dir` | Local directory to copy files into |
| `templates_root` | Path to the `templates/` directory |

## Output

Console markers:
- `[OK] Scaffolded '<name>' from template` — template found and copied
- `[!!] Template '<name>' not found` — falling back
- `[OK] Created minimal scaffold for '<name>'` — fallback complete

## Implementation

Source: [modules/scaffolder.py](../../modules/scaffolder.py)

## Chaining

- **Input from Skill 1**: `repositories[].name` → used as `template_name`
- **Input from Skill 2**: `repo_dir` → used as `target_dir`
- **Output to Skill 2**: Populated directory ready for `push_repo_content()`
