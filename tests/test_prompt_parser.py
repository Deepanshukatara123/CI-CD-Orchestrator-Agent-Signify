"""Unit tests for the prompt parser module."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.prompt_parser import parse_devops_prompt, detect_tech_stack, detect_repo_type


class TestParseDevOpsPrompt:
    def test_extracts_project_name(self):
        result = parse_devops_prompt("@devops Create a project called MyShop. Set up: 1. my-ui - React")
        assert result["project_name"] == "MyShop"

    def test_default_project_name(self):
        result = parse_devops_prompt("@devops Set up: 1. my-ui - React")
        assert result["project_name"] == "MyProject"

    def test_extracts_single_repo(self):
        result = parse_devops_prompt("@devops Create a project called X. Set up: 1. my-repo - Angular 19 frontend")
        assert len(result["repositories"]) == 1
        assert result["repositories"][0]["name"] == "my-repo"

    def test_extracts_multiple_repos_inline(self):
        prompt = "@devops Create a project called X. Set up: 1. ui - Angular 19 2. api - .NET 9 API 3. tests - xUnit + Playwright"
        result = parse_devops_prompt(prompt)
        assert len(result["repositories"]) == 3
        assert result["repositories"][0]["name"] == "ui"
        assert result["repositories"][1]["name"] == "api"
        assert result["repositories"][2]["name"] == "tests"

    def test_extracts_multiple_repos_multiline(self):
        prompt = """@devops Create a project called X. Set up:
1. ui - Angular 19
2. api - .NET 9 API
3. tests - xUnit + Playwright"""
        result = parse_devops_prompt(prompt)
        assert len(result["repositories"]) == 3

    def test_detects_readme_option(self):
        result = parse_devops_prompt("@devops Create a project called X. 1. my-repo - React. Include README files.")
        assert result["options"]["include_readme"] is True

    def test_detects_gitignore_option(self):
        result = parse_devops_prompt("@devops Create a project called X. 1. my-repo - React. Include .gitignore.")
        assert result["options"]["include_gitignore"] is True

    def test_detects_skip_pipeline(self):
        result = parse_devops_prompt("@devops Create a project called X. 1. my-repo - React. No pipeline.")
        assert result["options"]["include_pipeline"] is False

    def test_pipeline_enabled_by_default(self):
        result = parse_devops_prompt("@devops Create a project called X. 1. my-repo - React")
        assert result["options"]["include_pipeline"] is True


class TestDetectTechStack:
    def test_angular(self):
        stack = detect_tech_stack("Angular 19 frontend")
        assert stack["framework"] == "angular"
        assert stack["language"] == "typescript"
        assert "angular-19" in stack["features"]

    def test_dotnet(self):
        stack = detect_tech_stack(".NET 9 ASP.NET Core API")
        assert stack["framework"] == "dotnet"
        assert stack["language"] == "csharp"

    def test_react(self):
        stack = detect_tech_stack("React frontend")
        assert stack["framework"] == "react"

    def test_xunit_playwright(self):
        stack = detect_tech_stack("xUnit + Playwright test suite")
        assert "xunit" in stack["features"]
        assert "playwright" in stack["features"]

    def test_unknown(self):
        stack = detect_tech_stack("some unknown tech")
        assert stack["framework"] == "unknown"


class TestDetectRepoType:
    def test_frontend_by_name(self):
        assert detect_repo_type("my-ui", "stuff") == "frontend"

    def test_backend_by_name(self):
        assert detect_repo_type("my-api", "stuff") == "backend"

    def test_automation_by_name(self):
        assert detect_repo_type("my-tests", "stuff") == "automation"

    def test_frontend_by_desc(self):
        assert detect_repo_type("repo", "Angular frontend") == "frontend"

    def test_backend_by_desc(self):
        assert detect_repo_type("repo", "ASP.NET API") == "backend"

    def test_automation_by_desc(self):
        assert detect_repo_type("repo", "Playwright automation") == "automation"

    def test_generic_fallback(self):
        assert detect_repo_type("repo", "some description") == "generic"
