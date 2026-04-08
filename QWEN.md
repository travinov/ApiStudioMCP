# ApiStudio Extension Context

Используйте MCP server `apistudio` как основной источник действий для API Studio.

1. Проверка доступа: `health_check`.
2. GET-сценарии: `api_studio_get`.
3. POST/PUT-сценарии: сначала специализированные tools (`validate_*`, `create_spec`, `update_spec`).
4. В `api_studio_call`/`api_studio_post` передавайте `body` как объект/массив.
5. Для схем из файлов передавайте содержимое файла, а не путь.
