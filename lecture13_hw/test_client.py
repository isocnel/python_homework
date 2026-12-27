import asyncio

import client


def test_limit(monkeypatch):
    current = 0
    maximum = 0

    async def counting_api(request_id):
        nonlocal current, maximum
        current += 1
        maximum = max(maximum, current)
        await asyncio.sleep(0.01)
        current -= 1
        return {"id": request_id}

    monkeypatch.setattr(client, "fake_api", counting_api)
    asyncio.run(client.main())
    assert maximum <= 5


def test_retry(monkeypatch):
    calls = 0

    async def flaky_api(request_id):
        nonlocal calls
        calls += 1
        if calls < 3:
            raise ConnectionError("ошибка")
        return {"id": request_id}

    monkeypatch.setattr(client, "fake_api", flaky_api)

    async def run():
        return await client.fetch_with_retry(1, asyncio.Semaphore(5))

    result, retries = asyncio.run(run())
    assert result == {"id": 1}
    assert retries == 2
