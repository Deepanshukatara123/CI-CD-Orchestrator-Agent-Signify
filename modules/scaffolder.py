"""
scaffolder.py
Copies template files into repo directories based on parsed prompt config.
"""

import os
import shutil


def invoke_scaffolding(template_name: str, target_dir: str, templates_root: str) -> None:
    """Copy a matching template into target_dir, or create a minimal scaffold."""
    template_path = os.path.join(templates_root, template_name)

    if not os.path.isdir(template_path):
        print(f"  [!!] Template '{template_name}' not found at {template_path}")
        print("  [..] Creating minimal scaffold instead")
        new_minimal_scaffold(target_dir, template_name)
        return

    # Copy all template contents into target dir
    for item in os.listdir(template_path):
        src = os.path.join(template_path, item)
        dst = os.path.join(target_dir, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)

    print(f"  [OK] Scaffolded '{template_name}' from template")


def new_minimal_scaffold(target_dir: str, repo_name: str) -> None:
    """Create a minimal README and .gitignore for unknown templates."""
    readme = f"""# {repo_name}

Project scaffold created by DevOps Agent.

## Getting Started

Add your project files here.
"""
    with open(os.path.join(target_dir, "README.md"), "w") as f:
        f.write(readme)

    gitignore = """# IDE
.idea/
.vscode/
*.suo
*.user

# OS
.DS_Store
Thumbs.db

# Build
bin/
obj/
dist/
node_modules/
"""
    with open(os.path.join(target_dir, ".gitignore"), "w") as f:
        f.write(gitignore)

    print(f"  [OK] Created minimal scaffold for '{repo_name}'")
