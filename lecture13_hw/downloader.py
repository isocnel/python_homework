import random
import time
from concurrent.futures import ThreadPoolExecutor

def fetch(url):
    time.sleep(random.uniform(0.1, 0.5))
    if random.random() < 0.1:
        raise ConnectionError(f"не удалось загрузить {url}")
    return len(url) * 100

def download_all(urls, max_workers):
    results = {}
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {}
        for url in urls:
            futures[executor.submit(fetch, url)] = url
        for future in futures:
            url = futures[future]
            try:
                results[url] = future.result()
            except Exception as e:
                results[url] = f"error: {e}"

    return results

urls = []

for i in range(50):
    urls.append(f"https://site{i}.com")
workers = [1, 5, 20, 50]
for count in workers:
    start = time.time()
    download_all(urls, count)
    end = time.time()

    print(count, 'потоков:', round(end - start, 2), 'секунд')

def test_success(monkeypatch):
    def fake_fetch(url):
        return 100
    monkeypatch.setattr(__name__ + '.fetch', fake_fetch)
    result = download_all(['site1', 'site2'], 2)

    assert result == {
        'site1': 100,
        'site2': 100
    }

def test_error(monkeypatch):
    def fake_fetch(url):
        if url == 'site2':
            raise ConnectionError('ошибка загрузки')
        return 100
    monkeypatch.setattr(__name__ + '.fetch', fake_fetch)
    result = download_all(['site1', 'site2'], 2)
    assert result['site1'] == 100
    assert result['site2'] == 'error: ошибка загрузки'

def test_all_urls(monkeypatch):
    def fake_fetch(url):
        return len(url) * 100
    monkeypatch.setattr(__name__ + '.fetch', fake_fetch)
    urls = ['site1', 'site2', 'site3']
    result = download_all(urls, 2)
    assert len(result) == 3
    assert all(url in result for url in urls)

class FakeMonkeypatch:
    def setattr(self, name, value):
        globals()['fetch'] = value


monkeypatch = FakeMonkeypatch()

test_success(monkeypatch)
test_error(monkeypatch)
test_all_urls(monkeypatch)

print('Все тесты пройдены')
