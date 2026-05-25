"""
ado_manager.py
Handles all Azure DevOps operations: auth validation, repo creation, git push, pipelines.
"""

import json
import os
import platform
import shutil
import subprocess
import sys

# On Windows, az/git are .cmd/.exe wrappers that need shell=True
_SHELL = platform.system() == "Windows"


def _run(cmd: list[str], capture: bool = True, check: bool = False) -> subprocess.CompletedProcess:
    """Run a subprocess, suppressing stderr noise from az/git."""
    return subprocess.run(
        cmd,
        capture_output=capture,
        text=True,
        check=check,
        shell=_SHELL,
    )


def assert_ado_prerequisites(organization: str, project: str) -> None:
    """Validate that az CLI, git, devops extension, and auth are all ready."""
    print()
    print("  [STEP] Validating prerequisites...")

    # Azure CLI
    if shutil.which("az") is None:
        print("  [!!] Azure CLI (az) not found.", file=sys.stderr)
        raise SystemExit(1)
    print("  [OK] Azure CLI found")

    # Azure DevOps extension
    result = _run(["az", "extension", "list"])
    extensions = json.loads(result.stdout) if result.returncode == 0 else []
    if not any(ext.get("name") == "azure-devops" for ext in extensions):
        print("  [..] Installing azure-devops extension...")
        _run(["az", "extension", "add", "--name", "azure-devops", "--yes"])
    print("  [OK] Azure DevOps extension ready")

    # Git
    if shutil.which("git") is None:
        print("  [!!] Git not found.", file=sys.stderr)
        raise SystemExit(1)
    print("  [OK] Git found")

    # Auth check
    result = _run(["az", "account", "show"])
    if result.returncode != 0:
        print("  [!!] Not logged in. Run 'az login' first.", file=sys.stderr)
        raise SystemExit(1)
    account = json.loads(result.stdout)
    user = account.get("user", {}).get("name", "unknown")
    print(f"  [OK] Authenticated as {user}")

    # Configure defaults
    _run(["az", "devops", "configure", "--defaults",
          f"organization={organization}", f"project={project}"])
    print("  [OK] ADO defaults configured")


def new_ado_repository(repo_name: str, organization: str, project: str) -> dict:
    """Create a new ADO repo (or reuse if it already exists). Returns repo metadata."""
    # Check existing
    result = _run(["az", "repos", "show",
                   "--repository", repo_name,
                   "--org", organization,
                   "--project", project])
    if result.returncode == 0 and result.stdout.strip():
        try:
            existing = json.loads(result.stdout)
            print(f"  [..] Repo '{repo_name}' already exists - reusing")
            return existing
        except json.JSONDecodeError:
            pass

    # Create
    result = _run(["az", "repos", "create",
                   "--name", repo_name,
                   "--org", organization,
                   "--project", project])
    if result.returncode != 0 or not result.stdout.strip():
        err = result.stderr.strip() if result.stderr else "unknown error"
        print(f"  [!!] Failed to create repo '{repo_name}': {err}")
        raise SystemExit(1)

    repo = json.loads(result.stdout)
    print(f"  [OK] Created repo: {repo_name}")
    return repo


def push_repo_content(repo_dir: str, clone_url: str, commit_message: str,
                      branch: str = "main") -> None:
    """Init git, add all files, commit, and push to ADO remote."""
    orig_dir = os.getcwd()
    try:
        os.chdir(repo_dir)

        _run(["git", "init"])
        _run(["git", "remote", "add", "origin", clone_url])
        _run(["git", "add", "-A"])
        _run(["git", "commit", "-m", commit_message])
        _run(["git", "branch", "-M", branch])

        result = _run(["git", "push", "-u", "origin", branch])
        if result.returncode != 0:
            result = _run(["git", "push", "-u", "origin", branch, "--force"])

        if result.returncode == 0:
            print(f"  [OK] Pushed to {clone_url}")
        else:
            print(f"  [!!] Push failed (exit code {result.returncode})")
    finally:
        os.chdir(orig_dir)


def new_ado_pipeline(repo_name: str, pipeline_name: str,
                     organization: str, project: str,
                     yaml_path: str = "azure-pipelines.yml",
                     branch: str = "main") -> None:
    """Create an Azure Pipeline from a YAML file in the repo."""
    # Check existing
    result = _run(["az", "pipelines", "show",
                   "--name", pipeline_name,
                   "--org", organization,
                   "--project", project])
    if result.returncode == 0 and "does not exist" not in (result.stdout + result.stderr):
        print(f"  [..] Pipeline '{pipeline_name}' already exists - skipping")
        return

    result = _run(["az", "pipelines", "create",
                   "--name", pipeline_name,
                   "--repository", repo_name,
                   "--repository-type", "tfsgit",
                   "--branch", branch,
                   "--yml-path", yaml_path,
                   "--org", organization,
                   "--project", project,
                   "--skip-first-run", "true"])

    if result.returncode == 0:
        print(f"  [OK] Created pipeline: {pipeline_name}")
    else:
        print(f"  [!!] Failed to create pipeline: {pipeline_name}")
