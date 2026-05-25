"""
prompt_parser.py
Parses natural language @devops prompts into structured project config.
"""

import re


def parse_devops_prompt(prompt: str) -> dict:
    """Parse a natural language prompt into project config."""
    result = {
        "project_name": "",
        "repositories": [],
        "options": {
            "include_readme": False,
            "include_gitignore": False,
            "include_pipeline": True,
        },
    }

    # --- Extract project name ---
    name_patterns = [
        r"project\s+called\s+(\S+)",
        r"project\s+named\s+(\S+)",
        r"called\s+(\S+)\s+on",
        r"project\s+(\S+)\s+on",
    ]
    for pattern in name_patterns:
        m = re.search(pattern, prompt, re.IGNORECASE)
        if m:
            result["project_name"] = m.group(1).rstrip(".").strip()
            break
    if not result["project_name"]:
        result["project_name"] = "MyProject"

    # --- Extract repositories ---
    # Normalize inline numbered items onto separate lines
    normalized = re.sub(r"(\s)(\d+\.)\s", r"\n\2 ", prompt)

    repo_pattern = r"(?m)^\s*\d+\.\s+(\S+)\s*[-]+\s*(.+)$"
    for m in re.finditer(repo_pattern, normalized):
        repo_name = m.group(1).strip()
        tech_desc = m.group(2).strip()
        result["repositories"].append({
            "name": repo_name,
            "description": tech_desc,
            "tech_stack": detect_tech_stack(tech_desc),
            "type": detect_repo_type(repo_name, tech_desc),
        })

    # --- Extract options ---
    if re.search(r"README", prompt):
        result["options"]["include_readme"] = True
    if re.search(r"\.gitignore|gitignore", prompt, re.IGNORECASE):
        result["options"]["include_gitignore"] = True
    if re.search(r"no\s*pipeline|skip\s*pipeline|without\s*pipeline", prompt, re.IGNORECASE):
        result["options"]["include_pipeline"] = False

    return result


def detect_tech_stack(description: str) -> dict:
    """Detect framework, language, and features from a description string."""
    stack = {"framework": "unknown", "language": "unknown", "features": []}
    desc = description.lower()

    # Frontend frameworks
    m = re.search(r"angular\s*(\d+)?", desc)
    if m:
        stack["framework"] = "angular"
        stack["language"] = "typescript"
        version = m.group(1) or "19"
        stack["features"].append(f"angular-{version}")
    elif "react" in desc:
        stack["framework"] = "react"
        stack["language"] = "typescript"
    elif "vue" in desc:
        stack["framework"] = "vue"
        stack["language"] = "typescript"

    # Backend frameworks
    m = re.search(r"\.net\s*(\d+)?|asp\.net|dotnet", desc)
    if m:
        stack["framework"] = "dotnet"
        stack["language"] = "csharp"
        version = m.group(1) if m.group(1) else "9"
        stack["features"].append(f"dotnet-{version}")
    elif re.search(r"spring\s*boot|java", desc):
        stack["framework"] = "springboot"
        stack["language"] = "java"
    elif re.search(r"node|express", desc):
        stack["framework"] = "node"
        stack["language"] = "javascript"
    elif re.search(r"python|flask|django|fastapi", desc):
        stack["framework"] = "python"
        stack["language"] = "python"

    # Test frameworks
    for kw, feat in [("xunit", "xunit"), ("playwright", "playwright"),
                     ("restsharp", "restsharp"), ("pytest", "pytest"),
                     ("selenium", "selenium"), ("cypress", "cypress")]:
        if kw in desc:
            stack["features"].append(feat)

    # Data features
    if re.search(r"excel|csv", desc):
        stack["features"].append("file-data")
    if re.search(r"sql|database", desc):
        stack["features"].append("database")
    if "standalone" in desc:
        stack["features"].append("standalone")

    return stack


def detect_repo_type(name: str, description: str) -> str:
    """Classify repo as frontend/backend/automation/generic."""
    n = name.lower()
    d = description.lower()

    if re.search(r"ui|frontend|web|app", n) or re.search(r"frontend|ui|angular|react|vue", d):
        return "frontend"
    if re.search(r"backend|api|server|service", n) or re.search(r"backend|api|asp\.net|spring|express", d):
        return "backend"
    if re.search(r"test|automation|qa|e2e", n) or re.search(r"test|automation|playwright|selenium|xunit|pytest", d):
        return "automation"
    return "generic"


def format_parsed_prompt(parsed: dict) -> None:
    """Print the parsed configuration to console."""
    print()
    print("  Parsed Configuration:")
    print("  ---------------------")
    print(f"  Project Name : {parsed['project_name']}")
    print(f"  Repositories : {len(parsed['repositories'])}")
    print()

    for repo in parsed["repositories"]:
        rtype = repo["type"].upper()
        ts = repo["tech_stack"]
        print(f"    [{rtype}] {repo['name']}")
        print(f"      Tech      : {ts['framework']} / {ts['language']}")
        print(f"      Features  : {', '.join(ts['features'])}")
        print(f"      Template  : {repo['name']}")
        print()

    opts = parsed["options"]
    print("  Options:")
    print(f"    README     : {opts['include_readme']}")
    print(f"    .gitignore : {opts['include_gitignore']}")
    print(f"    Pipeline   : {opts['include_pipeline']}")
    print()
