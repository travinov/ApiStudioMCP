from __future__ import annotations

import atexit
import json
import ssl
from typing import Any, Literal

import httpx
from mcp.server.fastmcp import FastMCP

from .client import ApiStudioClient
from .config import Settings

mcp = FastMCP("ApiStudioMCP")
_client: ApiStudioClient | None = None


class InputError(ValueError):
    """User input format error."""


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
    body: dict[str, Any] | list[Any] | str | None,
    headers: dict[str, str] | None,
) -> dict[str, Any]:
    try:
        normalized_body = _normalize_body(body)
        return _get_client().request(
            method=method,
            path=path,
            query=query,
            body=normalized_body,
            headers=headers,
        )
    except InputError as exc:
        return {"ok": False, "error_type": "input_error", "message": str(exc)}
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


def _normalize_body(body: dict[str, Any] | list[Any] | str | None) -> dict[str, Any] | list[Any] | None:
    if body is None or isinstance(body, (dict, list)):
        return body

    text = body.strip()
    if not text:
        return None

    try:
        parsed: Any = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(
            "body string must be valid JSON object/array/null when body is passed as string"
        ) from exc

    if parsed is not None and not isinstance(parsed, (dict, list)):
        raise InputError("body JSON must be object, array, or null")
    return parsed


@mcp.tool()
def health_check() -> dict[str, Any]:
    """Check connectivity and authentication against Api Studio `/health`.

    Use this tool first in every session to validate that:
    - `API_STUDIO_BASE_URL` is correct;
    - auth env vars are configured correctly;
    - network access is available from the current host.

    Returns:
        Standard API response wrapper from this MCP server.
        On success: `{"ok": true, "status_code": 200, ...}`.
        On error: `{"ok": false, "error_type": "...", ...}`.
    """
    return _handle_request("GET", "/health", None, None, None)


