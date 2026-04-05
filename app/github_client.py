"""
GitHub API client.

Encapsulates all HTTP communication with the GitHub REST API v3.
Uses httpx for async requests and provides clean, typed methods
for each supported GitHub action.
"""

from __future__ import annotations

from typing import Any

import httpx

from app.config import Settings


class GitHubClientError(Exception):
    """Raised when the GitHub API returns an error."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"GitHub API error ({status_code}): {message}")


class GitHubClient:
    """Async wrapper around the GitHub REST API."""

    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.github_api_base_url.rstrip("/")
        self._headers = {
            "Authorization": f"Bearer {settings.github_token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    # ── Internal helpers ─────────────────────────────────────────────────

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """
        Send an authenticated request to the GitHub API.

        Raises GitHubClientError on non-2xx responses with the
        error message returned by GitHub.
        """
        url = f"{self._base_url}{path}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method,
                url,
                headers=self._headers,
                json=json,
                params=params,
            )

        if response.status_code >= 400:
            # Try to extract GitHub's error message
            try:
                error_body = response.json()
                message = error_body.get("message", response.text)
            except Exception:
                message = response.text
            raise GitHubClientError(response.status_code, message)

        # 204 No Content
        if response.status_code == 204:
            return None

        return response.json()

    # ── Public API actions ───────────────────────────────────────────────

    async def get_authenticated_user(self) -> dict[str, Any]:
        """Fetch the authenticated user's profile (token validation)."""
        return await self._request("GET", "/user")

    async def list_repositories(
        self,
        username: str | None = None,
        *,
        page: int = 1,
        per_page: int = 30,
        sort: str = "updated",
    ) -> list[dict[str, Any]]:
        """
        List repositories for a user.

        If *username* is ``None``, returns repos of the authenticated user.
        """
        params = {"page": page, "per_page": per_page, "sort": sort}

        if username:
            path = f"/users/{username}/repos"
        else:
            path = "/user/repos"
            params["affiliation"] = "owner"

        return await self._request("GET", path, params=params)

    async def create_issue(
        self,
        owner: str,
        repo: str,
        *,
        title: str,
        body: str | None = None,
        labels: list[str] | None = None,
        assignees: list[str] | None = None,
    ) -> dict[str, Any]:
        """Create a new issue in *owner/repo*."""
        payload: dict[str, Any] = {"title": title}
        if body is not None:
            payload["body"] = body
        if labels:
            payload["labels"] = labels
        if assignees:
            payload["assignees"] = assignees

        return await self._request(
            "POST", f"/repos/{owner}/{repo}/issues", json=payload
        )

    async def list_issues(
        self,
        owner: str,
        repo: str,
        *,
        state: str = "open",
        page: int = 1,
        per_page: int = 30,
    ) -> list[dict[str, Any]]:
        """List issues for *owner/repo*."""
        params = {"state": state, "page": page, "per_page": per_page}
        return await self._request(
            "GET", f"/repos/{owner}/{repo}/issues", params=params
        )

    async def list_commits(
        self,
        owner: str,
        repo: str,
        *,
        sha: str | None = None,
        page: int = 1,
        per_page: int = 30,
    ) -> list[dict[str, Any]]:
        """List commits for *owner/repo*."""
        params: dict[str, Any] = {"page": page, "per_page": per_page}
        if sha:
            params["sha"] = sha
        return await self._request(
            "GET", f"/repos/{owner}/{repo}/commits", params=params
        )

    async def create_pull_request(
        self,
        owner: str,
        repo: str,
        *,
        title: str,
        head: str,
        base: str,
        body: str | None = None,
    ) -> dict[str, Any]:
        """Create a pull request in *owner/repo*."""
        payload: dict[str, Any] = {
            "title": title,
            "head": head,
            "base": base,
        }
        if body is not None:
            payload["body"] = body

        return await self._request(
            "POST", f"/repos/{owner}/{repo}/pulls", json=payload
        )
