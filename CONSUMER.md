# Consumer Guide -- DevOps Agent

This guide explains how to use the DevOps Agent to create Azure DevOps repositories,
scaffold code, push commits, and set up CI/CD pipelines from a single prompt.

---

## Prerequisites

Before using the agent, make sure you have:

1. **Python 3.10+** installed (`python3 --version`)
2. **Azure CLI** installed (`az --version`)
3. **Git** installed (`git --version`)
4. **Azure DevOps extension** installed:
   ```bash
   az extension add --name azure-devops
   ```
5. **Authenticated** to Azure:
   ```bash
   az login
   ```
   Or set a PAT token:
   ```bash
   # macOS / Linux
   export AZURE_DEVOPS_EXT_PAT="your-pat-token"

   # Windows (PowerShell)
   $env:AZURE_DEVOPS_EXT_PAT = "your-pat-token"
   ```

> **PAT Scope Required**: Code (Read, Write & Manage) + Build (Read & Execute)

---

## How to Write a Prompt

The agent understands natural language prompts prefixed with `@devops`. Structure your prompt like this:

```
@devops Create a project called <ProjectName>. Set up:
1. <repo-name> - <tech stack description>
2. <repo-name> - <tech stack description>
3. <repo-name> - <tech stack description>
```

### Examples

**Single repo:**
```
@devops Create a project called MyApp. Set up: 1. my-api - .NET 9 API
```

**Multiple repos (inline):**
```
@devops Create a project called LuminaShop. Set up: 1. lumina-ui - Angular 19 frontend 2. lumina-backend - .NET 9 API 3. lumina-automation - xUnit + Playwright tests
```

**Multiple repos (multi-line):**
```
@devops Create a project called LuminaShop. Set up:
1. lumina-ui - Angular 19 + TypeScript standalone frontend
2. lumina-backend - .NET 9 + ASP.NET Core API with CSV data
3. lumina-automation - xUnit + Playwright test suite
```

**With options:**
```
@devops Create a project called MyApp. Set up: 1. my-ui - React frontend. Include README files and .gitignore. No pipeline.
```

### Recognized Tech Stacks

| Category | Keywords Detected |
|----------|------------------|
| **Frontend** | Angular, React, Vue |
| **Backend** | .NET, ASP.NET, Spring Boot, Node.js, Express, Python, Flask, Django, FastAPI |
| **Testing** | xUnit, Playwright, RestSharp, pytest, Selenium, Cypress |
| **Data** | Excel, CSV, SQL, database |

### Prompt Options

| Keyword in Prompt | Effect |
|-------------------|--------|
| `README` | Marks README as requested |
| `.gitignore` / `gitignore` | Marks .gitignore as requested |
| `no pipeline` / `skip pipeline` | Skips Azure Pipeline creation |

---

## Running the Agent

### Basic Usage

```bash
python3 agent.py --prompt "@devops Create a project called LuminaShop. Set up: 1. lumina-ui - Angular 19 frontend 2. lumina-backend - .NET 9 API 3. lumina-automation - xUnit + Playwright tests" --organization "https://dev.azure.com/YOUR_ORG" --project "YOUR_PROJECT"
```

### Dry Run (preview only, no changes)

Always do a dry run first to verify parsing:

```bash
python3 agent.py --prompt "@devops Create a project called LuminaShop. Set up: 1. lumina-ui - Angular 19 frontend 2. lumina-backend - .NET 9 API" --organization "https://dev.azure.com/YOUR_ORG" --project "YOUR_PROJECT" --dry-run
```

### Push to a Custom Branch

```bash
python3 agent.py --prompt "@devops Create a project called LuminaShop. Set up: 1. lumina-ui - Angular 19 frontend" --organization "https://dev.azure.com/YOUR_ORG" --project "YOUR_PROJECT" --branch develop
```

### All Arguments

| Argument | Short | Required | Default | Description |
|----------|-------|----------|---------|-------------|
| `--prompt` | `-p` | Yes | | Your `@devops` prompt |
| `--organization` | `-o` | Yes | | ADO org URL (e.g., `https://dev.azure.com/myorg`) |
| `--project` | `-P` | Yes | | ADO project name |
| `--branch` | `-b` | No | `main` | Branch to push code to |
| `--dry-run` | | No | | Show plan without executing |

