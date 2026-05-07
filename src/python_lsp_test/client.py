"""Client HTTP avec retry automatique et logging amélioré."""
import asyncio
import logging
import time
from typing import Any, Optional

import httpx

from .config import RetryConfig, TimeoutConfig

logger = logging.getLogger(__name__)


class HTTPClient:
    """Client HTTP synchronisé avec retry automatique.

    Exemple d'utilisation :

        client = HTTPClient(base_url="https://api.example.com")
        response = client.get("/users/42")
        print(response.json())
    """

    def __init__(
        self,
        base_url: str = "",
        timeout: TimeoutConfig | None = None,
        retry: RetryConfig | None = None,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        self.timeout = timeout or TimeoutConfig()
        self.retry = retry or RetryConfig()
        self._default_headers = default_headers or {}
        self._http_timeout = httpx.Timeout(
            connect=self.timeout.connect,
            read=self.timeout.read,
            write=self.timeout.write,
            pool=self.timeout.pool,
        )

    def _request_with_retry(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        """Effectuer une requête avec retry automatique."""
        last_exception = None

        for attempt in range(self.retry.max_retries + 1):
            try:
                logger.debug(
                    "Attempt %d/%d — %s %s",
                    attempt + 1,
                    self.retry.max_retries + 1,
                    method.upper(),
                    url,
                )

                with httpx.Client(timeout=self._http_timeout) as client:
                    # Appliquer les headers par défaut
                    for k, v in self._default_headers.items():
                        kwargs.setdefault("headers", {}).setdefault(k, v)

                    response = client.request(method=method.upper(), url=url, **kwargs)
                    response.raise_for_status()
                    return response

            except httpx.HTTPStatusError as exc:
                if (
                    self.retry.max_retries == 0
                    or exc.response.status_code not in self.retry.status_forcelist
                ):
                    raise
                last_exception = exc
            except (httpx.ConnectTimeout, httpx.ReadTimeout) as exc:
                last_exception = exc

            # Backoff avant retry
            if attempt < self.retry.max_retries:
                delay = self.retry.backoff_factor * (2 ** attempt)
                logger.warning(
                    "Retry %d/%d dans %.1fs — %s",
                    attempt + 1,
                    self.retry.max_retries,
                    delay,
                    exc,
                )
                time.sleep(delay)

        raise last_exception or RuntimeError("Tous les retries ont échoué")

    def get(self, path: str = "", **kwargs: Any) -> httpx.Response:
        """GET request."""
        return self._request_with_retry("GET", self.base_url + path, **kwargs)

    def post(self, path: str = "", **kwargs: Any) -> httpx.Response:
        """POST request."""
        return self._request_with_retry("POST", self.base_url + path, **kwargs)

    def put(self, path: str = "", **kwargs: Any) -> httpx.Response:
        """PUT request."""
        return self._request_with_retry("PUT", self.base_url + path, **kwargs)

    def delete(self, path: str = "", **kwargs: Any) -> httpx.Response:
        """DELETE request."""
        return self._request_with_retry("DELETE", self.base_url + path, **kwargs)

    @property
    def base_url(self) -> str:
        return ""


class AsyncHTTPClient(HTTPClient):
    """Version asynchrone du client HTTP.

    Exemple d'utilisation :

        async with AsyncHTTPClient(base_url="https://api.example.com") as client:
            response = await client.get("/users/42")
    """

    async def _request_with_retry(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        """Version asynchrone avec retry."""
        last_exception = None

        for attempt in range(self.retry.max_retries + 1):
            try:
                logger.debug(
                    "Attempt %d/%d — %s %s",
                    attempt + 1,
                    self.retry.max_retries + 1,
                    method.upper(),
                    url,
                )

                async with httpx.AsyncClient(timeout=self._http_timeout) as client:
                    for k, v in self._default_headers.items():
                        kwargs.setdefault("headers", {}).setdefault(k, v)

                    response = await client.request(
                        method=method.upper(), url=url, **kwargs
                    )
                    response.raise_for_status()
                    return response

            except httpx.HTTPStatusError as exc:
                if (
                    self.retry.max_retries == 0
                    or exc.response.status_code not in self.retry.status_forcelist
                ):
                    raise
                last_exception = exc
            except (httpx.ConnectTimeout, httpx.ReadTimeout) as exc:
                last_exception = exc

            if attempt < self.retry.max_retries:
                delay = self.retry.backoff_factor * (2 ** attempt)
                logger.warning(
                    "Retry %d/%d dans %.1fs — %s",
                    attempt + 1,
                    self.retry.max_retries,
                    delay,
                    exc,
                )
                await asyncio.sleep(delay)

        raise last_exception or RuntimeError("Tous les retries ont échoué")

    async def get(self, path: str = "", **kwargs: Any) -> httpx.Response:
        """GET request asynchrone."""
        return await self._request_with_retry("GET", self.base_url + path, **kwargs)

    async def post(self, path: str = "", **kwargs: Any) -> httpx.Response:
        """POST request asynchrone."""
        return await self._request_with_retry("POST", self.base_url + path, **kwargs)
