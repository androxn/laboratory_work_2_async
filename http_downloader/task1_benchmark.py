"""Задание 1. Синхронный цикл проводит сетевые ожидания по одному.

Асинхронный клиент проводит их конкурентно. Обе версии используют один клиент
на весь набор изображений и дожидаются тела ответа каждого запроса.
В контрольном запуске все 20 адресов скачались за 9,71 с через requests
и за 10,80 с через httpx с gather. Время конкурентной загрузки зависит от
самого медленного запроса, нагрузки на сервис и состояния сети.
"""

import asyncio

import requests

from common import TIMEOUT, URLS, timed
from task0_warmup import fast_main


def sync_main() -> list[int]:
    statuses = []
    with requests.Session() as client:
        for url in URLS:
            response = client.get(url, timeout=TIMEOUT, allow_redirects=True)
            response.raise_for_status()
            statuses.append(response.status_code)
    return statuses


if __name__ == "__main__":
    sync = timed("requests", sync_main)
    asynchronous = timed("httpx + gather", lambda: asyncio.run(fast_main()))
    print(f"Получено ответов: {len(sync)} и {len(asynchronous)}")
