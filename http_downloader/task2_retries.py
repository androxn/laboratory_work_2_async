"""Задание 2. Повторы и раздельный результат для каждого URL.

Сетевые ошибки, истечение таймаута и временные ответы сервера допускают
ещё две попытки с паузами 1 и 2 секунды. gather сохраняет исключения отдельных
корутин, поэтому отказ одного адреса оставляет результаты остальных.
Измерение заняло 28,92 с. Успели загрузиться 20 изображений, а два
проверочных адреса вернули HTTP 503 через прокси и таймаут чтения.
"""

import asyncio

import httpx

from common import URLS, timed


FAILED_URLS = ["https://no-such-site.invalid", "https://httpbin.org/delay/10"]
RETRYABLE_STATUSES = {408, 429, 500, 502, 503, 504}
ATTEMPTS = 3
TIMEOUT = 5.0


async def robust_fetch(client: httpx.AsyncClient, url: str) -> int:
    for attempt in range(1, ATTEMPTS + 1):
        try:
            response = await client.get(url, timeout=TIMEOUT)
            response.raise_for_status()
            return response.status_code
        except httpx.HTTPStatusError as error:
            if attempt == ATTEMPTS or error.response.status_code not in RETRYABLE_STATUSES:
                raise
        except httpx.RequestError:
            if attempt == ATTEMPTS:
                raise
        await asyncio.sleep(2 ** (attempt - 1))


async def robust_main(
    urls: list[str] | None = None,
) -> tuple[list[tuple[str, int]], list[tuple[str, str]]]:
    if urls is None:
        urls = URLS + FAILED_URLS
    async with httpx.AsyncClient(follow_redirects=True) as client:
        outcomes = await asyncio.gather(
            *(robust_fetch(client, url) for url in urls),
            return_exceptions=True,
        )

    results = []
    errors = []
    for url, outcome in zip(urls, outcomes, strict=True):
        if isinstance(outcome, Exception):
            errors.append((url, f"{type(outcome).__name__}: {outcome}"))
        elif isinstance(outcome, BaseException):
            raise outcome
        else:
            results.append((url, outcome))
    return results, errors


if __name__ == "__main__":
    results, errors = timed("Загрузка с повторами", lambda: asyncio.run(robust_main()))
    print(f"Успешно: {len(results)}, ошибок: {len(errors)}")
    for url, error in errors:
        print(f"{url} — {error}")
