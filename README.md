# Клубное расписание и статистика ВШЭ

MCP-сервер для студентов ПМИ. Находит аудиторию клуба по идентификатору. Показывает пороги GPA, распределение оценок за экзамены и коллоквиумы, средние баллы по принимающим. Данные об оценках хранятся в `stats.json`.

## Первый терминал PowerShell

При первом запуске из папки проекта установи зависимости.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Запусти сервер и оставь терминал открытым.

```powershell
.\.venv\Scripts\python.exe server.py --host 127.0.0.1 --port 8000
```

## Второй терминал PowerShell

```powershell
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$url = "http://127.0.0.1:8000/mcp"
$headers = @("-H", "Content-Type: application/json", "-H", "Accept: application/json, text/event-stream")

'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"student","version":"1"}}}' | curl.exe -sS $url @headers --data-binary "@-"
'{"jsonrpc":"2.0","method":"notifications/initialized"}' | curl.exe -i $url @headers --data-binary "@-"
'{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | curl.exe -sS $url @headers --data-binary "@-"
'{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ping","arguments":{}}}' | curl.exe -sS $url @headers --data-binary "@-"
```

Для `notifications/initialized` ожидается HTTP 202 без тела, для `ping` — `pong`.

## В какой аудитории собирается клуб «Орбита»?

```powershell
'{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}' | curl.exe -i $url @headers --data-binary "@-"
'{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"67"}}}' | curl.exe -i $url @headers --data-binary "@-"
'{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}}}' | curl.exe -i $url @headers --data-binary "@-"
```

Для `orbit` сервер возвращает `Б-204`. Для `67` и `ORBIT` ответ одинаковый — `Клуб не найден`. Регистр важен. В `schedule.json` также есть день и время встречи. Инструмент возвращает только аудиторию.

## Как сдали первый экзамен по матанализу на основном потоке ПМИ в 2025/26?

Сначала запроси список экзаменов. В нём первый экзамен по матанализу идёт под номером 1.

```powershell
'{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"hse","arguments":{"section":2}}}' | curl.exe -sS $url @headers --data-binary "@-" | ConvertFrom-Json | ForEach-Object { $_.result.content[0].text }
```

Передай номер экзамена и год начала учебного года.

```powershell
'{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"hse","arguments":{"section":2,"number":1,"year":2025}}}' | curl.exe -sS $url @headers --data-binary "@-" | ConvertFrom-Json | ForEach-Object { $_.result.content[0].text }
```

Начало ответа сервера

```text
Матанализ · ПМИ, основной · экзамен 1 · 2025/2026

Записей — 253. Среднее — 5,59. Медиана — 5,45.
```

Для главного меню передай пустой объект `{}` в `arguments`. Для рейтинга используй `{"section":1,"year":2025}`, для списка коллоквиумов — `{"section":3}`. В терминале запросы передаются через JSON-RPC. Для вопросов обычным языком подключи к ассистенту адрес `http://127.0.0.1:8000/mcp`.

## Запуск через Docker

Вместо запуска Python в первом терминале можно выполнить

```powershell
docker build -t iprmccphw .
docker run --rm -p 127.0.0.1:8000:8000 iprmccphw
```
