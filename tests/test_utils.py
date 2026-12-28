
import pytest
import requests
from reviewer.utils import ReviewerError, http_request


def test_http_request_success(monkeypatch):
    def mock_request(**kwargs):
        class Response:
            status_code = 200
            content = b'{"ok": true}'

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)

    status, body = http_request("https://example.com")

    assert status == 200
    assert body == '{"ok": true}'


def test_http_request_default_arguments(monkeypatch):
    captured = {}

    def mock_request(**kwargs):
        captured.update(kwargs)

        class Response:
            status_code = 200
            content = b"OK"

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)

    http_request("https://example.com")

    assert captured["method"] == "GET"
    assert captured["headers"] == {}
    assert captured["timeout"] == 60
    assert captured["data"] is None


def test_http_request_string_body(monkeypatch):
    captured = {}

    def mock_request(**kwargs):
        captured.update(kwargs)

        class Response:
            status_code = 200
            content = b"OK"

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)

    http_request("https://example.com", body="hello")

    assert captured["data"] == b"hello"


def test_http_request_bytes_body(monkeypatch):
    captured = {}

    def mock_request(**kwargs):
        captured.update(kwargs)

        class Response:
            status_code = 200
            content = b"OK"

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)

    http_request("https://example.com", body=b"hello")

    assert captured["data"] == b"hello"


def test_http_request_custom_arguments(monkeypatch):
    captured = {}

    def mock_request(**kwargs):
        captured.update(kwargs)

        class Response:
            status_code = 201
            content = b"Created"

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)

    status, body = http_request(
        "https://example.com",
        method="POST",
        headers={"Authorization": "Bearer token"},
        body="payload",
        timeout=10,
    )

    assert status == 201
    assert body == "Created"
    assert captured["method"] == "POST"
    assert captured["headers"]["Authorization"] == "Bearer token"
    assert captured["timeout"] == 10


def test_http_request_decodes_invalid_utf8(monkeypatch):
    def mock_request(**kwargs):
        class Response:
            status_code = 200
            content = b"\xff"

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)

    _, body = http_request("https://example.com")

    assert body == "\ufffd"


def test_http_request_http_error(monkeypatch):
    response = requests.Response()
    response.status_code = 403
    response._content = b"Forbidden"

    def mock_request(**kwargs):
        raise requests.HTTPError("Forbidden", response=response)

    monkeypatch.setattr(requests, "request", mock_request)

    with pytest.raises(ReviewerError, match="HTTP 403"):
        http_request("https://example.com")


def test_http_request_http_error_without_response(monkeypatch):
    def mock_request(**kwargs):
        raise requests.HTTPError("Failed")

    monkeypatch.setattr(requests, "request", mock_request)

    with pytest.raises(ReviewerError, match="HTTP unknown"):
        http_request("https://example.com")


def test_http_request_network_error(monkeypatch):
    def mock_request(**kwargs):
        raise requests.ConnectionError("Connection failed")

    monkeypatch.setattr(requests, "request", mock_request)

    with pytest.raises(ReviewerError, match="Network request failed"):
        http_request("https://example.com")


def test_http_request_timeout_error(monkeypatch):
    def mock_request(**kwargs):
        raise requests.Timeout("Timed out")

    monkeypatch.setattr(requests, "request", mock_request)

    with pytest.raises(ReviewerError, match="Network request failed"):
        http_request("https://example.com")



def test_http_request_disables_redirects(monkeypatch):
    captured = {}

    def mock_request(**kwargs):
        captured.update(kwargs)

        class Response:
            status_code = 200
            content = b"OK"

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)

    http_request("https://example.com")

    assert captured["allow_redirects"] is False


def test_http_request_http_error_sanitized(monkeypatch):
    secret = "secret-token"
    url = f"https://example.com?key={secret}"

    def mock_request(**kwargs):
        response = requests.Response()
        response.status_code = 401
        response._content = secret.encode()
        response.url = url
        raise requests.HTTPError(secret, response=response)

    monkeypatch.setattr(requests, "request", mock_request)

    with pytest.raises(ReviewerError) as exc:
        http_request(url)

    assert secret not in str(exc.value)
    assert url not in str(exc.value)


def test_http_request_network_error_sanitized(monkeypatch):
    secret = "secret-token"
    url = f"https://example.com?key={secret}"

    def mock_request(**kwargs):
        raise requests.ConnectionError(f"Failed: {url}")

    monkeypatch.setattr(requests, "request", mock_request)

    with pytest.raises(ReviewerError) as exc:
        http_request(url)

    assert secret not in str(exc.value)
    assert url not in str(exc.value)
    assert exc.value.__cause__ is None


def test_http_request_retries_success(monkeypatch):
    import requests
    import reviewer.utils as utils

    calls = {"count": 0}
    delays = []

    def mock_request(**kwargs):
        calls["count"] += 1

        if calls["count"] < 3:
            raise requests.Timeout()

        class Response:
            status_code = 200
            content = b"OK"

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)
    monkeypatch.setattr(utils.time, "sleep", delays.append)

    status, body = http_request(
        "https://example.com",
        max_retries=3,
    )

    assert status == 200
    assert body == "OK"
    assert calls["count"] == 3
    assert delays == [1, 2]


def test_http_request_retries_exhausted(monkeypatch):
    import requests
    import reviewer.utils as utils

    calls = {"count": 0}
    delays = []

    def mock_request(**kwargs):
        calls["count"] += 1
        raise requests.Timeout()

    monkeypatch.setattr(requests, "request", mock_request)
    monkeypatch.setattr(utils.time, "sleep", delays.append)

    with pytest.raises(ReviewerError, match="Network request failed"):
        http_request(
            "https://example.com",
            max_retries=2,
        )

    assert calls["count"] == 3
    assert delays == [1, 2]


def test_http_request_does_not_retry_client_errors(monkeypatch):
    import requests
    import reviewer.utils as utils

    calls = {"count": 0}

    def mock_request(**kwargs):
        calls["count"] += 1
        response = requests.Response()
        response.status_code = 400
        raise requests.HTTPError(response=response)

    monkeypatch.setattr(requests, "request", mock_request)
    monkeypatch.setattr(utils.time, "sleep", lambda _: None)

    with pytest.raises(ReviewerError, match="HTTP 400"):
        http_request(
            "https://example.com",
            max_retries=3,
        )

    assert calls["count"] == 1


def test_http_request_retries_rate_limit(monkeypatch):
    import requests
    import reviewer.utils as utils

    calls = {"count": 0}
    delays = []

    def mock_request(**kwargs):
        calls["count"] += 1

        if calls["count"] == 1:
            response = requests.Response()
            response.status_code = 429
            raise requests.HTTPError(response=response)

        class Response:
            status_code = 200
            content = b"OK"

            def raise_for_status(self):
                pass

        return Response()

    monkeypatch.setattr(requests, "request", mock_request)
    monkeypatch.setattr(utils.time, "sleep", delays.append)

    status, body = http_request(
        "https://example.com",
        max_retries=2,
    )

    assert status == 200
    assert body == "OK"
    assert calls["count"] == 2
    assert delays == [1]
