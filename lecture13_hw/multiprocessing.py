import time
import os
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def count_primes(start, end):
    count = 0
    for num in range(start, end):
        if num < 2:
            continue
        prime = True
        for i in range(2, int(num ** 0.5) + 1):
            if num % i == 0:
                prime = False
                break
        if prime:
            count += 1
    return count

N = 5_000_000
start = time.time()
result = count_primes(0, N)
end = time.time()
print('Последовательно:', result)
print('Время:', round(end - start, 2), 'секунд')

def make_chunks(N, parts):
    chunks = []
    step = N // parts
    for i in range(parts):
        start = i * step
        end = (i + 1) * step
        if i == parts - 1:
            end = N
        chunks.append((start, end))
    return chunks

def count_with_threads(N, workers, parts):
    chunks = make_chunks(N, parts)
    results = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        for start, end in chunks:
            results.append(executor.submit(count_primes, start, end))
    total = 0
    for future in results:
        total += future.result()
    return total

def count_with_processes(N, workers, parts):
    chunks = make_chunks(N, parts)
    results = []
    with ProcessPoolExecutor(max_workers=workers) as executor:
        for start, end in chunks:
            results.append(executor.submit(count_primes, start, end))
    total = 0
    for future in results:
        total += future.result()
    return total

N = 5_000_000
if __name__ == "__main__":
    print('Последовательный способ')
    start = time.time()
    answer = count_primes(0, N)
    end = time.time()
    print('Результат:', answer)
    print('Время:', round(end - start, 2), 'секунд')

    workers_list = [2, 4, os.cpu_count()]
    for workers in workers_list:
        start = time.time()
        result = count_with_threads(N, workers, 100)
        end = time.time()
        print('Потоки:', workers, 'Время:', round(end - start, 2), 'секунд')

    for workers in workers_list:
        start = time.time()
        result = count_with_processes(N, workers, 100)
        end = time.time()
        print('Процессы:', workers, 'Время:', round(end - start, 2), 'секунд')

assert count_primes(0, 100) == 25
assert count_primes(0, 1_000_000) == 78498

N_test = 1000

usual = count_primes(0, N_test)
threads = count_with_threads(N_test, 2, 4)
processes = count_with_processes(N_test, 2, 4)

assert usual == threads
assert usual == processes

print('Все проверки пройдены')

if __name__ == "__main__":
    for parts in [4, 100, 10000]:
        start = time.time()
        result = count_with_processes(N, os.cpu_count(), parts)
        end = time.time()
        print(
            'Частей:', parts,
            'Результат:', result,
            'Время:', round(end - start, 2), 'секунд')
