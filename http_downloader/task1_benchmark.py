"""Задание 1. Сравнение requests и httpx на тех же 20 картинках.

В этом запуске requests занял 9,71 с, а httpx с gather — 10,80 с.
Общее время gather зависит от самого медленного ответа.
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
