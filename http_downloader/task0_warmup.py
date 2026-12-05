"""Задание 0. В цикле каждый запрос ждёт предыдущий.

С gather ожидания идут одновременно. Для 20 картинок вышло 10,95 с
в цикле и 6,47 с с gather. Оба варианта переходят по редиректам.
"""

import asyncio

import httpx

from common import TIMEOUT, URLS, fetch, timed


async def slow_main() -> list[int]:
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True) as client:
        statuses = []
        for url in URLS:
            statuses.append(await fetch(client, url))
        return statuses


async def fast_main() -> list[int]:
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True) as client:
        return await asyncio.gather(*(fetch(client, url) for url in URLS))


if __name__ == "__main__":
    slow = timed("await в цикле", lambda: asyncio.run(slow_main()))
    fast = timed("gather", lambda: asyncio.run(fast_main()))
    print(f"Получено ответов: {len(slow)} и {len(fast)}")
