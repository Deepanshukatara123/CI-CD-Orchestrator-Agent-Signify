---
name: prompt-parser
description: "Parse natural language @devops prompts into structured project configuration. Extracts project name, repositories, tech stacks, repo types, and options. Use when: parse prompt, extract config, parse @devops, detect tech stack, identify repos, understand prompt."
argument-hint: "A natural language @devops prompt string"
---

# Skill 1: Prompt Parser

Part of the [devops-agent](../../agents/devops-agent.agent.md) agent. This is the first skill in the execution chain (Phase 1).

Parses natural language `@devops` prompts into structured configuration that drives all subsequent skills.

## When to Use

- User provides an `@devops` prompt to parse
- User wants to understand what the agent will create from a prompt
- Part of every agent execution (Phase 1)
- Used implicitly by `--dry-run` to preview the plan

## What Gets Extracted

| Field | Description | Example |
|-------|-------------|---------|
| `project_name` | Project name from "project called X" | `LuminaShop` |
| `repositories[]` | List of repos from numbered items | `[{name: "lumina-ui", ...}]` |
| `repositories[].tech_stack` | Detected framework, language, features | `{framework: "angular", language: "typescript"}` |
| `repositories[].type` | Classified repo type | `frontend`, `backend`, `automation`, `generic` |
| `options.include_readme` | README requested in prompt | `true` / `false` |
| `options.include_gitignore` | .gitignore requested in prompt | `true` / `false` |
| `options.include_pipeline` | Pipeline creation (default true) | `false` if "no pipeline" in prompt |

## Prompt Format

```
@devops Create a project called <ProjectName>. Set up:
1. <repo-name> - <tech stack description>
2. <repo-name> - <tech stack description>
```

Both inline and multi-line repo lists are supported. Inline items are normalized to separate lines via regex.

## Tech Stack Detection

| Category | Keywords Detected |
|----------|------------------|
| **Frontend** | Angular (+ version), React, Vue |
| **Backend** | .NET (+ version), ASP.NET, Spring Boot, Java, Node.js, Express, Python, Flask, Django, FastAPI |
| **Testing** | xUnit, Playwright, RestSharp, pytest, Selenium, Cypress |
| **Data** | Excel, CSV, SQL, database |
| **Features** | standalone |

## Repo Type Classification

| Type | Triggered by name or description containing |
|------|---------------------------------------------|
| `frontend` | ui, frontend, web, app, angular, react, vue |
| `backend` | backend, api, server, service, asp.net, spring, express |
| `automation` | test, automation, qa, e2e, playwright, selenium, xunit, pytest |
| `generic` | anything else |

## Functions

| Function | Input | Output |
|----------|-------|--------|
| `parse_devops_prompt(prompt)` | Raw prompt string | Structured dict with project_name, repositories[], options |
| `detect_tech_stack(description)` | Tech description string | Dict with framework, language, features[] |
| `detect_repo_type(name, description)` | Repo name + description | String: `frontend`, `backend`, `automation`, `generic` |
| `format_parsed_prompt(parsed)` | Parsed config dict | Prints formatted output to console |

## Output

Returns a dict:

```python
{
    "project_name": "LuminaShop",
    "repositories": [
        {
            "name": "lumina-ui",
            "description": "Angular 19 frontend",
            "tech_stack": {"framework": "angular", "language": "typescript", "features": ["angular-19"]},
            "type": "frontend"
        }
    ],
    "options": {
        "include_readme": False,
        "include_gitignore": False,
        "include_pipeline": True
    }
}
```

## Implementation

Source: [modules/prompt_parser.py](../../modules/prompt_parser.py)

## Chaining

- **Output to Skill 2 (ADO Manager)**: `repositories[].name` → used for repo creation
- **Output to Skill 3 (Scaffolder)**: `repositories[].name` → used as template name lookup
- **Output to Phase 4**: `options.include_pipeline` → controls whether pipelines are created
