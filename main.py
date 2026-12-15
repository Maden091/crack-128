"""Crack 128 Big Numbers: fastest Python factorer.

Reads N then N integers (2 .. 2**62 - 1) and prints, for each one,
its prime factors in non-decreasing order, space separated.

Strategy, cheapest test first:
  1. One gcd against the product of all primes below 1000 strips
     every small factor without a Python-level trial-division loop
     over numbers that have none.
  2. Deterministic Miller-Rabin for 64-bit inputs (the seven-base
     set that is exact below 2**64) recognises primes with the
     C-implemented three-argument pow, so a large prime costs a
     handful of modular exponentiations and nothing else.
  3. Brent's variant of Pollard's rho splits what is left.  The
     differences are multiplied into one accumulator and a single
     gcd is taken per batch of 64 steps, which keeps the inner
     loop down to roughly two modular multiplications per step.
Results are cached per distinct input value, because a case may
repeat a number.
"""

import os
import sys
from math import gcd, isqrt


def _small_primes(limit=1000):
    """Sieve of Eratosthenes; returns every prime below ``limit``."""
    sieve = bytearray(b"\x01") * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            step = i
            start = i * i
            sieve[start:limit:step] = b"\x00" * ((limit - 1 - start) // step + 1)
    return [i for i in range(limit) if sieve[i]]


_SMALL = _small_primes()
# Product of the small primes: gcd(n, _SMALL_PRODUCT) reveals in one
# C call whether n has any prime factor below 1000 at all.
_SMALL_PRODUCT = 1
for _p in _SMALL:
    _SMALL_PRODUCT *= _p

# Bases that make Miller-Rabin deterministic for every n < 2**64.
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    """Exact primality test for n < 2**64."""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in _MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n):
    """Return a non-trivial factor of the composite odd n.

    Brent's cycle search with batched gcd.  The polynomial constant
    walks upward from 1 whenever a run collapses onto n itself, so
    the search is fully deterministic for a given n.  Inside a
    batch the difference product is reduced modulo n only every
    eight steps (unrolled), which measurably beats reducing on
    every step; the batch size of 64 keeps the gcd delay small.
    """
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                take = 64 if 64 < r - k else r - k
                for _ in range(take >> 3):
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    q %= n
                for _ in range(take & 7):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += take
            r <<= 1
        if g == n:
            # The batch swallowed every factor at once; replay it one
            # step at a time to isolate a single factor.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def _split(n, out):
    """Append the prime factors of n (unsorted) to ``out``."""
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        _split(root, out)
        _split(root, out)
        return
    d = _rho(n)
    _split(d, out)
    _split(n // d, out)


_cache = {}


def factor_line(n):
    """Sorted prime factors of n as one space-separated line."""
    line = _cache.get(n)
    if line is not None:
        return line
    factors = []
    rest = n
    # Strip small factors first; most inputs finish right here.
    while rest > 1 and gcd(rest, _SMALL_PRODUCT) > 1:
        for p in _SMALL:
            if p * p > rest:
                break
            while rest % p == 0:
                factors.append(p)
                rest //= p
        else:
            continue
        break
    if rest > 1:
        if factors and rest == 1:
            pass
        elif is_prime(rest):
            factors.append(rest)
        else:
            _split(rest, factors)
    factors.sort()
    line = " ".join(map(str, factors))
    _cache[n] = line
    return line


def solve(data):
    """Factor every integer in the input bytes; return output text."""
    numbers = list(map(int, data.split()))
    if not numbers:
        return ""
    count = numbers[0]
    values = numbers[1:1 + count]
    # Tolerate a file that simply lists values without the count.
    if len(values) < count:
        values = numbers
    return "\n".join(factor_line(v) for v in values)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    if os.path.isdir(input_dir):
        names = sorted(name for name in os.listdir(input_dir)
                       if name.endswith(".in"))
    if names:
        os.makedirs(output_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(input_dir, name), "rb") as handle:
                result = solve(handle.read())
            out_path = os.path.join(output_dir, name[:-3] + ".out")
            with open(out_path, "w") as handle:
                handle.write(result + "\n")
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()) + "\n")


if __name__ == "__main__":
    main()
