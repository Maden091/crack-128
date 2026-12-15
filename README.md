[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Maden091/crack-128/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Maden091/crack-128/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Maden091/crack-128-factorer/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Maden091/crack-128-factorer/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

# Crack 128 Big Numbers: Fastest Python Factorer

Factors up to 128 integers below 2^62, printing each number's
prime factors in non-decreasing order. Pure Python 3, standard
library only, built for CPU time.

## Approach

Cheapest test first, so easy inputs never pay for hard machinery:

- One `gcd` against the product of all primes below 1000 strips
  every small factor in a single C call; numbers with no small
  factor skip trial division entirely.
- Deterministic Miller-Rabin with the seven bases that are exact
  below 2^64 recognises large primes through the C-implemented
  three-argument `pow`.
- Brent's variant of Pollard's rho splits the remaining
  composites. Differences are multiplied into one accumulator,
  reduced modulo n every eight unrolled steps, and a single gcd
  is taken per batch of 64 steps. The polynomial constant walks
  upward deterministically if a run collapses, so results are
  reproducible run to run.
- Perfect squares are split through `isqrt`, and results are
  cached per distinct input value.

## Run

```sh
python3 main.py < numbers.in
```

Input: `N` on the first line, then `N` integers
(2 .. 4611686018427387903). Output: `N` lines, each holding that
number's prime factors in non-decreasing order, space separated.
When the grader mounts a case at `/input/<id>.in` instead, the
same solver reads it (honouring `MAKEFUN_INPUT_DIR`) and writes
`/output/<id>.out` (honouring `MAKEFUN_OUTPUT_DIR`).

Example:

```text
3
360
999999937
1000000016000000063
```

```text
2 2 2 3 3 5
999999937
1000000007 1000000009
```

## License

MIT — see [LICENSE](LICENSE).
