[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Maden091/crack-128/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Maden091/crack-128/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Maden091/crack-128-factorer/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Maden091/crack-128-factorer/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

# Crack 128 Big Numbers: Fastest Python Factorer

Up to 128 integers, each below 2^62, factored as fast as
pure Python allows. Every number gets one output line: its
prime factors in non-decreasing order, space separated.
Standard library only -- the speed comes from choosing the
right test in the right order, not from dependencies.

## How it stays fast

Cheapest test first, so easy inputs never pay for hard
machinery:

- **Small factors in bulk.** A single `gcd` against the
  product of all primes below 1000 reveals whether a
  number has any small factor at all. Numbers with none
  skip trial division entirely; numbers with some have
  them peeled off by the primes that are actually there.
- **Primes recognised, not searched.** Deterministic
  Miller-Rabin with the seven witnesses that are exact
  below 2^64 runs on the C-implemented three-argument
  `pow`, so a large prime costs a handful of modular
  exponentiations and nothing else.
- **Brent's Pollard rho for the rest.** Differences pile
  into one accumulator, reduced modulo n every eight
  unrolled steps, with a single gcd per batch of 64 --
  roughly two modular multiplications per step in the hot
  loop. A collapsed batch replays step by step, and the
  polynomial constant walks upward deterministically, so
  every run over the same input takes the same path.
- **Shortcuts where they are free.** Perfect squares split
  through `isqrt` instead of rho, and results are cached
  per distinct input value in case a case repeats itself.

## Running it

```sh
python3 main.py < numbers.in
```

Input: `N` on the first line, then `N` integers between 2
and 4611686018427387903. Output: `N` lines of prime factors
in non-decreasing order. When the grader mounts cases at
`/input/<id>.in` instead of using stdin, the same solver
reads them -- honouring `MAKEFUN_INPUT_DIR` -- and writes
`/output/<id>.out`, honouring `MAKEFUN_OUTPUT_DIR`. A file
that lists values without the count header is factored
whole rather than truncated.

Example input:

```text
3
360
999999937
1000000016000000063
```

Example output:

```text
2 2 2 3 3 5
999999937
1000000007 1000000009
```

## Files

- `main.py` -- sieve, Miller-Rabin, Brent rho, harness.
- `README.md` -- this file.
- `LICENSE` -- MIT.

MIT licensed -- see [LICENSE](LICENSE).
