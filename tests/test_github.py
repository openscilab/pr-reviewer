
import json
import pytest
import reviewer.github as github
from reviewer.github import GitHubClient
from reviewer.utils import ReviewerError


def test_client_initialization():
    client = GitHubClient("token", "owner/repository")

    assert client.token == "token"
    assert client.owner == "owner"
    assert client.repo == "repository"
    assert client.api_base == "https://api.github.com/repos/owner/repository"


def test_missing_token():
    with pytest.raises(ReviewerError, match="Missing GitHub token"):
        GitHubClient("", "owner/repository")


@pytest.mark.parametrize("repo", ["invalid", "", "owner"])
def test_invalid_repository(repo):
    with pytest.raises(ReviewerError, match="Invalid repository"):
        GitHubClient("token", repo)


def test_repository_with_multiple_slashes():
    client = GitHubClient("token", "owner/repo/name")

    assert client.owner == "owner"
    assert client.repo == "repo/name"


def test_headers():
    client = GitHubClient("token", "owner/repo")
    headers = client._headers()

    assert headers["Authorization"] == "Bearer token"
    assert headers["Accept"] == "application/vnd.github+json"
    assert headers["X-GitHub-Api-Version"] == "2022-11-28"
    assert headers["User-Agent"] == "pr-reviewer/0.1"


def test_custom_accept_header():
    client = GitHubClient("token", "owner/repo")

    headers = client._headers("application/vnd.github.v3.diff")

    assert headers["Accept"] == "application/vnd.github.v3.diff"


def test_get_pr(monkeypatch):
    captured = {}

    def mock_http(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return 200, '{"number": 10}'

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    result = client.get_pr(10)

    assert result == {"number": 10}
    assert captured["url"].endswith("/pulls/10")
    assert captured["headers"]["Authorization"] == "Bearer token"


def test_get_pr_diff(monkeypatch):
    captured = {}

    def mock_http(url, **kwargs):
        captured.update(kwargs)
        return 200, "diff content"

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    result = client.get_pr_diff(10)

    assert result == "diff content"
    assert captured["headers"]["Accept"] == "application/vnd.github.v3.diff"


def test_react_comment(monkeypatch):
    captured = {}

    def mock_http(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return 201, '{"id": 999}'

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    reaction_id = client.react_comment(123)

    assert reaction_id == 999
    assert captured["url"].endswith("/issues/comments/123/reactions")
    assert captured["method"] == "POST"
    assert json.loads(captured["body"]) == {"content": "eyes"}


def test_react_comment_without_id_in_response(monkeypatch):
    monkeypatch.setattr(github, "http_request", lambda *a, **k: (201, "{}"))

    client = GitHubClient("token", "owner/repo")

    assert client.react_comment(123) is None


def test_react_comment_custom_reaction(monkeypatch):
    captured = {}

    def mock_http(url, **kwargs):
        captured.update(kwargs)
        return 200, "{}"

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    client.react_comment(123, "rocket")

    assert json.loads(captured["body"]) == {"content": "rocket"}


def test_react_comment_warns_on_error(monkeypatch, capsys):
    def mock_http(*args, **kwargs):
        raise ReviewerError("API error")

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")

    assert client.react_comment(123) is None
    assert "Warning: failed to add eyes reaction to comment #123: API error" in capsys.readouterr().err


def test_react_comment_warns_on_unexpected_error(monkeypatch, capsys):
    def mock_http(*args, **kwargs):
        raise ValueError("Unexpected")

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")

    client.react_comment(123, "rocket")

    assert "Warning: failed to add rocket reaction to comment #123: Unexpected" in capsys.readouterr().err


def test_react_comment_without_comment_id(monkeypatch):
    def mock_http(*args, **kwargs):
        pytest.fail("HTTP request should not be called")

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")

    assert client.react_comment(0) is None


def test_delete_reaction(monkeypatch):
    captured = {}

    def mock_http(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return 204, ""

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    client.delete_reaction(123, 999)

    assert captured["url"].endswith("/issues/comments/123/reactions/999")
    assert captured["method"] == "DELETE"


def test_delete_reaction_warns_on_error(monkeypatch, capsys):
    def mock_http(*args, **kwargs):
        raise ReviewerError("API error")

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    client.delete_reaction(123, 999)

    assert "Warning: failed to remove reaction #999 from comment #123: API error" in capsys.readouterr().err


@pytest.mark.parametrize("comment_id,reaction_id", [(0, 999), (123, 0), (123, None)])
def test_delete_reaction_skips_missing_ids(monkeypatch, comment_id, reaction_id):
    def mock_http(*args, **kwargs):
        pytest.fail("HTTP request should not be called")

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    client.delete_reaction(comment_id, reaction_id)


def test_post_review(monkeypatch):
    captured = {}

    def mock_http(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return 200, "{}"

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    client.post_review(10, "sha123", "Review body", "APPROVE")

    assert captured["url"].endswith("/pulls/10/reviews")
    assert captured["method"] == "POST"
    assert json.loads(captured["body"]) == {
        "commit_id": "sha123",
        "body": "Review body",
        "event": "APPROVE",
    }


def test_post_comment(monkeypatch):
    captured = {}

    def mock_http(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return 200, "{}"

    monkeypatch.setattr(github, "http_request", mock_http)

    client = GitHubClient("token", "owner/repo")
    client.post_comment(10, "Hello")

    assert captured["url"].endswith("/issues/10/comments")
    assert captured["method"] == "POST"
    assert json.loads(captured["body"]) == {"body": "Hello"}
