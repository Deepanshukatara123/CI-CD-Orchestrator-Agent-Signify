#!/usr/bin/env python3
"""
DevOps Agent - Prompt-driven Azure DevOps project scaffolding.

Usage:
    python agent.py --prompt "@devops Create a new project called LuminaShop. ..." \
                    --organization "https://dev.azure.com/myorg" \
                    --project "MyProject"

    python agent.py --prompt "..." --organization "..." --project "..." --dry-run
"""

import argparse
import os
import sys
import tempfile
from datetime import datetime

from modules.prompt_parser import parse_devops_prompt, format_parsed_prompt
from modules.ado_manager import (
    assert_ado_prerequisites,
    new_ado_repository,
    push_repo_content,
    new_ado_pipeline,
)
from modules.scaffolder import invoke_scaffolding


def main():
    parser = argparse.ArgumentParser(
        description="DevOps Agent - Prompt-driven Azure DevOps project scaffolding"
    )
    parser.add_argument(
        "--prompt", "-p", required=True,
        help="Natural language prompt describing the project to create"
    )
    parser.add_argument(
        "--organization", "-o", required=True,
        help="Azure DevOps organization URL (e.g., https://dev.azure.com/myorg)"
    )
    parser.add_argument(
        "--project", "-P", required=True,
        help="Azure DevOps project name"
    )
    parser.add_argument(
        "--branch", "-b", default="main",
        help="Branch name to push code to (default: main)"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Parse the prompt and show the plan without executing anything"
    )
    args = parser.parse_args()

    agent_root = os.path.dirname(os.path.abspath(__file__))
    templates_dir = os.path.join(agent_root, "templates")

    # ===================================================================
    # PHASE 1: Parse Prompt
    # ===================================================================
    print()
    print("=" * 60)
    print("  DEVOPS AGENT")
    print("  Prompt-Driven Azure DevOps Project Scaffolding")
    print("=" * 60)

    print()
    print("  [STEP 1/5] Parsing prompt...")

    config = parse_devops_prompt(args.prompt)

    if not config["repositories"]:
        print("  [!!] No repositories found in prompt. Check your input.")
        print()
        print("  Expected format:")
        print("    1. repo-name - tech stack description")
        print("    2. repo-name - tech stack description")
        sys.exit(1)

    format_parsed_prompt(config)

    # ===================================================================
    # PHASE 2: Validate Prerequisites
    # ===================================================================
    if not args.dry_run:
        print("  [STEP 2/5] Validating prerequisites...")
        assert_ado_prerequisites(args.organization, args.project)
    else:
        print("  [STEP 2/5] DRY RUN - Skipping prerequisite check")

    # ===================================================================
    # PHASE 3: Create Repos + Scaffold + Push
    # ===================================================================
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    work_dir = os.path.join(
        tempfile.gettempdir(),
        f"{config['project_name']}-scaffold-{timestamp}"
    )
    os.makedirs(work_dir, exist_ok=True)

    print()
    print("  [STEP 3/5] Creating repositories and scaffolding...")

    created_repos = []

    for repo in config["repositories"]:
        print()
        print(f"  --- {repo['name']} ---")

        if args.dry_run:
            print(f"  [DRY] Would create repo: {repo['name']}")
            print(f"  [DRY] Would scaffold from template: {repo['name']}")
            print("  [DRY] Would commit and push to ADO")
            continue

        # Create ADO repo
        ado_repo = new_ado_repository(
            repo["name"], args.organization, args.project
        )
        clone_url = ado_repo.get("remoteUrl", "")

        # Scaffold locally
        repo_dir = os.path.join(work_dir, repo["name"])
        os.makedirs(repo_dir, exist_ok=True)

        invoke_scaffolding(repo["name"], repo_dir, templates_dir)

        # Commit and push
        commit_msg = f"chore: initial scaffolding for {repo['name']} by DevOps Agent"
        push_repo_content(repo_dir, clone_url, commit_msg, args.branch)

        created_repos.append({
            "name": repo["name"],
            "url": f"{args.organization}/{args.project}/_git/{repo['name']}",
            "clone_url": clone_url,
        })

    # ===================================================================
    # PHASE 4: Create Pipelines
    # ===================================================================
    print()
    print("  [STEP 4/5] Creating Azure Pipelines...")

    if config["options"]["include_pipeline"] and not args.dry_run:
        for repo in config["repositories"]:
            pipeline_name = f"{config['project_name']}-{repo['name']}-CI"
            new_ado_pipeline(
                repo["name"], pipeline_name,
                args.organization, args.project,
                branch=args.branch
            )
    elif args.dry_run:
        for repo in config["repositories"]:
            print(f"  [DRY] Would create pipeline: {config['project_name']}-{repo['name']}-CI")
    else:
        print("  [..] Pipeline creation skipped per prompt options")

    # ===================================================================
    # PHASE 5: Summary
    # ===================================================================
    print()
    print("  [STEP 5/5] Summary")
    print()
    print("=" * 60)

    if args.dry_run:
        print("  DRY RUN COMPLETE - No changes were made")
    else:
        print(f"  {config['project_name']} - Setup Complete!")

    print("=" * 60)
    print()
    print(f"  Project    : {config['project_name']}")
    print(f"  Org        : {args.organization}")
    print(f"  ADO Project: {args.project}")
    print()
    print("  Repositories:")

    for repo in config["repositories"]:
        rtype = repo["type"].ljust(10)
        ts = repo["tech_stack"]
        tech = f"{ts['framework']}/{ts['language']}"
        print(f"    [{rtype}] {repo['name']} ({tech})")

    print()
    if not args.dry_run:
        print("  View repos at:")
        print(f"    {args.organization}/{args.project}/_git")
        print()
        print("  View pipelines at:")
        print(f"    {args.organization}/{args.project}/_build")

    print()
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()
