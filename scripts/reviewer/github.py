# -*- coding: utf-8 -*-
"""GitHub API client for pull request reviews and comments."""

from __future__ import annotations
import json
import sys
from typing import Any
from reviewer.utils import ReviewerError, http_request


class GitHubClient:
    """Provide methods for interacting with the GitHub API."""
    
    def __init__(self, token: str, repo: str) -> None:
        """
        Initialize the GitHub client.

        :param token: GitHub authentication token.
        :param repo: GitHub repository in owner/repository format.
        """
        if not token:
            raise ReviewerError("Missing GitHub token.")
        if "/" not in repo:
            raise ReviewerError(f"Invalid repository '{repo}'.")
        self.token = token
        self.owner, self.repo = repo.split("/", 1)
        self.api_base = f"https://api.github.com/repos/{self.owner}/{self.repo}"

    def _headers(self, accept: str = "application/vnd.github+json") -> dict[str, str]:
        """
        Build GitHub API request headers.

        :param accept: Expected response content type.
        """
        return {
            "Authorization": f"Bearer {self.token}",
            "Accept": accept,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "pr-reviewer/0.1",
        }

    def get_pr(self, pr_number: int) -> dict[str, Any]:
        """
        Retrieve pull request information.

        :param pr_number: Pull request number.
        """
        _, raw = http_request(
            f"{self.api_base}/pulls/{pr_number}",
            headers=self._headers(),
        )
        return json.loads(raw)

    def get_pr_diff(self, pr_number: int) -> str:
        """
        Retrieve the pull request diff.

        :param pr_number: Pull request number.
        """
        _, diff = http_request(
            f"{self.api_base}/pulls/{pr_number}",
            headers=self._headers(accept="application/vnd.github.v3.diff"),
        )
        return diff

    def react_comment(self, comment_id: int, reaction: str = "eyes") -> int | None:
        """
        Add a reaction to a pull request comment.

        :param comment_id: Comment identifier.
        :param reaction: Reaction content.
        """
        if not comment_id:
            return None

        try:
            _, raw = http_request(
                f"{self.api_base}/issues/comments/{comment_id}/reactions",
                method="POST",
                headers=self._headers(),
                body=json.dumps({"content": reaction}),
            )
            data = json.loads(raw) if raw else {}
            reaction_id = data.get("id")
            return int(reaction_id) if reaction_id is not None else None
        except Exception as exc:
            print(f"Warning: failed to add {reaction} reaction to comment #{comment_id}: {exc}", file=sys.stderr)
            return None

    def remove_reaction(self, comment_id: int, reaction_id: int | None) -> None:
        """
        Remove a reaction from a pull request comment.

        :param comment_id: Comment identifier.
        :param reaction_id: Reaction identifier.
        """
        if not comment_id or not reaction_id:
            return

        try:
            http_request(
                f"{self.api_base}/issues/comments/{comment_id}/reactions/{reaction_id}",
                method="DELETE",
                headers=self._headers(),
            )
        except Exception as exc:
            print(f"Warning: failed to remove reaction #{reaction_id} from comment #{comment_id}: {exc}", file=sys.stderr)


    def post_review(self, pr_number: int, commit_sha: str, body: str, event: str) -> None:
        """
        Submit a pull request review.

        :param pr_number: Pull request number.
        :param commit_sha: Commit SHA being reviewed.
        :param body: Review message.
        :param event: Review event type.
        """
        http_request(
            f"{self.api_base}/pulls/{pr_number}/reviews",
            method="POST",
            headers=self._headers(),
            body=json.dumps({"commit_id": commit_sha, "body": body, "event": event}),
        )

    def post_comment(self, issue_number: int, body: str) -> None:
        """
        Post a comment on a pull request.

        :param issue_number: Pull request issue number.
        :param body: Comment content.
        """
        http_request(
            f"{self.api_base}/issues/{issue_number}/comments",
            method="POST",
            headers=self._headers(),
            body=json.dumps({"body": body}),
        )
