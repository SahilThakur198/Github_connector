"""
Unit tests for the GitHub Cloud Connector API routes.

Uses FastAPI's TestClient with mocked GitHub API responses
so tests run without a real token or network access.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# ── Fixtures ─────────────────────────────────────────────────────────────────

MOCK_USER = {"login": "testuser", "id": 1}

MOCK_REPO = {
    "id": 123,
    "name": "test-repo",
    "full_name": "testuser/test-repo",
    "description": "A test repo",
    "html_url": "https://github.com/testuser/test-repo",
    "language": "Python",
    "stargazers_count": 42,
    "forks_count": 5,
    "open_issues_count": 3,
    "private": False,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-06-01T00:00:00Z",
}

MOCK_ISSUE = {
    "id": 456,
    "number": 1,
    "title": "Test issue",
    "body": "Issue body",
    "state": "open",
    "html_url": "https://github.com/testuser/test-repo/issues/1",
    "labels": [{"name": "bug"}],
    "created_at": "2024-06-01T00:00:00Z",
    "updated_at": "2024-06-01T00:00:00Z",
    "user": {"login": "testuser"},
}

MOCK_COMMIT = {
    "sha": "abc123def456",
    "commit": {
        "message": "Initial commit",
        "author": {
            "name": "Test User",
            "email": "test@example.com",
            "date": "2024-06-01T00:00:00Z",
        },
    },
    "html_url": "https://github.com/testuser/test-repo/commit/abc123def456",
}

MOCK_PR = {
    "id": 789,
    "number": 10,
    "title": "Add feature",
    "body": "PR body",
    "state": "open",
    "html_url": "https://github.com/testuser/test-repo/pull/10",
    "head": {"ref": "feature-branch"},
    "base": {"ref": "main"},
    "created_at": "2024-06-01T00:00:00Z",
    "updated_at": "2024-06-01T00:00:00Z",
    "user": {"login": "testuser"},
}


# ── Helper ───────────────────────────────────────────────────────────────────

def _patch_client(method_name: str, return_value):
    """Patch a GitHubClient method to return a mock value."""
    return patch(
        f"app.routes.GitHubClient.{method_name}",
        new_callable=AsyncMock,
        return_value=return_value,
    )


# ── Tests ────────────────────────────────────────────────────────────────────

class TestRootEndpoint:
    def test_root_returns_welcome(self):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data


class TestHealthEndpoint:
    def test_health_check_success(self):
        with _patch_client("get_authenticated_user", MOCK_USER):
            response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["github_user"] == "testuser"


class TestReposEndpoint:
    def test_list_repos_success(self):
        with _patch_client("list_repositories", [MOCK_REPO]):
            response = client.get("/api/repos?username=testuser")
        assert response.status_code == 200
        repos = response.json()
        assert len(repos) == 1
        assert repos[0]["name"] == "test-repo"
        assert repos[0]["stargazers_count"] == 42

    def test_list_repos_empty(self):
        with _patch_client("list_repositories", []):
            response = client.get("/api/repos?username=nobody")
        assert response.status_code == 200
        assert response.json() == []


class TestIssuesEndpoint:
    def test_create_issue_success(self):
        with _patch_client("create_issue", MOCK_ISSUE):
            response = client.post(
                "/api/create-issue",
                json={
                    "owner": "testuser",
                    "repo": "test-repo",
                    "title": "Test issue",
                    "body": "Issue body",
                    "labels": ["bug"],
                },
            )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test issue"
        assert data["number"] == 1
        assert "bug" in data["labels"]

    def test_create_issue_missing_title(self):
        """Title is required — FastAPI should return 422."""
        response = client.post(
            "/api/create-issue",
            json={"owner": "testuser", "repo": "test-repo"},
        )
        assert response.status_code == 422

    def test_list_issues_success(self):
        with _patch_client("list_issues", [MOCK_ISSUE]):
            response = client.get(
                "/api/list-issues?owner=testuser&repo=test-repo"
            )
        assert response.status_code == 200
        issues = response.json()
        assert len(issues) == 1
        assert issues[0]["state"] == "open"

    def test_list_issues_missing_params(self):
        """owner and repo are required."""
        response = client.get("/api/list-issues")
        assert response.status_code == 422


class TestCommitsEndpoint:
    def test_list_commits_success(self):
        with _patch_client("list_commits", [MOCK_COMMIT]):
            response = client.get(
                "/api/commits?owner=testuser&repo=test-repo"
            )
        assert response.status_code == 200
        commits = response.json()
        assert len(commits) == 1
        assert commits[0]["sha"] == "abc123def456"
        assert commits[0]["author_name"] == "Test User"


class TestPullRequestEndpoint:
    def test_create_pr_success(self):
        with _patch_client("create_pull_request", MOCK_PR):
            response = client.post(
                "/api/create-pull-request",
                json={
                    "owner": "testuser",
                    "repo": "test-repo",
                    "title": "Add feature",
                    "head": "feature-branch",
                    "base": "main",
                    "body": "PR body",
                },
            )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Add feature"
        assert data["head_ref"] == "feature-branch"
        assert data["base_ref"] == "main"

    def test_create_pr_missing_fields(self):
        """head and base are required."""
        response = client.post(
            "/api/create-pull-request",
            json={"owner": "testuser", "repo": "test-repo", "title": "X"},
        )
        assert response.status_code == 422
