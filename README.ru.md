<div align="center">

<a href="https://github.com/oviron/slack-personal-mcp"><img src="https://raw.githubusercontent.com/oviron/oviron/main/brand/banner-slack-personal-mcp.jpg" alt="slack-personal-mcp: MCP-сервер, который работает в Slack с вашим личным токеном" width="100%"></a>

[English](README.md) · **Русский**

<p>
  <a href="https://github.com/oviron/slack-personal-mcp/releases/latest"><img src="https://img.shields.io/github/v/release/oviron/slack-personal-mcp?style=flat-square&color=F26BA8&logo=github" alt="Последний релиз"></a>
  <a href="https://github.com/oviron/slack-personal-mcp/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/oviron/slack-personal-mcp/ci.yml?branch=main&style=flat-square&logo=githubactions&logoColor=white&label=CI" alt="Состояние CI"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-162B3D?style=flat-square&logo=python&logoColor=white" alt="Python 3.10 или новее">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/oviron/slack-personal-mcp?style=flat-square&color=2B6CB0" alt="Лицензия MIT"></a>
</p>

</div>

# slack-personal-mcp

[MCP](https://modelcontextprotocol.io)-сервер, с которым ИИ-агент работает в Slack по вашему
личному токену (`xoxp-`). Сообщения, файлы, реакции и смена статуса приходят от вас, без пометки
«через приложение», которую добавляет токен бота. Сервер работает на вашем компьютере через
stdio.

Он для тех, кому нужен свой токен на своей машине.
[Официальный MCP-сервер Slack](https://docs.slack.dev/ai/slack-mcp-server) устроен иначе: это
облачный сервис с OAuth и одобрением администратора.

**Статус:** бета. Нужен Python 3.10 или новее; работает на macOS, Linux и Windows (CI проверяет
Linux и Windows).

## Пример

> **Вы:** Какое последнее сообщение в #releases? Ответь в треде, что я посмотрел заметки и
> исправил две опечатки.

Агент читает канал через `slack_read_channel`:

```json
{"messages": [{"ts": "1729612345.123456", "text": "Can you review the release notes?",
  "time": "2024-10-22T15:52:25.123456+00:00", "user_id": "U0456", "user_name": "jane"}],
 "next_cursor": "", "has_more": false}
```

и, когда вы одобрите вызов в клиенте, отвечает от вашего имени через `slack_send_message`:

```json
{"workspace": "acme", "channel_id": "C0123ABCD", "thread_ts": "1729612345.123456",
 "text": "Reviewed, two typos fixed."}
```

Текст с приметами ИИ, например с длинным тире, сервер не отправит
(см. [Проверка стиля](#проверка-стиля)):

```text
REFUSED - rewrite the text before sending.
ERRORS (must fix):
  - typography at [9:10]: '—'; em dash (—) -> use "-" or split the sentence
```

Workspace, люди и id вымышлены, ответы сервера настоящие.

## Что сервер читает и что меняет

Сервер видит то же, что ваш токен: доступные вам каналы, приватные каналы и личные сообщения,
где вы участвуете, файлы, людей и поиск, в пределах прав (scopes), которые вы дали
Slack-приложению. По умолчанию он может и писать: отправлять, править и удалять ваши сообщения,
ставить реакции и статус, двигать отметку прочитанного, загружать и скачивать файлы. Сузить это
можно двумя настройками:

| Настройка | Что даёт |
|---|---|
| `SLACK_READ_ONLY=1` | Остаются только 19 инструментов чтения. 11 инструментов, которые меняют Slack или локальные файлы, не регистрируются вовсе |
| `SLACK_WRITE_CHANNELS=C0123ABCD,U0456EFGH` | Писать можно только в перечисленные каналы и людям; остальное отклоняется до запроса в Slack. Не действует на `slack_set_status` и `slack_download_file`: у них нет адресата |

Кроме того, всегда:

- Каждый инструмент, который обращается к Slack, требует явно назвать `workspace`, поэтому
  чтение или отправка не попадут по умолчанию не в тот workspace.
- Править и удалять можно только свои сообщения, даже если у вас токен администратора.
- Файлы загружаются и скачиваются только внутри домашней и временных папок (или
  `SLACK_FILE_ROOTS`). Скрытые файлы вроде `.env` и `~/.ssh` недоступны.
- Отправка, которая оборвалась на полпути, вслепую не повторяется: ошибка скажет, что итог
  неизвестен.

Разрешение на вызов инструмента спрашивает MCP-клиент, а не этот сервер. У инструментов есть
пометки «только чтение» и «разрушающее действие», поэтому клиент может спрашивать только про
запись. Не отключайте подтверждение для записи и загрузки файлов. Ответы инструментов получают
ваш MCP-клиент и языковая модель, с которой он работает.

## Установка

Нужны [uv](https://docs.astral.sh/uv/) и git.

### 1. Создайте Slack-приложение и получите токен

Для каждого workspace нужно своё приложение.

1. На <https://api.slack.com/apps> выберите **Create New App**, затем **From an app manifest**,
   укажите workspace и вставьте [`slack-app-manifest.yaml`](slack-app-manifest.yaml).
2. Нажмите **Install to Workspace**. Если в workspace приложения одобряет администратор,
   сначала понадобится его согласие.
3. Скопируйте **User OAuth Token** (`xoxp-...`) со страницы **OAuth & Permissions**.

Манифест запрашивает все права, которые нужны инструментам. Лишние уберите до установки:
соответствующие инструменты тогда ответят `missing_scope`. Права каждого инструмента перечислены
в [docs/tools.md](docs/tools.md) (на английском). `channels:write` и `groups:write` нужны только
для `slack_mark_read`, но они разрешают и управление каналами, поэтому без надобности их не
оставляйте.

### 2. Сохраните токен

```bash
mkdir -p ~/.config/slack-personal-mcp
touch ~/.config/slack-personal-mcp/.env
chmod 600 ~/.config/slack-personal-mcp/.env
```

Запишите в этот файл по строке на workspace:

```dotenv
SLACK_USER_TOKEN_ACME=xoxp-...
SLACK_USER_TOKEN_SIDE_PROJECT=xoxp-...
```

Часть имени после `SLACK_USER_TOKEN_` становится псевдонимом workspace: строчными буквами и с
`-` вместо `_`. Здесь получатся `acme` и `side-project`. Туда же можно записать
`SLACK_READ_ONLY` и другие [настройки](#настройка).

### 3. Добавьте сервер в свой MCP-клиент

**Claude Code**

```bash
claude mcp add --scope user --env SLACK_ENV_FILE="$HOME/.config/slack-personal-mcp/.env" --transport stdio slack-personal -- \
  uvx --from git+https://github.com/oviron/slack-personal-mcp@v0.3.1 slack-personal-mcp
```

**Claude Desktop** (Settings → Developer → Edit Config, `claude_desktop_config.json`) и
**Cursor** (`~/.cursor/mcp.json` или `.cursor/mcp.json` в проекте)

```json
{
  "mcpServers": {
    "slack-personal": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/oviron/slack-personal-mcp@v0.3.1",
        "slack-personal-mcp"
      ],
      "env": { "SLACK_ENV_FILE": "/absolute/path/to/.config/slack-personal-mcp/.env" }
    }
  }
}
```

**Codex** (`~/.codex/config.toml`)

```toml
[mcp_servers.slack-personal]
command = "uvx"
args = ["--from", "git+https://github.com/oviron/slack-personal-mcp@v0.3.1", "slack-personal-mcp"]
env = { SLACK_ENV_FILE = "/absolute/path/to/.config/slack-personal-mcp/.env" }
```

Путь в `SLACK_ENV_FILE` должен быть абсолютным или начинаться с `~`. Если клиент не находит
`uvx`, укажите в `command` полный путь к нему (`which uvx`).

### 4. Проверьте

Перезапустите клиент и попросите перечислить ваши workspace в Slack. `slack_list_workspaces`
покажет, чей токен стоит за каждым псевдонимом:

```json
{"workspaces": [{"workspace": "acme", "configured": true, "team": "Acme", "team_id": "T0123",
  "url": "https://acme.slack.com/", "user": "jane", "user_id": "U0456"}]}
```

<details>
<summary>Запуск из клона</summary>

```bash
git clone https://github.com/oviron/slack-personal-mcp
cd slack-personal-mcp
uv sync
cp .env.example .env
chmod 600 .env
```

Впишите токены в этот `.env`: шаблон пустой, а в `~/.config/slack-personal-mcp` `server.py` не
заглядывает. Если тот файл уже заполнен, скопируйте его сюда вместо `.env.example` или укажите
путь к нему в `SLACK_ENV_FILE`.

В конфиге клиента укажите `/path/to/slack-personal-mcp/.venv/bin/python` в `command` (на Windows
`.venv\Scripts\python.exe`) и `/path/to/slack-personal-mcp/server.py` единственным аргументом в
`args`. `server.py` читает `.env` рядом с собой, git этот файл игнорирует.

</details>

## Инструменты

30 инструментов: 19 читают, 11 что-то меняют.

| | Чтение | Изменение |
|---|---|---|
| Сообщения | `slack_read_channel`, `slack_read_thread`, `slack_unread`, `slack_get_permalink`, `slack_get_reactions`, `slack_list_scheduled` | `slack_send_message`, `slack_edit_message`, `slack_delete_message`, `slack_schedule_message`, `slack_cancel_scheduled`, `slack_add_reaction`, `slack_remove_reaction`, `slack_mark_read` |
| Поиск | `slack_search_messages`, `slack_search` | |
| Люди и каналы | `slack_find_user`, `slack_find_channel`, `slack_user_info`, `slack_channel_info`, `slack_list_usergroups` | `slack_set_status` |
| Файлы и canvas | `slack_file_info`, `slack_list_files`, `slack_read_canvas` | `slack_upload_file`, `slack_download_file` |
| Прочее | `slack_list_workspaces`, `slack_list_emoji`, `slack_lint` | |

Аргументы и права каждого инструмента, а также подробности про отправку, страницы, файлы, имена
и поиск описаны в [docs/tools.md](docs/tools.md) (на английском).

## Проверка стиля

Сообщения, правки, статусы, комментарии к файлам и их заголовки проверяются до отправки:

- **Не отправляются:** типографика, по которой узнают ИИ (длинное и среднее тире, символ
  многоточия, фигурные кавычки и «ёлочки», неразрывный пробел, маркер списка), и шаблонные
  фразы ИИ, на английском и русском.
- **Не отправляются без `allow_promise=true`:** конкретные обещания и сроки, например «I will
  send it by Friday».

Код, ссылки, упоминания и цитаты не проверяются. `slack_lint` проверяет черновик без отправки.
`SLACK_STYLE_GATE=off` отключает проверку.

## Канал Claude Code

Сервер умеет и сам передавать сообщения Slack от перечисленных вами людей в открытую сессию
Claude Code, как [канал](https://code.claude.com/docs/en/channels-reference). Без запуска с
`--channel` это выключено, и нужен отдельный токен приложения (App-Level Token, `xapp-`).
Настройка, состав сообщений и ограничения доставки описаны в
[docs/claude-code-channel.md](docs/claude-code-channel.md) (на английском).

## Настройка

Переменные задаются в `env` клиента или в файле; переменные окружения важнее файла.

| Переменная | Значение |
|---|---|
| `SLACK_USER_TOKEN_<ALIAS>` | Личный токен (`xoxp-`) для одного workspace |
| `SLACK_ENV_FILE` | Файл с токенами и любыми из этих настроек. При запуске из клона по умолчанию `.env` рядом с `server.py`; пустое значение не читает ничего |
| `SLACK_READ_ONLY` | `1` убирает все инструменты, которые меняют Slack или локальные файлы |
| `SLACK_WRITE_CHANNELS` | Id через запятую (`C...`, `D...`, `U...`), куда можно писать; для личных сообщений по id человека нужен именно его `U...`; без переменной можно писать куда угодно |
| `SLACK_FILE_ROOTS` | Папки через `:` (на Windows через `;`), откуда загружаются и куда скачиваются файлы; по умолчанию домашняя и временные |
| `SLACK_STYLE_GATE` | `off` отправляет без проверки стиля (по умолчанию включена) |
| `SLACK_APP_TOKEN_<ALIAS>` | Токен приложения (`xapp-`), только для канала Claude Code |

## Ограничения

- В API Slack нет общего списка непрочитанного, как в приложении. `slack_unread` смотрит только
  названные вами каналы и переписки.
- `slack_search` использует Real-time Search, который есть не в каждом workspace.
  `slack_search_messages` ищет обычным способом.
- Не включайте ротацию токенов; в манифесте стоит `token_rotation_enabled: false`. С ротацией
  Slack выдаёт токены `xoxe.xoxp-` на 12 часов, этот сервер их не обновляет, а выключить
  ротацию обратно Slack не даёт. Такое приложение придётся заменить новым.
- Не раздавайте одно приложение другим workspace, создавайте отдельное для каждого. На
  внутреннее приложение не действуют
  [лимиты Slack от мая 2025 года](https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps)
  для распространяемых приложений (один вызов `conversations.history` в минуту).

## Обновление и удаление

**Обновление:** замените тег в конфиге клиента (`@v0.3.1`) на более новый из
[релизов](https://github.com/oviron/slack-personal-mcp/releases) и перезапустите клиент. В клоне
выполните `git pull` и `uv sync`. Если новой версии нужны новые права, добавьте их в
Slack-приложение, переустановите его и замените токен. Что изменилось, написано в
[CHANGELOG.md](CHANGELOG.md).

**Удаление:** `claude mcp remove slack-personal`, `codex mcp remove slack-personal` или удалите
запись из JSON клиента. Затем удалите токены отовсюду, куда их записали:
`~/.config/slack-personal-mcp`, `.env` в клоне, ваш файл из `SLACK_ENV_FILE` или переменные
окружения.
Отправленные сообщения остаются в Slack, скачанные файлы в `~/Downloads/slack`.

**Отзыв токена:** удаление сервера токен не отзывает. Отзовите доступ приложения в Slack, как
описано в
[справке Slack](https://slack.com/help/articles/360003125231-Remove-apps-and-custom-integrations-from-your-workspace),
или вызовите [`auth.revoke`](https://docs.slack.dev/reference/methods/auth.revoke) с этим
токеном.

## Если что-то не работает

| Ошибка | Что делать |
|---|---|
| `Unknown Slack workspace ...; choose one of: none set` | Токены не загрузились: проверьте, что путь в `SLACK_ENV_FILE` абсолютный (или начинается с `~`) и ведёт к нужному файлу |
| `missing_scope` | Добавьте названное в ошибке право в **User Token Scopes**, переустановите приложение, замените токен |
| `not_in_channel` | Сначала вступите в канал в Slack |
| `channel_not_found` | Проверьте id; в приватном канале или переписке нужно участвовать |
| `invalid_auth`, `token_revoked`, `account_inactive` | Создайте новый личный токен и замените его в `.env` |
| `token_expired` | Включена ротация токенов, и выключить её нельзя: создайте новое приложение из манифеста и возьмите его токен |
| `not_allowed_token_type` | Нужен личный токен (`xoxp-`), а не токен бота |
| `ratelimited` | Сервер уже ждал `Retry-After` в пределах 30 секунд; повторите позже |
| `it may have been applied. Check Slack before retrying` | Отправка оборвалась, когда запрос уже ушёл, и не повторялась; прежде чем слать снова, посмотрите канал |
| `Slack channel off` в журнале MCP | Проверьте `SLACK_APP_TOKEN_<ALIAS>`, Socket Mode и событие `message.im`; в строке сказано, что не сработало |
| `feature_not_enabled` от `slack_search` | В этом workspace нет Real-time Search; используйте `slack_search_messages` |

Изменения в коде и `.env` вступают в силу, когда клиент перезапускает сервер.

## Разработка

```bash
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pytest -q      # без сети, на поддельном API Slack
```

`tests/test_docs.py` падает, если [docs/tools.md](docs/tools.md) разошёлся с инструментами или
манифестом либо версия в README устарела.

Релизы отмечаются тегами git; в PyPI и MCP Registry пакет не публикуется. Для релиза поднимите версию в
`pyproject.toml`, `src/slack_personal_mcp/__init__.py` и обоих README, выполните `uv lock`,
обновите `CHANGELOG.md`, влейте изменения, поставьте тег `vX.Y.Z` на `main` и создайте релиз на
GitHub.

[Участие в разработке](https://github.com/oviron/.github/blob/main/CONTRIBUTING.md) ·
[Безопасность](https://github.com/oviron/.github/blob/main/SECURITY.md)

## Связанные проекты

- [zerro-mcp](https://github.com/oviron/zerro-mcp): бюджет по конвертам Zerro поверх Дзен-мани
- [yandex-station-mcp](https://github.com/oviron/yandex-station-mcp): речь и команды для Яндекс Станций
- [xiaomi-cloud-mcp](https://github.com/oviron/xiaomi-cloud-mcp): устройства Xiaomi Mi Home через облако
- [tuya-sharing-mcp](https://github.com/oviron/tuya-sharing-mcp): устройства Tuya из Smart Life и Tuya Smart

## Лицензия

[MIT](LICENSE). Это независимый проект, не связанный с компанией Slack и не одобренный ею.
