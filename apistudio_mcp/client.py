from __future__ import annotations

import base64
import os
import ssl
import tempfile
from typing import Any

import httpx

from .config import Settings


class ApiStudioClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._temp_paths: list[str] = []
        headers: dict[str, str] = {"Accept": "application/json"}
        if settings.auth_header:
            headers["Authorization"] = settings.auth_header
        elif settings.basic_user and settings.basic_password:
            raw = f"{settings.basic_user}:{settings.basic_password}".encode("utf-8")
            headers["Authorization"] = f"Basic {base64.b64encode(raw).decode('ascii')}"
        elif settings.api_token:
            headers["Authorization"] = f"Bearer {settings.api_token}"

        verify: bool | ssl.SSLContext
        if settings.tls_insecure:
            verify = False
        else:
            verify = self._build_ssl_context(settings)

        self._client = httpx.Client(
            base_url=settings.base_url,
            timeout=settings.timeout_seconds,
            headers=headers,
            verify=verify,
        )

    def _build_ssl_context(self, settings: Settings) -> ssl.SSLContext:
        context = ssl.create_default_context(cafile=settings.ca_cert_path)

        if settings.client_p12_path:
            certfile, keyfile = self._extract_p12_to_pem(
                settings.client_p12_path, settings.client_p12_password
            )
            context.load_cert_chain(certfile=certfile, keyfile=keyfile)
            return context

        if settings.client_cert_path:
            context.load_cert_chain(
                certfile=settings.client_cert_path,
                keyfile=settings.client_key_path,
                password=settings.client_key_password,
            )

        return context

    def _extract_p12_to_pem(self, p12_path: str, p12_password: str | None) -> tuple[str, str]:
        try:
            from cryptography.hazmat.primitives.serialization import (
                Encoding,
                NoEncryption,
                PrivateFormat,
            )
            from cryptography.hazmat.primitives.serialization.pkcs12 import (
                load_key_and_certificates,
            )
        except ModuleNotFoundError as exc:
            raise ValueError(
                "cryptography dependency is required for API_STUDIO_CLIENT_P12_PATH"
            ) from exc

        with open(p12_path, "rb") as p12_file:
            p12_data = p12_file.read()

        password_bytes = p12_password.encode("utf-8") if p12_password else None
        private_key, cert, additional_certs = load_key_and_certificates(p12_data, password_bytes)
        if private_key is None or cert is None:
            raise ValueError("P12 file does not contain both private key and certificate")

        cert_pem = cert.public_bytes(Encoding.PEM)
        if additional_certs:
            cert_pem += b"".join(c.public_bytes(Encoding.PEM) for c in additional_certs)
        key_pem = private_key.private_bytes(
            Encoding.PEM,
            PrivateFormat.PKCS8,
            NoEncryption(),
        )

        cert_tmp = tempfile.NamedTemporaryFile("wb", delete=False, suffix=".pem")
        key_tmp = tempfile.NamedTemporaryFile("wb", delete=False, suffix=".pem")
        cert_tmp.write(cert_pem)
        cert_tmp.flush()
        key_tmp.write(key_pem)
        key_tmp.flush()
        cert_tmp.close()
        key_tmp.close()

        self._temp_paths.extend([cert_tmp.name, key_tmp.name])
        return cert_tmp.name, key_tmp.name

    def close(self) -> None:
        self._client.close()
        for path in self._temp_paths:
            try:
                os.remove(path)
            except OSError:
                pass
        self._temp_paths.clear()

    def request(
        self,
        method: str,
        path: str,
        *,
        query: dict[str, Any] | None = None,
        body: dict[str, Any] | list[Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        normalized_path = path if path.startswith("/") else f"/{path}"
        response = self._client.request(
            method.upper(),
            normalized_path,
            params=query,
            json=body,
            headers=headers,
        )
        response.raise_for_status()

        content_type = response.headers.get("content-type", "").lower()
        if "application/json" in content_type:
            payload: Any = response.json()
        else:
            payload = response.text

        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "data": payload,
        }
