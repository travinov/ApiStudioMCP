from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _to_bool(raw: str | None) -> bool:
    if raw is None:
        return False
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _first_nonempty(*values: str | None) -> str | None:
    for value in values:
        if value is None:
            continue
        cleaned = value.strip()
        if cleaned:
            return cleaned
    return None


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_token: str | None
    auth_header: str | None
    basic_user: str | None
    basic_password: str | None
    timeout_seconds: float
    ca_cert_path: str | None
    client_p12_path: str | None
    client_p12_password: str | None
    client_cert_path: str | None
    client_key_path: str | None
    client_key_password: str | None
    tls_insecure: bool

    @classmethod
    def from_env(cls) -> "Settings":
        base_url = os.getenv("API_STUDIO_BASE_URL", "").strip().rstrip("/")
        if not base_url:
            raise ValueError(
                "API_STUDIO_BASE_URL is required, for example: https://api-studio.example.com"
            )

        token = os.getenv("API_STUDIO_TOKEN", "").strip() or None
        auth_header = os.getenv("API_STUDIO_AUTH_HEADER", "").strip() or None
        basic_user = os.getenv("API_STUDIO_BASIC_USER", "").strip() or None
        basic_password = os.getenv("API_STUDIO_BASIC_PASSWORD")
        if basic_password is not None and basic_password.strip() == "":
            basic_password = None
        timeout_raw = os.getenv("API_STUDIO_TIMEOUT", "30").strip()
        try:
            timeout_seconds = float(timeout_raw)
        except ValueError as exc:
            raise ValueError("API_STUDIO_TIMEOUT must be a number") from exc
        if timeout_seconds <= 0:
            raise ValueError("API_STUDIO_TIMEOUT must be > 0")

        ca_cert_path = _first_nonempty(
            os.getenv("API_STUDIO_CA_CERT_PATH"),
            os.getenv("REQUESTS_CA_BUNDLE"),
            os.getenv("SSL_CERT_FILE"),
            os.getenv("CURL_CA_BUNDLE"),
        )
        client_p12_path = os.getenv("API_STUDIO_CLIENT_P12_PATH", "").strip() or None
        client_p12_password = os.getenv("API_STUDIO_CLIENT_P12_PASSWORD", "").strip() or None
        client_cert_path = os.getenv("API_STUDIO_CLIENT_CERT_PATH", "").strip() or None
        client_key_path = os.getenv("API_STUDIO_CLIENT_KEY_PATH", "").strip() or None
        client_key_password = os.getenv("API_STUDIO_CLIENT_KEY_PASSWORD", "").strip() or None
        tls_insecure = _to_bool(os.getenv("API_STUDIO_TLS_INSECURE"))

        if ca_cert_path and not Path(ca_cert_path).is_file():
            raise ValueError(
                "CA certificate path does not exist (API_STUDIO_CA_CERT_PATH/"
                f"REQUESTS_CA_BUNDLE/SSL_CERT_FILE/CURL_CA_BUNDLE): {ca_cert_path}"
            )
        if client_p12_path and not Path(client_p12_path).is_file():
            raise ValueError(f"API_STUDIO_CLIENT_P12_PATH does not exist: {client_p12_path}")
        if client_cert_path and not Path(client_cert_path).is_file():
            raise ValueError(
                f"API_STUDIO_CLIENT_CERT_PATH does not exist: {client_cert_path}"
            )
        if client_key_path and not Path(client_key_path).is_file():
            raise ValueError(f"API_STUDIO_CLIENT_KEY_PATH does not exist: {client_key_path}")
        if client_p12_password and not client_p12_path:
            raise ValueError(
                "API_STUDIO_CLIENT_P12_PATH is required when API_STUDIO_CLIENT_P12_PASSWORD is set"
            )
        if client_key_path and not client_cert_path:
            raise ValueError(
                "API_STUDIO_CLIENT_CERT_PATH is required when API_STUDIO_CLIENT_KEY_PATH is set"
            )
        if client_p12_path and (client_cert_path or client_key_path):
            raise ValueError(
                "Use either API_STUDIO_CLIENT_P12_PATH or API_STUDIO_CLIENT_CERT_PATH/API_STUDIO_CLIENT_KEY_PATH"
            )
        if (basic_user and not basic_password) or (basic_password and not basic_user):
            raise ValueError(
                "Set both API_STUDIO_BASIC_USER and API_STUDIO_BASIC_PASSWORD for Basic auth"
            )
        auth_methods = sum(
            (
                1 if token else 0,
                1 if auth_header else 0,
                1 if basic_user and basic_password else 0,
            )
        )
        if auth_methods > 1:
            raise ValueError(
                "Use only one auth method: API_STUDIO_TOKEN, API_STUDIO_AUTH_HEADER, "
                "or API_STUDIO_BASIC_USER/API_STUDIO_BASIC_PASSWORD"
            )

        return cls(
            base_url=base_url,
            api_token=token,
            auth_header=auth_header,
            basic_user=basic_user,
            basic_password=basic_password,
            timeout_seconds=timeout_seconds,
            ca_cert_path=ca_cert_path,
            client_p12_path=client_p12_path,
            client_p12_password=client_p12_password,
            client_cert_path=client_cert_path,
            client_key_path=client_key_path,
            client_key_password=client_key_password,
            tls_insecure=tls_insecure,
        )
