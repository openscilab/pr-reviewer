# -*- coding: utf-8 -*-
"""Common utilities and exceptions for PR Reviewer."""

from __future__ import annotations
import time
import requests


class ReviewerError(Exception):
    """Raised on invalid configuration, network errors, or API failures."""


def http_request(
    url: str,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: bytes | str | None = None,
    timeout: int = 60,
    max_retries: int = 0,
) -> tuple[int, str]:
    """
    Send an HTTP request and handle request errors.

    :param url: Request URL.
    :param method: HTTP request method.
    :param headers: Request headers.
    :param body: Request body.
    :param timeout: Request timeout in seconds.
    :param max_retries: Maximum number of retries for failed API requests.
    """
    data = body.encode("utf-8") if isinstance(body, str) else body

    for attempt in range(max_retries + 1):
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers or {},
                data=data,
                timeout=timeout,
                allow_redirects=False,
            )

            response.raise_for_status()

            return (
                response.status_code,
                response.content.decode("utf-8", errors="replace"),
            )

        except requests.HTTPError as exc:
            response = exc.response
            status_code = response.status_code if response is not None else "unknown"

            if (
                attempt < max_retries
                and response is not None
                and (status_code == 429 or status_code >= 500)
            ):
                time.sleep(2 ** attempt)
                continue

            raise ReviewerError(
                f"HTTP {status_code} request failed."
            ) from None

        except requests.RequestException:
            if attempt < max_retries:
                time.sleep(2 ** attempt)
                continue

            raise ReviewerError("Network request failed.") from None
