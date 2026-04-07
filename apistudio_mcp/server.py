from __future__ import annotations

import atexit
import ssl
from typing import Any, Literal

import httpx
from mcp.server.fastmcp import FastMCP

from .client import ApiStudioClient
from .config import Settings

mcp = FastMCP("ApiStudioMCP")
_client: ApiStudioClient | None = None


def _get_client() -> ApiStudioClient:
    global _client
    if _client is None:
        settings = Settings.from_env()
        _client = ApiStudioClient(settings)
    return _client


def _handle_request(
    method: str,
    path: str,
    query: dict[str, Any] | None,
    body: dict[str, Any] | list[Any] | None,
    headers: dict[str, str] | None,
) -> dict[str, Any]:
    try:
        return _get_client().request(
            method=method,
            path=path,
            query=query,
            body=body,
            headers=headers,
        )
    except ValueError as exc:
        return {"ok": False, "error_type": "configuration_error", "message": str(exc)}
    except ssl.SSLError as exc:
        return {
            "ok": False,
            "error_type": "tls_error",
            "message": str(exc),
        }
    except OSError as exc:
        return {
            "ok": False,
            "error_type": "configuration_error",
            "message": str(exc),
        }
    except httpx.HTTPStatusError as exc:
        response = exc.response
        details: Any
        try:
            details = response.json()
        except ValueError:
            details = response.text
        return {
            "ok": False,
            "error_type": "http_error",
            "status_code": response.status_code,
            "message": str(exc),
            "details": details,
        }
    except httpx.RequestError as exc:
        return {
            "ok": False,
            "error_type": "network_error",
            "message": str(exc),
        }


@mcp.tool()
def health_check() -> dict[str, Any]:
    """Check that MCP server can reach Api Studio."""
    return _handle_request("GET", "/health", None, None, None)


@mcp.tool()
def api_studio_call(
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"],
    path: str,
    query: dict[str, Any] | None = None,
    body: dict[str, Any] | list[Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Universal Api Studio HTTP call."""
    return _handle_request(method, path, query, body, headers)


@mcp.tool()
def api_studio_get(
    path: str,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """GET request to Api Studio."""
    return _handle_request("GET", path, query, None, headers)


@mcp.tool()
def api_studio_post(
    path: str,
    body: dict[str, Any] | list[Any] | None = None,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """POST request to Api Studio."""
    return _handle_request("POST", path, query, body, headers)


@mcp.tool()
def api_studio_put(
    path: str,
    body: dict[str, Any] | list[Any] | None = None,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """PUT request to Api Studio."""
    return _handle_request("PUT", path, query, body, headers)


@mcp.tool()
def api_studio_patch(
    path: str,
    body: dict[str, Any] | list[Any] | None = None,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """PATCH request to Api Studio."""
    return _handle_request("PATCH", path, query, body, headers)


@mcp.tool()
def api_studio_delete(
    path: str,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """DELETE request to Api Studio."""
    return _handle_request("DELETE", path, query, None, headers)


def _cleanup() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None


atexit.register(_cleanup)


def main() -> None:
    mcp.run()