@mcp.tool()
def api_studio_call(
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"],
    path: str,
    query: dict[str, Any] | None = None,
    body: dict[str, Any] | list[Any] | str | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Universal HTTP call to Api Studio for custom endpoints.

    Prefer specialized tools (`validate_*`, `create_spec`, `update_spec`, etc.)
    when available. Use this method for endpoints that do not have a dedicated
    MCP tool.

    Args:
        method: One of `GET`, `POST`, `PUT`, `PATCH`, `DELETE`.
        path: Absolute API path, for example `/api/spec/validate`.
        query: Optional query params object.
        body: Request body as object/array/null, or JSON string that parses to
            object/array/null.
        headers: Optional additional request headers.

    Returns:
        Standard API response wrapper from this MCP server.
    """
    return _handle_request(method, path, query, body, headers)


@mcp.tool()
def api_studio_get(
    path: str,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Execute a GET request to Api Studio.

    Use for read-only operations: metadata, project lists, and lookups.
    """
    return _handle_request("GET", path, query, None, headers)


@mcp.tool()
def api_studio_post(
    path: str,
    body: dict[str, Any] | list[Any] | str | None = None,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Execute a POST request to Api Studio.

    Body should be object/array/null, or a JSON string with object/array/null.
    """
    return _handle_request("POST", path, query, body, headers)


@mcp.tool()
def api_studio_put(
    path: str,
    body: dict[str, Any] | list[Any] | str | None = None,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Execute a PUT request to Api Studio.

    Body should be object/array/null, or a JSON string with object/array/null.
    """
    return _handle_request("PUT", path, query, body, headers)


@mcp.tool()
def api_studio_patch(
    path: str,
    body: dict[str, Any] | list[Any] | str | None = None,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Execute a PATCH request to Api Studio.

    Body should be object/array/null, or a JSON string with object/array/null.
    """
    return _handle_request("PATCH", path, query, body, headers)


@mcp.tool()
def api_studio_delete(
    path: str,
    query: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Execute a DELETE request to Api Studio."""
    return _handle_request("DELETE", path, query, None, headers)


@mcp.tool()
def validate_openapi_spec(
    spec_body: str,
    levels: list[Literal["ERROR", "WARNING"]] | None = None,
    scopes: list[Literal["SBERAPI", "SECURITY", "SOWA"]] | None = None,
) -> dict[str, Any]:
    """Validate an OpenAPI specification via `/api/spec/validate`.

    Args:
        spec_body: Full OpenAPI document text (`yaml` or `json`) as a string.
        levels: Optional severity filter, defaults to `["ERROR", "WARNING"]`.
        scopes: Optional validator scopes, defaults to
            `["SBERAPI", "SECURITY", "SOWA"]`.

    Returns:
        Validation result from Api Studio.
    """
    return _handle_request(
        "POST",
        "/api/spec/validate",
        None,
        {
            "specBody": spec_body,
            "levels": levels or ["ERROR", "WARNING"],
            "scopes": scopes or ["SBERAPI", "SECURITY", "SOWA"],
        },
        None,
    )


@mcp.tool()
def generate_profile_from_openapi(
    profile: Literal["JSON_SCHEMAS", "SOWA", "SOWA_STD", "SOWA_SBERAPI"],
    spec_body: str,
) -> dict[str, Any]:
    """Generate profile artifacts from OpenAPI via `/api/spec/generate`.

    Args:
        profile: Generation profile (`JSON_SCHEMAS`, `SOWA`, `SOWA_STD`,
            `SOWA_SBERAPI`).
        spec_body: Full OpenAPI document text (`yaml` or `json`).
    """
    return _handle_request(
        "POST",
        "/api/spec/generate",
        None,
        {"profile": profile, "specBody": spec_body},
        None,
    )


@mcp.tool()
def validate_json_schema(
    schema_body: str,
    levels: list[Literal["ERROR", "WARNING"]] | None = None,
    scopes: list[Literal["KB", "SEDR"]] | None = None,
) -> dict[str, Any]:
    """Validate JSON Schema text via `/api/json/validate`.

    Args:
        schema_body: Full JSON Schema text.
        levels: Optional severity filter.
        scopes: Optional validator scopes.
    """
    body: dict[str, Any] = {"body": schema_body}
    if levels is not None:
        body["levels"] = levels
    if scopes is not None:
        body["scopes"] = scopes
    return _handle_request("POST", "/api/json/validate", None, body, None)


@mcp.tool()
def validate_json_message(schema: str, message: str) -> dict[str, Any]:
    """Validate a JSON message against a JSON Schema.

    Endpoint: `/api/json/validate/message`.

    Args:
        schema: JSON Schema text.
        message: JSON message text to validate.
    """
    return _handle_request(
        "POST",
        "/api/json/validate/message",
        None,
        {"schema": schema, "message": message},
        None,
    )


@mcp.tool()
def generate_json_message(
    schema: str,
    options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate example JSON from JSON Schema via `/api/json/generateMessage`.

    Args:
        schema: JSON Schema text.
        options: Optional generator options object supported by Api Studio.
    """
    body: dict[str, Any] = {"schema": schema}
    if options is not None:
        body["options"] = options
    return _handle_request("POST", "/api/json/generateMessage", None, body, None)


@mcp.tool()
def validate_xsd_schema(body: str) -> dict[str, Any]:
    """Validate XSD schema text via `/api/xsd/validate`.

    Args:
        body: Full XSD document text. Pass schema content, not file path.
    """
    return _handle_request("POST", "/api/xsd/validate", None, {"body": body}, None)


@mcp.tool()
def validate_xsd_message(schema: str, message: str) -> dict[str, Any]:
    """Validate XML message against XSD schema text.

    Endpoint: `/api/xsd/validate/message`.

    Args:
        schema: XSD schema text.
        message: XML message text.
    """
    return _handle_request(
        "POST",
        "/api/xsd/validate/message",
        None,
        {"schema": schema, "message": message},
        None,
    )


@mcp.tool()
def generate_xsd_message(schema: str) -> dict[str, Any]:
    """Generate example XML message from XSD schema text.

    Endpoint: `/api/xsd/generateMessage`.
    """
    return _handle_request("POST", "/api/xsd/generateMessage", None, {"schema": schema}, None)


@mcp.tool()
def create_spec(project_id: int, spec_body: str) -> dict[str, Any]:
    """Create a new specification in a project via `/api/spec`.

    Args:
        project_id: Target project identifier.
        spec_body: Full OpenAPI spec text (`yaml` or `json`).
    """
    return _handle_request(
        "POST",
        "/api/spec",
        None,
        {"projectId": project_id, "specBody": spec_body},
        None,
    )


@mcp.tool()
def update_spec(version_id: int, spec_body: str) -> dict[str, Any]:
    """Replace specification content for an existing version.

    Endpoint: `/api/spec/{id}` (PUT).

    Args:
        version_id: Specification version identifier.
        spec_body: Full OpenAPI spec text (`yaml` or `json`).
    """
    return _handle_request(
        "PUT",
        f"/api/spec/{version_id}",
        None,
        {"specBody": spec_body},
        None,
    )


@mcp.tool()
def sync_spec(version_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    """Trigger specification sync via `/api/spec/sync/{id}`.

    Args:
        version_id: Specification version identifier.
        payload: Sync payload object expected by Api Studio endpoint.
    """
    return _handle_request("POST", f"/api/spec/sync/{version_id}", None, payload, None)


@mcp.tool()
def validate_spectral_sowa(spec: str) -> dict[str, Any]:
    """Validate `service.yml` text against SOWA spectral rules.

    Endpoint: `/validate/spectral`.
    """
    return _handle_request("POST", "/validate/spectral", None, {"spec": spec}, None)


def _cleanup() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None


atexit.register(_cleanup)


def main() -> None:
    mcp.run()
