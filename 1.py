import time
import math
import random


def is_prime_1(n):
    #от 2 до N
    ops = 0
    for i in range(2, n):
        ops += 1
        if n % i == 0:
            return False, ops
    return True, ops


def is_prime_2(n):
    #от 2 до N (нечетные)
    ops = 1
    if n > 2 and n % 2 == 0:
        return False, ops

    for i in range(3, n, 2):
        ops += 1
        if n % i == 0:
            return False, ops
    return True, ops


def is_prime_3(n):
    #от 2 до sqrt(N)
    ops = 0
    limit = int(math.sqrt(n))
    for i in range(2, limit + 1):
        ops += 1
        if n % i == 0:
            return False, ops
    return True, ops


def is_prime_4(n):
    #от 2 до sqrt(N) (нечетные)
    ops = 1
    if n > 2 and n % 2 == 0:
        return False, ops

    limit = int(math.sqrt(n))
    for i in range(3, limit + 1, 2):
        ops += 1
        if n % i == 0:
            return False, ops
    return True, ops


def generate_random_primes(count, min_val, max_val):
    primes = set()
    while len(primes) < count:
        num = random.randint(min_val, max_val)
        is_prime, _ = is_prime_4(num)
        if is_prime:
            primes.add(num)
    return sorted(list(primes))


def main():
    n_elements = 6
    test_data = generate_random_primes(n_elements, 1000, 3000000)

    print(f"{'N':<9} | {'Алгоритм':<23} | {'Время (с)':<10} | {'Операций':<9} | {'Теор. сложн.'}")
    print("-" * 76)

    for n in test_data:
        funcs = [
            ("2..N", is_prime_1, "O(N)"),
            ("2..N (нечетные)", is_prime_2, "O(N/2)"),
            ("2..sqrt(N)", is_prime_3, "O(sqrt(N))"),
            ("2..sqrt(N) (нечетные)", is_prime_4, "O(sqrt(N)/2)")
        ]

        for name, func, theor in funcs:
            start = time.perf_counter()
            res, ops = func(n)
            end = time.perf_counter()

            elapsed = end - start
            print(f"{n:<9} | {name:<23} | {elapsed:<10.6f} | {ops:<9} | {theor}")

        print("-" * 76)

main()