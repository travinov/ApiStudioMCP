# ApiStudio MCP (Gigacode CLI / Gemini CLI)

MCP-сервер для вызова Api Studio из CLI.

Репозиторий: [https://github.com/travinov/ApiStudioMCP](https://github.com/travinov/ApiStudioMCP)

## 1) Установка MCP (корпоративный ноутбук, без сертификатов)

```bash
source ~/.zshrc
git clone https://github.com/travinov/ApiStudioMCP.git
cd ApiStudioMCP

python3 -m venv .venv
source .venv/bin/activate

UV_HTTP_TIMEOUT=900 uv pip install --python .venv/bin/python mcp httpx cryptography
```

## 2) Настройка `~/.gigacode/settings.json` (минимум, Basic Auth)

```json
{
  "mcpServers": {
    "apistudio": {
      "command": "<ABS_PATH_TO_APISTUDIO_MCP_VENV_PYTHON>",
      "args": ["-m", "apistudio_mcp"],
      "timeout": 60000,
      "trust": true,
      "env": {
        "API_STUDIO_BASE_URL": "<APISTUDIO_BASE_URL>",
        "API_STUDIO_BASIC_USER": "<SIGMA_LOGIN>",
        "API_STUDIO_BASIC_PASSWORD": "<SIGMA_PASSWORD>",
        "PYTHONPATH": "<ABS_PATH_TO_APISTUDIO_MCP_REPO>"
      }
    }
  }
}
```

Используются только нужные переменные (без TLS/cert переменных).

## 3) Проверка после перезапуска CLI

```text
health_check()
```

Если `ok=true`, проверьте POST:

```text
validate_xsd_schema(body="<xs:schema xmlns:xs=\"http://www.w3.org/2001/XMLSchema\"></xs:schema>")
```

Ожидаемо: `status_code=200`.

## 4) Extension-обертка (slash-команды поверх MCP)

В этом же репозитории добавлены extension-файлы:
- `gigacode-extension.json`
- `gemini-extension.json`
- `commands/...`

Установка extension:

```text
/extensions install https://github.com/travinov/ApiStudioMCP.git
```

или локально:

```bash
gigacode extensions link /absolute/path/to/ApiStudioMCP
```

Доступные команды:
- `/apistudio` — preflight (health + projects)
- `/apistudio:projects` — список проектов
- `/apistudio:validate-xsd <path/to/schema.xsd>`
- `/apistudio:validate-json-schema <path/to/schema.json>`
- `/apistudio:validate-openapi <path/to/openapi.yaml>`
- `/apistudio:create-spec <project_id> <path/to/openapi.yaml>`
- `/apistudio:update-spec <version_id> <path/to/openapi.yaml>`

## 5) Как вызывать для файлов из папки проекта

Примеры:

```text
/apistudio:validate-xsd ./schemas/payment.xsd
/apistudio:validate-json-schema ./schemas/payment.schema.json
/apistudio:validate-openapi ./openapi.yaml
/apistudio:create-spec 12345 ./openapi.yaml
```

## 6) Доступные MCP tools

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

## Примечания

- `path` можно передавать с `/` или без него.
- Для `api_studio_call/post/put/patch` параметр `body` допускает объект, массив, `null` или JSON-строку.
- Если CLI путается в формате `body`, используйте специализированные tools (`validate_*`, `create_spec`, `update_spec`) или slash-команды extension выше.
