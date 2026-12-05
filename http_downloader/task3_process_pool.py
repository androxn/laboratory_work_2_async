"""Задание 3. Хешируем те же 20 изображений внутри цикла и в пуле процессов.

Прямой расчёт занял 0,79 с и задержал ticker. Пул закончил за 0,43 с,
а точки продолжали появляться. Все хеши совпали.
"""

import asyncio
import hashlib
from concurrent.futures import ProcessPoolExecutor
from contextlib import suppress

import httpx

from common import TIMEOUT, URLS, timed


def heavy(body: bytes) -> str:
    digest = hashlib.sha256()
    for _ in range(1000):
        digest.update(body)
    return digest.hexdigest()


async def ticker() -> None:
    while True:
        print(".", end="", flush=True)
        await asyncio.sleep(0.1)


async def download(client: httpx.AsyncClient, url: str) -> bytes:
    response = await client.get(url)
    response.raise_for_status()
    return response.content


async def download_bodies() -> list[bytes]:
    async with httpx.AsyncClient(follow_redirects=True, timeout=TIMEOUT) as client:
        return await asyncio.gather(*(download(client, url) for url in URLS))


async def cpu_main(bodies: list[bytes], *, worker_processes: bool) -> list[str]:
    pulse = asyncio.create_task(ticker())
    try:
        await asyncio.sleep(0)
        if not worker_processes:
            return [heavy(body) for body in bodies]

        loop = asyncio.get_running_loop()
        with ProcessPoolExecutor(max_workers=2) as pool:
            futures = [loop.run_in_executor(pool, heavy, body) for body in bodies]
            return await asyncio.gather(*futures)
    finally:
        pulse.cancel()
        with suppress(asyncio.CancelledError):
            await pulse
        print()


if __name__ == "__main__":
    bodies = timed("Загрузка", lambda: asyncio.run(download_bodies()))
    direct = timed("В event loop", lambda: asyncio.run(cpu_main(bodies, worker_processes=False)))
    parallel = timed("В пуле процессов", lambda: asyncio.run(cpu_main(bodies, worker_processes=True)))
    if direct != parallel:
        raise RuntimeError("Результаты расчёта хешей различаются")
    print(f"Совпали все {len(direct)} хешей.")
