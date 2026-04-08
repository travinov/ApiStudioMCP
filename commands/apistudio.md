Выполните быстрый preflight для ApiStudio MCP и покажите статус.

Порядок:

1. Убедитесь, что доступны MCP tools `health_check` и `api_studio_get`.
2. Вызовите `health_check`.
3. Если `health_check.ok=false`, завершите с кратким диагнозом и следующим шагом.
4. Если `health_check.ok=true`, вызовите `api_studio_get(path="/api/v1/projects")`.
5. Если `/api/v1/projects` вернул 404, попробуйте `api_studio_get(path="/v1/projects")`.
6. Покажите результат в сжатом виде:
   - статус health;
   - какой endpoint проектов сработал;
   - число проектов (если есть).

Не печатайте длинные сырые JSON-дампы без необходимости.
