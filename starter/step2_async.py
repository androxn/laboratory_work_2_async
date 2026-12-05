"""Сравнение await в цикле и одновременного запуска через gather."""
import argparse
import asyncio

from timer import print_time


async def work(n: int) -> None:
    print(f"start {n}")
    await asyncio.sleep(1)
    print(f"done {n}")


async def sequential_main() -> None:
    for n in range(1, 11):
        await work(n)


async def main() -> None:
    coroutines = [work(n) for n in range(1, 11)]
    await asyncio.gather(*coroutines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sequential", action="store_true", help="Запустить вариант 2а")
    args = parser.parse_args()
    with print_time():
        asyncio.run(sequential_main() if args.sequential else main())
