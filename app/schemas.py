"""
Pydantic models for request / response validation.

Each model maps to a specific API action so that FastAPI can
auto-generate documentation and validate payloads automatically.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ─── Repository ──────────────────────────────────────────────────────────────

class RepositoryOut(BaseModel):
    """Slim representation of a GitHub repository."""

    id: int
    name: str
    full_name: str
    description: Optional[str] = None
    html_url: str
    language: Optional[str] = None
    stargazers_count: int = 0
    forks_count: int = 0
    open_issues_count: int = 0
    private: bool
    created_at: datetime
    updated_at: datetime


# ─── Issue ───────────────────────────────────────────────────────────────────

class CreateIssueRequest(BaseModel):
    """Payload required to create a GitHub issue."""

    owner: str = Field(..., description="Repository owner (user or org)")
    repo: str = Field(..., description="Repository name")
    title: str = Field(..., min_length=1, description="Issue title")
    body: Optional[str] = Field(None, description="Issue body (Markdown)")
    labels: list[str] = Field(default_factory=list, description="Labels to attach")
    assignees: list[str] = Field(default_factory=list, description="GitHub usernames to assign")


class IssueOut(BaseModel):
    """Slim representation of a GitHub issue."""

    id: int
    number: int
    title: str
    body: Optional[str] = None
    state: str
    html_url: str
    labels: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    user: str


# ─── Commit ──────────────────────────────────────────────────────────────────

class CommitOut(BaseModel):
    """Slim representation of a GitHub commit."""

    sha: str
    message: str
    author_name: str
    author_email: str
    date: datetime
    html_url: str


# ─── Pull Request ────────────────────────────────────────────────────────────

class CreatePullRequestRequest(BaseModel):
    """Payload required to create a GitHub pull request."""

    owner: str = Field(..., description="Repository owner (user or org)")
    repo: str = Field(..., description="Repository name")
    title: str = Field(..., min_length=1, description="PR title")
    head: str = Field(..., description="Branch containing changes")
    base: str = Field(..., description="Branch to merge into")
    body: Optional[str] = Field(None, description="PR description (Markdown)")


class PullRequestOut(BaseModel):
    """Slim representation of a GitHub pull request."""

    id: int
    number: int
    title: str
    body: Optional[str] = None
    state: str
    html_url: str
    head_ref: str
    base_ref: str
    created_at: datetime
    updated_at: datetime
    user: str


# ─── Generic ─────────────────────────────────────────────────────────────────

class ErrorResponse(BaseModel):
    """Standard error envelope."""

    detail: str
