"""Unit tests for the scaffolder module."""

import os
import sys
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.scaffolder import invoke_scaffolding, new_minimal_scaffold


class TestMinimalScaffold:
    def test_creates_readme(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            new_minimal_scaffold(tmpdir, "test-repo")
            assert os.path.isfile(os.path.join(tmpdir, "README.md"))

    def test_creates_gitignore(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            new_minimal_scaffold(tmpdir, "test-repo")
            assert os.path.isfile(os.path.join(tmpdir, ".gitignore"))

    def test_readme_contains_repo_name(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            new_minimal_scaffold(tmpdir, "my-cool-repo")
            with open(os.path.join(tmpdir, "README.md")) as f:
                content = f.read()
            assert "my-cool-repo" in content


class TestInvokeScaffolding:
    def test_fallback_to_minimal(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            target = os.path.join(tmpdir, "output")
            os.makedirs(target)
            invoke_scaffolding("nonexistent-template", target, tmpdir)
            assert os.path.isfile(os.path.join(target, "README.md"))

    def test_copies_template(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a fake template
            tpl_dir = os.path.join(tmpdir, "templates", "my-tpl")
            os.makedirs(tpl_dir)
            with open(os.path.join(tpl_dir, "index.html"), "w") as f:
                f.write("<html></html>")

            target = os.path.join(tmpdir, "output")
            os.makedirs(target)
            invoke_scaffolding("my-tpl", target, os.path.join(tmpdir, "templates"))
            assert os.path.isfile(os.path.join(target, "index.html"))
