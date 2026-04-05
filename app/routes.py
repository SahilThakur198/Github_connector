"""
API route definitions for the GitHub Cloud Connector.

Each route delegates to the GitHubClient and transforms the raw
GitHub API response into our lean Pydantic schemas.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from app.config import Settings, get_settings
from app.github_client import GitHubClient, GitHubClientError
from app.schemas import (
    CommitOut,
    CreateIssueRequest,
    CreatePullRequestRequest,
    ErrorResponse,
    IssueOut,
    PullRequestOut,
    RepositoryOut,
)

router = APIRouter()


# ── Dependency ───────────────────────────────────────────────────────────────

def _get_client(settings: Settings = Depends(get_settings)) -> GitHubClient:
    """FastAPI dependency that provides a configured GitHubClient."""
    return GitHubClient(settings)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _parse_labels(issue: dict) -> list[str]:
    """Extract label names from a raw GitHub issue dict."""
    return [lbl["name"] if isinstance(lbl, dict) else str(lbl) for lbl in issue.get("labels", [])]


def _to_issue(issue: dict) -> IssueOut:
    """Map a raw GitHub issue dict to our IssueOut schema."""
    return IssueOut(
        id=issue["id"],
        number=issue["number"],
        title=issue["title"],
        body=issue.get("body"),
        state=issue["state"],
        html_url=issue["html_url"],
        labels=_parse_labels(issue),
        created_at=issue["created_at"],
        updated_at=issue["updated_at"],
        user=issue["user"]["login"],
    )


# ── Health Check ─────────────────────────────────────────────────────────────

@router.get(
    "/health",
    summary="Health Check",
    description="Verify the connector is running and the GitHub token is valid.",
    tags=["System"],
)
async def health_check(client: GitHubClient = Depends(_get_client)):
    """
    Returns the authenticated GitHub username to confirm
    that the token is valid and the service is healthy.
    """
    try:
        user = await client.get_authenticated_user()
        return {
            "status": "healthy",
            "github_user": user["login"],
            "message": "GitHub Cloud Connector is running.",
        }
    except GitHubClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


# ── Repositories ─────────────────────────────────────────────────────────────

@router.get(
    "/repos",
    response_model=list[RepositoryOut],
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
    summary="List Repositories",
    description="Fetch repositories for a given user. Omit `username` to list your own.",
    tags=["Repositories"],
)
async def list_repos(
    username: str | None = Query(None, description="GitHub username (omit for authenticated user)"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(30, ge=1, le=100, description="Results per page"),
    sort: str = Query("updated", description="Sort field: created, updated, pushed, full_name"),
    client: GitHubClient = Depends(_get_client),
):
    """Return a paginated list of repositories."""
    try:
        repos = await client.list_repositories(
            username, page=page, per_page=per_page, sort=sort
        )
        return [
            RepositoryOut(
                id=r["id"],
                name=r["name"],
                full_name=r["full_name"],
                description=r.get("description"),
                html_url=r["html_url"],
                language=r.get("language"),
                stargazers_count=r.get("stargazers_count", 0),
                forks_count=r.get("forks_count", 0),
                open_issues_count=r.get("open_issues_count", 0),
                private=r["private"],
                created_at=r["created_at"],
                updated_at=r["updated_at"],
            )
            for r in repos
        ]
    except GitHubClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


# ── Issues ───────────────────────────────────────────────────────────────────

@router.post(
    "/create-issue",
    response_model=IssueOut,
    status_code=201,
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
    summary="Create Issue",
    description="Create a new issue in a specified repository.",
    tags=["Issues"],
)
async def create_issue(
    payload: CreateIssueRequest,
    client: GitHubClient = Depends(_get_client),
):
    """Create a GitHub issue and return the created issue."""
    try:
        issue = await client.create_issue(
            owner=payload.owner,
            repo=payload.repo,
            title=payload.title,
            body=payload.body,
            labels=payload.labels,
            assignees=payload.assignees,
        )
        return _to_issue(issue)
    except GitHubClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


@router.get(
    "/list-issues",
    response_model=list[IssueOut],
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
    summary="List Issues",
    description="List issues for a specific repository.",
    tags=["Issues"],
)
async def list_issues(
    owner: str = Query(..., description="Repository owner"),
    repo: str = Query(..., description="Repository name"),
    state: str = Query("open", description="Filter by state: open, closed, all"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(30, ge=1, le=100, description="Results per page"),
    client: GitHubClient = Depends(_get_client),
):
    """Return issues for the given repository."""
    try:
        issues = await client.list_issues(
            owner, repo, state=state, page=page, per_page=per_page
        )
        return [_to_issue(i) for i in issues]
    except GitHubClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


# ── Commits ──────────────────────────────────────────────────────────────────

@router.get(
    "/commits",
    response_model=list[CommitOut],
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
    summary="List Commits",
    description="Fetch commits from a specific repository.",
    tags=["Commits"],
)
async def list_commits(
    owner: str = Query(..., description="Repository owner"),
    repo: str = Query(..., description="Repository name"),
    sha: str | None = Query(None, description="Branch name or commit SHA to list from"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(30, ge=1, le=100, description="Results per page"),
    client: GitHubClient = Depends(_get_client),
):
    """Return a paginated list of commits for the given repository."""
    try:
        commits = await client.list_commits(
            owner, repo, sha=sha, page=page, per_page=per_page
        )
        return [
            CommitOut(
                sha=c["sha"],
                message=c["commit"]["message"],
                author_name=c["commit"]["author"]["name"],
                author_email=c["commit"]["author"]["email"],
                date=c["commit"]["author"]["date"],
                html_url=c["html_url"],
            )
            for c in commits
        ]
    except GitHubClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


# ── Pull Requests (Bonus) ───────────────────────────────────────────────────

@router.post(
    "/create-pull-request",
    response_model=PullRequestOut,
    status_code=201,
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
    summary="Create Pull Request",
    description="Create a new pull request in a specified repository.",
    tags=["Pull Requests"],
)
async def create_pull_request(
    payload: CreatePullRequestRequest,
    client: GitHubClient = Depends(_get_client),
):
    """Create a GitHub pull request and return it."""
    try:
        pr = await client.create_pull_request(
            owner=payload.owner,
            repo=payload.repo,
            title=payload.title,
            head=payload.head,
            base=payload.base,
            body=payload.body,
        )
        return PullRequestOut(
            id=pr["id"],
            number=pr["number"],
            title=pr["title"],
            body=pr.get("body"),
            state=pr["state"],
            html_url=pr["html_url"],
            head_ref=pr["head"]["ref"],
            base_ref=pr["base"]["ref"],
            created_at=pr["created_at"],
            updated_at=pr["updated_at"],
            user=pr["user"]["login"],
        )
    except GitHubClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)
