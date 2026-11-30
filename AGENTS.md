# Работа с CMS Shortcodes

Модуль устанавливается как `modules/cms_shortcodes` в ERGO MS. Перед правками проверьте ветку и рабочее дерево. Миграции и браузерные проверки разработки выполняйте на отдельной базе PostgreSQL.

- `api/` содержит Django API, проверку права `cms_shortcodes.manage`, сохранение блоков и публикацию.
- `client/js/` объявляет точки подключения к оболочке. `client/src/` содержит Vue-редактор и общий рендерер.
- Поведение публикации описано в [BEHAVIOR.md](BEHAVIOR.md). Инструкции для пользователей и команды приведены в [README.md](README.md).

Запускайте из корня ERGO MS: `ergoms api test modules.cms_shortcodes.api`, `ergoms npm run build:remote -- --module=cms_shortcodes` и `ergoms core-rules-check`. При изменении публичных маршрутов проверяйте администрирование и открытие публикации в анонимном сеансе.