---

## What the Agent Does (Step by Step)

When you run the agent, it executes five phases:

### Phase 1 -- Parse Prompt

The agent extracts:
- **Project name** from "project called X" or "project named X"
- **Repositories** from numbered list items (e.g., `1. repo-name - description`)
- **Tech stacks** by detecting keywords like Angular, .NET, Playwright
- **Options** like skip pipeline, include README

### Phase 2 -- Validate Prerequisites

Checks that `az`, `git`, Azure DevOps extension, and authentication are all ready.

### Phase 3 -- Create Repos, Scaffold, and Push

For each repository in the prompt:
1. Creates the repo on Azure DevOps (or reuses if it already exists)
2. Scaffolds project files from a matching template (or creates a minimal scaffold)
3. Commits and pushes the code to the specified branch

### Phase 4 -- Create Pipelines

Creates an Azure Pipeline for each repo using the `azure-pipelines.yml` in the repo.
Pipelines trigger **only on merges to `main`**.

### Phase 5 -- Summary

Prints a summary with links to all repos and pipelines.

---

## Built-in Templates

The agent ships with three production-ready templates:

### lumina-ui (Angular 19)

Scaffolds a complete Angular 19 standalone frontend:
- Routing with lazy-loaded pages (Home, Products, Cart)
- Auth guard and HTTP interceptor
- Header component with navigation
- Product service and model
- `azure-pipelines.yml` with lint, test, build, staging, and production stages

### lumina-backend (.NET 9)

Scaffolds a .NET 9 ASP.NET Core Web API:
- Products and Health controllers
- Service and repository layers (CSV-based data)
- Product model and API response wrapper
- Dockerfile for containerization
- `azure-pipelines.yml` with restore, test, build, staging, and production stages

### lumina-automation (xUnit + Playwright)

Scaffolds a test automation project:
- E2E tests with Playwright (HomePageTests)
- API tests with RestSharp (ProductApiTests)
- Shared fixtures (PlaywrightFixture, TestSettings)
- `azure-pipelines.yml` with test execution stages

### Custom/Unknown Templates

If the repo name doesn't match any template, a **minimal scaffold** is created:
- `README.md` with the repo name
- `.gitignore` with common ignore rules

---

## Running via GitHub Actions

You can trigger the agent remotely without any local setup:

1. Go to **Actions** > **DevOps Agent - Execute** > **Run workflow**
2. Fill in:
   - **prompt**: Your `@devops` prompt text
   - **organization**: ADO organization URL
   - **project**: ADO project name
   - **dry_run**: Set to `true` for a safe preview
3. Click **Run workflow**

**Required repository secrets**:
- `AZURE_CREDENTIALS` -- Azure service principal (JSON format)
- `ADO_PAT` -- Azure DevOps Personal Access Token

---

## Verifying Results

After the agent runs, check:

- **Repos**: `https://dev.azure.com/YOUR_ORG/YOUR_PROJECT/_git`
- **Pipelines**: `https://dev.azure.com/YOUR_ORG/YOUR_PROJECT/_build`
- **Code**: Click into each repo to see the scaffolded files

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `No repositories found in prompt` | Make sure repos are formatted as `1. name - description` |
| `Not logged in to Azure CLI` | Run `az login` or set `AZURE_DEVOPS_EXT_PAT` |
| `Failed to create repo` | Check that your account has "Create repository" permission in the ADO project |
| `Pipeline already exists` | Normal -- the agent skips existing pipelines (idempotent) |
| `Template not found` | Expected for custom names -- a minimal scaffold is created instead |
| `FileNotFoundError` on Windows | Make sure Python 3.10+ is installed and in your PATH |

---

## Extending the Agent

### Add a New Template

1. Create `templates/<name>/` with your project files
2. Include `azure-pipelines.yml` and `.gitignore`
3. The scaffolder auto-discovers it by name match

### Add a New Skill

1. Create `modules/<skill_name>.py` with functions following the `verb_noun()` pattern
2. Import and wire it into `agent.py` as a new phase
3. Document it in `AGENTS.md` under Skills
4. Add usage examples to this file
