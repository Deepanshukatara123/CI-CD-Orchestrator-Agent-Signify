# DevOps Agent -- Prompt-Driven Azure DevOps Automation

A **modular agentic system** that takes a natural language prompt and automatically creates Azure DevOps repositories, scaffolds project code, commits/pushes, and sets up CI/CD pipelines. Works on **Windows, macOS, and Linux**.

---

## Quick Start

```bash
python3 agent.py --prompt "@devops Create a project called LuminaShop. Set up: 1. lumina-ui - Angular 19 frontend 2. lumina-backend - .NET 9 API 3. lumina-automation - xUnit + Playwright tests" --organization "https://dev.azure.com/YOUR_ORG" --project "YOUR_PROJECT"
```

---

## How It Works

Give it a prompt like this:

```
@devops Create a new e-commerce project called LuminaShop on ADO.
Set up three repositories:
1. lumina-ui - Angular 19 + TypeScript standalone frontend
2. lumina-backend - .NET 9 + ASP.NET Core API with Excel/CSV data
3. lumina-automation - xUnit + Playwright test suite

Include standard folder structures, README files, and .gitignore for each.
```

The agent parses the prompt, extracts the project config, then executes five phases:

| Phase | Action |
|-------|--------|
| 1 | **Parse** the natural language prompt into structured config |
| 2 | **Validate** prerequisites (Azure CLI, Git, auth, DevOps extension) |
| 3 | **Create repos** on ADO, scaffold code from templates, commit and push |
| 4 | **Create Azure Pipelines** for each repo |
| 5 | **Report** summary with links |

---

## Architecture

```
CI-CD-Orchestrator-Agent-Signify/
|-- agent.py                     # Entry point / orchestrator
|-- AGENTS.md                    # Agent capabilities and skills definition
|-- CONSUMER.md                  # Consumer guide — how to use the agent
|-- README.md
|-- .gitignore
|
|-- .github/
|   |-- copilot-instructions.md  # Copilot coding conventions for this repo
|   |-- agents/
|   |   |-- devops-agent.agent.md    # Main orchestrator agent definition
|   |-- instructions/
|   |   |-- modules.instructions.md  # Code editing rules for modules/
|   |-- skills/
|   |   |-- prompt-parser/
|   |   |   |-- SKILL.md            # Skill 1: NLP prompt parsing
|   |   |-- ado-manager/
|   |   |   |-- SKILL.md            # Skill 2: ADO operations
|   |   |-- scaffolder/
|   |       |-- SKILL.md            # Skill 3: Template scaffolding
|   |-- workflows/
|       |-- ci.yml               # CI: lint + test on every push/PR
|       |-- run-agent.yml        # Manual trigger: run agent via GitHub Actions
|
|-- modules/
|   |-- __init__.py
|   |-- prompt_parser.py         # Skill 1: NLP prompt -> structured config
|   |-- ado_manager.py           # Skill 2: Azure DevOps API operations
|   |-- scaffolder.py            # Skill 3: Template-based code generation
|
|-- templates/
|   |-- lumina-ui/               # Angular 19 project scaffold
|   |-- lumina-backend/          # .NET 9 API project scaffold
|   |-- lumina-automation/       # xUnit + Playwright test scaffold
|
|-- tests/
    |-- test_prompt_parser.py    # Unit tests for prompt parsing
    |-- test_scaffolder.py       # Unit tests for scaffolding
```

### Agent Skills (Modules)

| Skill | Module | Purpose |
|-------|--------|---------|
| **Prompt Parser** | `modules/prompt_parser.py` | Extracts project name, repo names, tech stacks, repo types, and options from natural language |
| **ADO Manager** | `modules/ado_manager.py` | Creates repos, pushes code, creates pipelines via `az` CLI. Handles existing resources gracefully |
| **Scaffolder** | `modules/scaffolder.py` | Copies from `templates/` if a match exists, otherwise generates a minimal scaffold |

### Agent Flow

```
User Prompt --> [prompt_parser] --> Structured Config
                                        |
                                   [ado_manager] --> Validate Prerequisites
                                        |
                               For each repository:
                                   [ado_manager] --> Create ADO Repo
                                   [scaffolder]  --> Scaffold from template
                                   [ado_manager] --> Git push to ADO
                                        |
                                   [ado_manager] --> Create Azure Pipelines
                                        |
                                   Summary Report
```

### Built-in Templates

| Template | Tech Stack | Contents |
|----------|-----------|----------|
| `lumina-ui` | Angular 19, TypeScript, Standalone Components | Routing, auth guard, HTTP interceptor, pages (home/products/cart), services, `azure-pipelines.yml` |
| `lumina-backend` | .NET 9, ASP.NET Core Web API | Controllers, Services, Repositories (CSV-based), Models, Dockerfile, `azure-pipelines.yml` |
| `lumina-automation` | xUnit, Playwright, RestSharp | E2E tests, API tests, Fixtures, `azure-pipelines.yml` |

> **Note**: If the repo name doesn't match any template, a minimal scaffold (README + .gitignore) is created.

---

## Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Python | 3.10+ | [python.org](https://www.python.org/downloads/) |
| Azure CLI | 2.x+ | [Install Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) |
| Azure DevOps extension | latest | `az extension add --name azure-devops` |
| Git | 2.x+ | [git-scm.com](https://git-scm.com/downloads) |

> **No pip install needed** -- the agent uses only Python standard library modules.

### Authentication

Login to Azure CLI first:

```bash
az login
```

Or use a Personal Access Token (PAT) with **Code: Read, write & manage** scope:

```bash
# Linux / macOS
export AZURE_DEVOPS_EXT_PAT="your-personal-access-token"

# Windows (PowerShell)
$env:AZURE_DEVOPS_EXT_PAT = "your-personal-access-token"

# Windows (cmd)
set AZURE_DEVOPS_EXT_PAT=your-personal-access-token
```

---

## Usage

### Create repos with templates (real execution)

```bash
python3 agent.py --prompt "@devops Create a project called LuminaShop. Set up: 1. lumina-ui - Angular 19 frontend 2. lumina-backend - .NET 9 API 3. lumina-automation - xUnit + Playwright tests" --organization "https://dev.azure.com/YOUR_ORG" --project "YOUR_PROJECT"
```

### Push to a custom branch

```bash
python3 agent.py --prompt "@devops Create a project called LuminaShop. Set up: 1. lumina-ui - Angular 19 frontend" --organization "https://dev.azure.com/YOUR_ORG" --project "YOUR_PROJECT" --branch develop
```

### Dry run (parse and plan only, no changes made)

```bash
python3 agent.py --prompt "@devops Create a project called MyApp. Set up: 1. my-frontend - React 2. my-api - Node.js Express" --organization "https://dev.azure.com/YOUR_ORG" --project "YOUR_PROJECT" --dry-run
```

### Create a single repo

```bash
python3 agent.py --prompt "@devops Create a project called Demo. Set up: 1. demo-api - .NET 9 API" --organization "https://dev.azure.com/YOUR_ORG" --project "YOUR_PROJECT"
```

### CLI Arguments

| Argument | Short | Required | Default | Description |
|----------|-------|----------|---------|-------------|
| `--prompt` | `-p` | Yes | | Natural language prompt describing the project |
| `--organization` | `-o` | Yes | | Azure DevOps organization URL |
| `--project` | `-P` | Yes | | Azure DevOps project name |
| `--branch` | `-b` | No | `main` | Branch name to push code to |
| `--dry-run` | | No | | Parse and show plan without executing anything |

### What the Agent Does

| Step | Action |
|------|--------|
| 1 | Parses the prompt to extract project name, repo names, tech stacks |
| 2 | Validates prerequisites (Azure CLI, Git, auth, DevOps extension) |
| 3 | Creates each repo on Azure DevOps (reuses if already exists) |
| 4 | Scaffolds code from matching template (or creates minimal scaffold) |
| 5 | Commits and pushes scaffolded code to the specified branch |
| 6 | Creates Azure Pipelines from `azure-pipelines.yml` in each repo |
| 7 | Prints summary with URLs to repos and pipelines |

> **Pipeline trigger**: Pipelines are configured to trigger **only on merges to `main`** branch. Pushing to other branches (e.g., `develop`) will not trigger a pipeline run.

### Verify

After running, check your repos and pipelines at:
- **Repos**: `https://dev.azure.com/YOUR_ORG/YOUR_PROJECT/_git`
- **Pipelines**: `https://dev.azure.com/YOUR_ORG/YOUR_PROJECT/_build`

---

## Running via GitHub Actions

You can also trigger the agent from GitHub Actions without any local setup.

1. Go to **Actions** > **DevOps Agent - Execute** > **Run workflow**
2. Fill in the prompt, organization, and project
3. Set dry run to `true` for a safe test

**Required secrets**:
- `AZURE_CREDENTIALS` — Azure service principal credentials (JSON)
- `ADO_PAT` — Azure DevOps Personal Access Token

---

## Running Tests

```bash
pip install pytest
pytest tests/ -v
```

---

## Adding New Templates

1. Create a folder under `templates/` matching the repo name (e.g., `templates/my-template/`)
2. Add all project files including `azure-pipelines.yml` and `.gitignore`
3. The scaffolder will automatically pick it up by name match

---

## Pipeline Stages (per repo)

```
Lint -> Test -> Build -> Staging -> Production
```

- **Staging** deploys automatically on `main` branch pushes
- **Production** requires environment approval gates

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Angular 19 + TypeScript (Standalone Components) |
| Backend | .NET 9 + ASP.NET Core Web API |
| Data | CSV file-based repositories |
| Testing | xUnit + Playwright + RestSharp |
| CI/CD | Azure Pipelines |
| Containerization | Docker |
| Agent Runtime | Python 3.10+ + Azure CLI (cross-platform) |

---

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Repo already exists | Detected and reused (no duplicates) |
| Pipeline already exists | Detected and skipped |
| Template not found | Falls back to minimal scaffold (README + .gitignore) |
| Auth failure | Clear error with instructions to run `az login` or set PAT |
| Windows | Automatically uses `shell=True` for `az.cmd` / `git.cmd` wrappers |

---

## Documentation

| File | Purpose |
|------|---------|
| `README.md` | This file -- project overview and quick start |
| `CONSUMER.md` | **Consumer guide** -- detailed usage instructions, prompt format, troubleshooting |
| `AGENTS.md` | **Agent definition** -- identity, skills, flow, arguments, error handling |
| `.github/copilot-instructions.md` | Copilot coding conventions and agent design principles |
| `.github/workflows/ci.yml` | CI pipeline: lint + test on every push/PR |
| `.github/workflows/run-agent.yml` | Manual trigger: run agent via GitHub Actions |