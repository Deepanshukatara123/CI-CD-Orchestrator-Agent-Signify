# Agents

## DevOps Agent

The DevOps Agent is an autonomous automation system that interprets natural language prompts
prefixed with `@devops` and executes Azure DevOps operations end-to-end.

### Identity

| Property | Value |
|----------|-------|
| **Name** | DevOps Agent |
| **Trigger** | `@devops` prefix in natural language prompt |
| **Runtime** | Python 3.10+ (cross-platform: Windows, macOS, Linux) |
| **Dependencies** | Python stdlib only (no pip install required) |
| **Auth** | `az login` or `AZURE_DEVOPS_EXT_PAT` environment variable |

### Capabilities

| Capability | Description |
|-----------|-------------|
| **Prompt Parsing** | Extracts project name, repositories, tech stacks, and options from `@devops` prompts |
| **Repository Creation** | Creates or reuses Azure DevOps Git repositories (idempotent) |
| **Code Scaffolding** | Generates project structures from templates or minimal scaffolds |
| **Git Operations** | Initializes repos, commits scaffolded code, pushes to any branch |
| **Pipeline Setup** | Creates Azure Pipelines from `azure-pipelines.yml` (trigger: merge to main only) |
| **Dry Run** | Preview the full plan without executing any changes |

### Invocation

```bash
# CLI (macOS / Linux)
python3 agent.py --prompt "@devops ..." --organization "https://dev.azure.com/ORG" --project "PROJECT"

# CLI (Windows)
python agent.py --prompt "@devops ..." --organization "https://dev.azure.com/ORG" --project "PROJECT"

# With custom branch
python3 agent.py --prompt "@devops ..." --organization "..." --project "..." --branch develop

# Dry run (no changes)
python3 agent.py --prompt "@devops ..." --organization "..." --project "..." --dry-run

# GitHub Actions (manual trigger)
# Go to Actions > DevOps Agent - Execute > Run workflow
```

### Arguments

| Argument | Short | Required | Default | Description |
|----------|-------|----------|---------|-------------|
| `--prompt` | `-p` | Yes | | Natural language prompt with `@devops` prefix |
| `--organization` | `-o` | Yes | | Azure DevOps organization URL |
| `--project` | `-P` | Yes | | Azure DevOps project name |
| `--branch` | `-b` | No | `main` | Branch to push code to |
| `--dry-run` | | No | | Preview plan without executing |

---

### Skills

#### 1. prompt-parser

Parses natural language into structured project configuration.

| Property | Value |
|----------|-------|
| **Skill Definition** | [.github/skills/prompt-parser/SKILL.md](.github/skills/prompt-parser/SKILL.md) |
| **Module** | `modules/prompt_parser.py` |
| **Input** | Natural language string |
| **Output** | Structured dict: `project_name`, `repositories[]`, `options` |
| **Functions** | `parse_devops_prompt()`, `detect_tech_stack()`, `detect_repo_type()`, `format_parsed_prompt()` |

**Detectable tech stacks**: Angular, React, Vue, .NET, Spring Boot, Node.js, Python, Flask, Django, FastAPI

**Detectable test frameworks**: xUnit, Playwright, RestSharp, pytest, Selenium, Cypress

**Prompt format** (repos can be inline or multi-line):
```
@devops Create a project called ProjectName. Set up:
1. repo-name - tech stack description
2. repo-name - tech stack description
```

#### 2. ado-manager

Manages all Azure DevOps operations via `az` CLI.

| Property | Value |
|----------|-------|
| **Skill Definition** | [.github/skills/ado-manager/SKILL.md](.github/skills/ado-manager/SKILL.md) |
| **Module** | `modules/ado_manager.py` |
| **Input** | Repo name, org URL, project name, branch |
| **Output** | Created/reused ADO resources |
| **Functions** | `assert_ado_prerequisites()`, `new_ado_repository()`, `push_repo_content()`, `new_ado_pipeline()` |

**Behaviors**:
- Validates Azure CLI, Git, DevOps extension, and auth before execution
- Creates repos or reuses existing ones (idempotent)
- Pushes to any specified branch
- Creates pipelines or skips if already exists
- Cross-platform: auto-detects Windows for `shell=True`

#### 3. scaffolder

Template-based code scaffolding with graceful fallback.

| Property | Value |
|----------|-------|
| **Skill Definition** | [.github/skills/scaffolder/SKILL.md](.github/skills/scaffolder/SKILL.md) |
| **Module** | `modules/scaffolder.py` |
| **Input** | Template name, target directory, templates root path |
| **Output** | Populated directory with project files |
| **Functions** | `invoke_scaffolding()`, `new_minimal_scaffold()` |

**Built-in templates**:

| Template | Tech Stack | Key Files |
|----------|-----------|-----------|
| `lumina-ui` | Angular 19, TypeScript | Components, services, routing, auth guard, `azure-pipelines.yml` |
| `lumina-backend` | .NET 9, ASP.NET Core | Controllers, services, repositories, Dockerfile, `azure-pipelines.yml` |
| `lumina-automation` | xUnit, Playwright, RestSharp | E2E tests, API tests, fixtures, `azure-pipelines.yml` |

**Fallback**: If no matching template exists, creates a minimal scaffold with `README.md` + `.gitignore`.

---

### Agent Flow

```
User Prompt (@devops ...)
    |
    v
[PHASE 1] prompt_parser.parse_devops_prompt()
    |  --> project_name, repositories[], options
    v
[PHASE 2] ado_manager.assert_ado_prerequisites()
    |  --> validates az CLI, git, auth, devops extension
    v
[PHASE 3] For each repository:
    |  ado_manager.new_ado_repository()     --> create/reuse ADO repo
    |  scaffolder.invoke_scaffolding()      --> copy template or minimal scaffold
    |  ado_manager.push_repo_content()      --> git init, commit, push to branch
    v
[PHASE 4] ado_manager.new_ado_pipeline()
    |  --> create Azure Pipeline (trigger: main only)
    v
[PHASE 5] Summary Report
    |  --> repo URLs, pipeline URLs, status
    v
Done
```

### Error Handling

| Scenario | Agent Behavior |
|----------|---------------|
| Repo already exists | Detected and reused (no duplicates created) |
| Pipeline already exists | Detected and skipped |
| Template not found | Falls back to minimal scaffold (README + .gitignore) |
| Auth failure | Prints clear error: run `az login` or set `AZURE_DEVOPS_EXT_PAT` |
| Windows OS | Auto-detects and uses `shell=True` for `.cmd` wrappers |
| Missing CLI tools | Fails fast with install instructions |

### Extending the Agent

**Add a new template**:
1. Create `templates/<name>/` with project files + `azure-pipelines.yml` + `.gitignore`
2. The scaffolder auto-discovers by name match

**Add a new skill**:
1. Create `modules/<skill_name>.py` with `verb_noun()` functions
2. Create `.github/skills/<skill-name>/SKILL.md` with the skill definition
3. Wire into `agent.py` as a new phase
4. Update the agent definition in `.github/agents/devops-agent.agent.md`
5. Document in this file under Skills
6. Update `CONSUMER.md` with examples
