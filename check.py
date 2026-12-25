import asyncio
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


def check_table(text, year):
    assert str(year) in text.splitlines()[0]
    total = int(text.split("Записей — ")[1].split(".")[0])
    rows = [line.split("|") for line in text.splitlines() if line.startswith("|")]
    counts = 0
    percent = 0
    for row in rows[2:14]:
        counts += int(row[2])
        percent += float(row[3].strip().strip("%").replace(",", "."))
    assert counts == total
    assert abs(percent - 100) < 0.1


async def check(client):
    info = await client.initialize()
    print(info.serverInfo.name, "· MCP", info.protocolVersion)
    tools = await client.list_tools()
    assert [tool.name for tool in tools.tools] == ["hse"]
    calls = 0

    async def ask(**args):
        nonlocal calls
        result = await client.call_tool("hse", args)
        assert not result.isError, args
        text = result.content[0].text
        assert text == result.structuredContent["result"], args
        calls += 1
        return text

    assert "Что посмотреть" in await ask()
    for i in range(1, 4):
        assert "Выбери" in await ask(section=i)
    print("OK   Меню и выбор раздела")

    for year in range(2018, 2026):
        text = await ask(section=1, year=year)
        assert str(year) in text.splitlines()[0]
        assert text.count("| Топ-") == 25
    print("OK   Рейтинги ПМИ за 8 лет, по 25 порогов GPA")

    for year in range(2023, 2026):
        for number in range(1, 13):
            text = await ask(section=2, number=number, year=year)
            check_table(text, year)
    print("OK   36 экзаменов, численность и доли")

    for year in [2014, 2015, 2022, 2023, 2025]:
        text = await ask(section=2, number=13, year=year)
        assert str(year) in text and "Полного распределения нет" in text
    print("OK   5 сводок независимых экзаменов")

    for year in range(2023, 2026):
        for number in range(3, 17):
            if year == 2023 and number in [7, 8]:
                continue
            text = await ask(section=3, number=number, year=year)
            check_table(text, year)
    print("OK   40 коллоквиумов, численность и доли")

    for number, year in [(1, 2025), (1, 2026), (2, 2025)]:
        text = await ask(section=3, number=number, year=year)
        assert str(year) in text and "| Принимающий | Средний балл |" in text
    print("OK   3 таблицы по принимающим")

    assert "рейтинга нет" in await ask(section=1, year=2040)
    assert "Такого номера нет" in await ask(section=2, number=100, year=2025)
    assert "Выбери 2024 или 2025" in await ask(section=3, number=7, year=2023)
    print("OK   Недоступные годы и номера")
    assert calls == 99
    print("Проверено вызовов hse через MCP —", calls)


async def main():
    url = "http://127.0.0.1:8001/mcp"
    async with httpx.AsyncClient(trust_env=False) as http:
        async with streamable_http_client(url, http_client=http) as (read, write, _):
            async with ClientSession(read, write) as client:
                await check(client)


if not __debug__:
    raise SystemExit("Запустите проверку без флага -O")
asyncio.run(main())
