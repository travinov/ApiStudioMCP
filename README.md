# ApiStudio MCP (Gemini CLI)

MCP-сервер для подключения `Api Studio` к Gemini CLI через `stdio`.

## 1) Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Если в корпоративной сети `pip install -e .` падает по TLS:

```bash
export PIP_CERT="/path/to/corp-ca.pem"
export REQUESTS_CA_BUNDLE="/path/to/corp-ca.pem"
export SSL_CERT_FILE="/path/to/corp-ca.pem"
pip install -e .
```

## 2) Переменные окружения

```bash
export API_STUDIO_BASE_URL="https://api-studio.example.com"
export API_STUDIO_TOKEN="your_token_here"
export API_STUDIO_AUTH_HEADER=""
export API_STUDIO_BASIC_USER=""
export API_STUDIO_BASIC_PASSWORD=""
export API_STUDIO_TIMEOUT="30"
export API_STUDIO_CA_CERT_PATH="/path/to/corp-ca.pem"
export API_STUDIO_CLIENT_P12_PATH="/path/to/personal-cert.p12"
export API_STUDIO_CLIENT_P12_PASSWORD=""
export API_STUDIO_TLS_INSECURE="false"
```

Если `API_STUDIO_TOKEN` не нужен, переменную можно не задавать.
Поддерживаются три варианта авторизации:
- `API_STUDIO_TOKEN` -> `Authorization: Bearer ...`
- `API_STUDIO_AUTH_HEADER` -> полный header `Authorization` как есть (например `Basic ...`)
- `API_STUDIO_BASIC_USER` + `API_STUDIO_BASIC_PASSWORD` -> `Authorization: Basic ...`
Используйте только один из этих вариантов одновременно.
Если используется mTLS через PKCS#12, укажите `API_STUDIO_CLIENT_P12_PATH`.
Если используется mTLS через PEM, укажите `API_STUDIO_CLIENT_CERT_PATH` и (при необходимости) `API_STUDIO_CLIENT_KEY_PATH`.
Не используйте `API_STUDIO_CLIENT_P12_PATH` вместе с `API_STUDIO_CLIENT_CERT_PATH/API_STUDIO_CLIENT_KEY_PATH`.
Если `API_STUDIO_CA_CERT_PATH` не задан, сервер попробует CA из `REQUESTS_CA_BUNDLE`/`SSL_CERT_FILE`/`CURL_CA_BUNDLE`.

## 3) Подключение в Gemini CLI

Добавьте сервер в конфиг Gemini CLI (обычно `~/.gemini/settings.json`):

```json
{
  "mcpServers": {
    "apistudio": {
      "command": "/absolute/path/to/ApiStudioMCP/.venv/bin/python",
      "args": ["-m", "apistudio_mcp"],
      "timeout": 60000,
      "env": {
        "API_STUDIO_BASE_URL": "https://api-studio.example.com",
        "API_STUDIO_TOKEN": "your_token_here",
        "API_STUDIO_AUTH_HEADER": "",
        "API_STUDIO_BASIC_USER": "",
        "API_STUDIO_BASIC_PASSWORD": "",
        "API_STUDIO_TIMEOUT": "30",
        "API_STUDIO_CA_CERT_PATH": "/path/to/corp-ca.pem",
        "API_STUDIO_CLIENT_P12_PATH": "/path/to/personal-cert.p12",
        "API_STUDIO_CLIENT_P12_PASSWORD": "",
        "REQUESTS_CA_BUNDLE": "/path/to/corp-ca.pem",
        "SSL_CERT_FILE": "/path/to/corp-ca.pem",
        "API_STUDIO_TLS_INSECURE": "false"
      }
    }
  }
}
```

После этого перезапустите Gemini CLI.
Готовый пример также лежит в файле `gemini.settings.example.json`.

## 4) Доступные MCP tools

- `health_check()`
- `api_studio_call(method, path, query?, body?, headers?)`
- `api_studio_get(path, query?, headers?)`
- `api_studio_post(path, body?, query?, headers?)`
- `api_studio_put(path, body?, query?, headers?)`
- `api_studio_patch(path, body?, query?, headers?)`
- `api_studio_delete(path, query?, headers?)`
- `validate_openapi_spec(spec_body, levels?, scopes?)`
- `generate_profile_from_openapi(profile, spec_body)`
- `validate_json_schema(schema_body, levels?, scopes?)`
- `validate_json_message(schema, message)`
- `generate_json_message(schema, options?)`
- `validate_xsd_schema(body)`
- `validate_xsd_message(schema, message)`
- `generate_xsd_message(schema)`
- `create_spec(project_id, spec_body)`
- `update_spec(version_id, spec_body)`
- `sync_spec(version_id, payload)`
- `validate_spectral_sowa(spec)`

## 5) Примеры вызовов

```text
api_studio_get(path="/v1/projects")
api_studio_post(path="/v1/projects", body={"name":"New Project"})
api_studio_call(method="DELETE", path="/v1/projects/123")
validate_xsd_schema(body="<xs:schema xmlns:xs=\"http://www.w3.org/2001/XMLSchema\"></xs:schema>")
create_spec(project_id=1000, spec_body="openapi: 3.0.1\ninfo:\n  title: Demo\n  version: 1.0.0\npaths: {}")
```

## Примечания

- `path` можно передавать с `/` или без него.
- При ошибках сеть/HTTP сервер возвращает структурированный объект с `ok: false`.
- Формат совместим с MCP stdio и может использоваться в Gemini CLI.
- В корпоративной среде для стабильности обычно нужен `timeout: 60000` в `mcpServers.apistudio`.
- Для корпоративной TLS-схемы:
  - `API_STUDIO_CA_CERT_PATH` — корпоративный root/intermediate CA (PEM).
  - `API_STUDIO_CLIENT_P12_PATH` + `API_STUDIO_CLIENT_P12_PASSWORD` — клиентский сертификат в формате PKCS#12 (`.p12/.pfx`).
  - `API_STUDIO_CLIENT_CERT_PATH` + `API_STUDIO_CLIENT_KEY_PATH` — клиентский сертификат для mTLS.
  - `API_STUDIO_CLIENT_KEY_PASSWORD` — пароль приватного ключа (если есть).
  - `API_STUDIO_CLIENT_P12_PATH` и `API_STUDIO_CLIENT_CERT_PATH/API_STUDIO_CLIENT_KEY_PATH` взаимоисключающие.
  - `API_STUDIO_TLS_INSECURE=true` — отключает валидацию TLS (не рекомендуется, только для диагностики).
- Если CLI запущен в окружении, где не подхватывается `PATH`, используйте абсолютный путь к Python из venv:
  - `command: "/absolute/path/to/ApiStudioMCP/.venv/bin/python"`
- Если нужен корпоративный прокси, задайте в `env`:
  - `HTTPS_PROXY`, `https_proxy`, `NO_PROXY`, `no_proxy`.
- Для Basic Auth в настройках MCP:
  - `API_STUDIO_BASIC_USER` и `API_STUDIO_BASIC_PASSWORD`.
  - Либо заранее собранный header в `API_STUDIO_AUTH_HEADER` (например `Basic abcdef...`).
