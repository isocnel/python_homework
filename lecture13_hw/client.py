import asyncio
import random
import time


async def fake_api(request_id):
    delay = random.uniform(0.1, 2.0)
    await asyncio.sleep(delay)
    if random.random() < 0.1:
        raise ConnectionError(f"запрос {request_id}: сервер вернул 500")
    return {"id": request_id, "delay": round(delay, 2)}


async def fetch_with_retry(request_id, semaphore):
    """Возвращает (ответ или None, число повторов)."""
    pauses = [0.1, 0.2, 0.4]
    for attempt in range(4):
        try:
            async with semaphore:
                result = await asyncio.wait_for(fake_api(request_id), timeout=1)
            return result, attempt
        except (ConnectionError, asyncio.TimeoutError):
            # пауза вне семафора, чтобы не занимать место
            if attempt < 3:
                await asyncio.sleep(pauses[attempt])
    return None, 3


async def main():
    start = time.time()
    semaphore = asyncio.Semaphore(5)
    tasks = []
    for i in range(50):
        tasks.append(fetch_with_retry(i, semaphore))
    results = await asyncio.gather(*tasks)

    success = 0
    failed = 0
    retries = 0
    for result, count in results:
        if result is None:
            failed += 1
        else:
            success += 1
        retries += count

    total_time = time.time() - start
    print(f"Успешных: {success}")
    print(f"Упало окончательно: {failed}")
    print(f"Всего повторов: {retries}")
    print(f"Общее время: {total_time:.2f} с")
    return success, failed, retries


if __name__ == "__main__":
    asyncio.run(main())
