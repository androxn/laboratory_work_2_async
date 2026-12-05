"""Задание 0. В цикле с await следующий GET начинается после ответа на предыдущий.

gather запускает двадцать корутин сразу, поэтому сетевые ожидания перекрываются.
Оба запуска следуют редиректам Picsum и загружают содержимое изображения.
Контрольный запуск 20 URL занял 10,95 с с циклом и 6,47 с с gather.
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
