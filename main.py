#!/usr/bin/env python3
"""Fastest Python factorer for up to 128 big integers.

Input is a count followed by that many integers, each from
2 up to 2**62 - 1. For every value the program prints one
line holding its prime factors in non-decreasing order,
separated by spaces. The whole design is about CPU time:
cheap tests run first, and expensive machinery only ever
touches numbers that genuinely need it.

The pipeline, in order:

1. Small factors come off in bulk. One gcd against the
   product of every prime below 1000 tells us in a single
   C call whether a number has any small factor at all;
   numbers without one never pay for trial division.
2. Large primes are recognised, not searched for.
   Miller-Rabin with the seven bases that are exact below
   2**64 decides primality through the C-implemented
   three-argument pow, so a prime near the top of the
   range costs a few modular exponentiations and stops.
3. Whatever composite remains is split by Brent's variant
   of Pollard's rho. Differences accumulate into one
   product, reduced modulo n every eight unrolled steps,
   and a single gcd is taken per batch of 64 steps, which
   keeps the hot loop near two modular multiplications
   per step. Perfect squares shortcut through isqrt.

Results are memoised per distinct input value, because a
case is allowed to repeat a number, and factoring the same
semiprime twice would be pure waste.
"""

import os
import sys
from math import gcd, isqrt


def primes_below(limit=1000):
    """Every prime under ``limit``, by the sieve of Eratosthenes."""
    alive = bytearray(b"\x01") * limit
    alive[0:2] = b"\x00\x00"
    for candidate in range(2, isqrt(limit) + 1):
        if alive[candidate]:
            first = candidate * candidate
            span = (limit - 1 - first) // candidate + 1
            alive[first:limit:candidate] = b"\x00" * span
    return [value for value in range(limit) if alive[value]]


SMALL_PRIMES = primes_below()

# The primorial of the small primes. gcd(n, SMALL_PRODUCT)
# exceeds 1 exactly when n owns a prime factor below 1000.
SMALL_PRODUCT = 1
for _prime in SMALL_PRIMES:
    SMALL_PRODUCT *= _prime

# Witnesses that make Miller-Rabin deterministic below 2**64.
WITNESSES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
FIRST_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def looks_prime(n):
    """Exact primality verdict for every n below 2**64."""
    if n < 2:
        return False
    for prime in FIRST_PRIMES:
        if n % prime == 0:
            return n == prime
    # Write n - 1 as odd * 2**rounds.
    odd = n - 1
    rounds = 0
    while odd % 2 == 0:
        odd //= 2
        rounds += 1
    for witness in WITNESSES:
        base = witness % n
        if base == 0:
            continue
        value = pow(base, odd, n)
        if value in (1, n - 1):
            continue
        for _ in range(rounds - 1):
            value = value * value % n
            if value == n - 1:
                break
        else:
            return False
    return True


def rho_factor(n):
    """One non-trivial factor of the odd composite ``n``.

    Brent's cycle hunt over x -> x*x + c, with the gcd
    batched: differences pile into one accumulator and a
    single gcd runs per 64 steps. The accumulator is only
    reduced modulo n every eight steps, unrolled by hand,
    because reducing on every step measurably loses. If a
    whole batch collapses onto n, the batch replays one
    step at a time to isolate a single factor; if even
    that fails, c walks upward and the hunt restarts, so
    the result is deterministic for a given n.
    """
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    constant = 1
    while True:
        hare = 2
        window = 1
        product = 1
        divisor = 1
        anchor = replay = 0
        while divisor == 1:
            anchor = hare
            for _ in range(window):
                hare = (hare * hare + constant) % n
            done = 0
            while done < window and divisor == 1:
                replay = hare
                batch = min(64, window - done)
                for _ in range(batch >> 3):
                    hare = (hare * hare + constant) % n
                    product *= anchor - hare
                    hare = (hare * hare + constant) % n
                    product *= anchor - hare
                    hare = (hare * hare + constant) % n
                    product *= anchor - hare
                    hare = (hare * hare + constant) % n
                    product *= anchor - hare
                    hare = (hare * hare + constant) % n
                    product *= anchor - hare
                    hare = (hare * hare + constant) % n
                    product *= anchor - hare
                    hare = (hare * hare + constant) % n
                    product *= anchor - hare
                    hare = (hare * hare + constant) % n
                    product *= anchor - hare
                    product %= n
                for _ in range(batch & 7):
                    hare = (hare * hare + constant) % n
                    product = product * (anchor - hare) % n
                divisor = gcd(product, n)
                done += batch
            window <<= 1
        if divisor == n:
            divisor = 1
            while divisor == 1:
                replay = (replay * replay + constant) % n
                divisor = gcd(anchor - replay, n)
        if divisor != n:
            return divisor
        constant += 1


def collect_factors(n, bucket):
    """Append every prime factor of ``n`` to ``bucket``, unsorted."""
    if n == 1:
        return
    if looks_prime(n):
        bucket.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        collect_factors(root, bucket)
        collect_factors(root, bucket)
        return
    piece = rho_factor(n)
    collect_factors(piece, bucket)
    collect_factors(n // piece, bucket)


_seen = {}


def factorisation_line(n):
    """Sorted prime factors of ``n`` as one space-separated line."""
    cached = _seen.get(n)
    if cached is not None:
        return cached
    if n < 2:
        # Outside the brief's range there is nothing to
        # factor; answer empty instead of letting the
        # small-factor peel spin on zero forever.
        _seen[n] = ""
        return ""
    factors = []
    rest = n
    # Peel small factors first; most inputs finish right here
    # and never meet Miller-Rabin or rho at all.
    if rest > 1 and gcd(rest, SMALL_PRODUCT) > 1:
        for prime in SMALL_PRIMES:
            if prime * prime > rest:
                break
            while rest % prime == 0:
                factors.append(prime)
                rest //= prime
    if rest > 1:
        if looks_prime(rest):
            factors.append(rest)
        else:
            collect_factors(rest, factors)
    factors.sort()
    line = " ".join(str(factor) for factor in factors)
    _seen[n] = line
    return line


def solve(raw):
    """Factor every integer in the input bytes; return the text."""
    numbers = [int(token) for token in raw.split()]
    if not numbers:
        return ""
    declared = numbers[0]
    values = numbers[1:1 + declared]
    if len(values) < declared:
        # A file that simply lists values, with no count
        # header, is factored whole rather than truncated.
        values = numbers
    return "\n".join(factorisation_line(value) for value in values)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    case_names = []
    if os.path.isdir(input_dir):
        case_names = sorted(
            name for name in os.listdir(input_dir)
            if name.endswith(".in"))
    if case_names:
        os.makedirs(output_dir, exist_ok=True)
        for name in case_names:
            with open(os.path.join(input_dir, name), "rb") as source:
                answer = solve(source.read())
            target = os.path.join(output_dir, name[:-3] + ".out")
            with open(target, "w", encoding="utf-8") as sink:
                sink.write(answer + "\n")
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()) + "\n")


if __name__ == "__main__":
    main()
