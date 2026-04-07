# ApiStudio MCP (Gigacode CLI)

MCP-сервер для подключения `Api Studio` к Gigachat CLI через `stdio`.

## 1) Установка (корпоративный ноутбук)

```bash
source ~/.zshrc # так как я использую это окружение 
git clone https://github.com/travinov/ApiStudioMCP.git
cd ApiStudioMCP

/Users/travinov-sv/.local/bin/python3 -m venv .venv
source .venv/bin/activate
UV_HTTP_TIMEOUT=900 uv pip install --python .venv/bin/python mcp httpx cryptography
```

## 2) Минимальный settings (Basic Auth)

Добавьте сервер в `~/.gigacode/settings.json`:

```json
{
  "mcpServers": {
    "apistudio": {
      "command": "/absolute/path/to/ApiStudioMCP/.venv/bin/python",
      "args": ["-m", "apistudio_mcp"],
      "timeout": 60000,
      "trust": true,
      "env": {
        "API_STUDIO_BASE_URL": "<APISTUDIO_BASE_URL>",
        "API_STUDIO_BASIC_USER": "<SIGMA_LOGIN>",
        "API_STUDIO_BASIC_PASSWORD": "<SIGMA_PASSWORD>",
        "PYTHONPATH": "/absolute/path/to/ApiStudioMCP"
      }
    }
  }
}
```

## 3) Проверка

После перезапуска CLI выполните:

```text
api_studio_call(method="POST", path="/api/xsd/validate", headers={"Content-Type":"application/json"}, body={"body":"<xs:schema xmlns:xs=\"http://www.w3.org/2001/XMLSchema\"></xs:schema>"})
```

Ожидаемо: `status_code = 200`.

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
- Для `api_studio_call/post/put/patch` параметр `body` можно передавать как объект/массив или как JSON-строку.
- При ошибках сеть/HTTP сервер возвращает структурированный объект с `ok: false`.
- Формат совместим с MCP stdio и может использоваться в Gemini CLI/Gigacode CLI.
- В корпоративной среде для стабильности обычно нужен `timeout: 60000` в `mcpServers.apistudio`.
- Если CLI запущен в окружении, где не подхватывается `PATH`, используйте абсолютный путь к Python из venv:
  - `command: "/absolute/path/to/ApiStudioMCP/.venv/bin/python"`
- Если нужен корпоративный прокси, задайте в `env`:
  - `HTTPS_PROXY`, `https_proxy`, `NO_PROXY`, `no_proxy`.
- Для Basic Auth в настройках MCP используйте:
  - `API_STUDIO_BASIC_USER`
  - `API_STUDIO_BASIC_PASSWORD`
