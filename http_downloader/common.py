import time

import httpx


URLS = [f"https://picsum.photos/seed/{index}/800/600" for index in range(20)]
TIMEOUT = 10.0


def timed(label, function, *args):
    start = time.perf_counter()
    result = function(*args)
    print(f"{label}: {time.perf_counter() - start:.2f} с")
    return result


async def fetch(client: httpx.AsyncClient, url: str) -> int:
    response = await client.get(url)
    response.raise_for_status()
    return response.status_code
