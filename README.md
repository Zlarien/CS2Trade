# CS2Trade

For Counter-Strike 2 players: CS2Trade reads your skin inventory and tells you, item by item, to keep, sell or trade up.

![CS2Trade inventory page (French UI, demo inventory): each skin tagged sell or trade-up with its price, then one skin marked protected, which lowers the sell value from 183.77 to 170.68 EUR](docs/inventory.gif)

[![ci](https://github.com/Zlarien/CS2Trade/actions/workflows/ci.yml/badge.svg)](https://github.com/Zlarien/CS2Trade/actions/workflows/ci.yml) · [Version française](README.fr.md)

🇫🇷 CS2Trade analyse ton inventaire Counter-Strike 2 et dit, objet par objet, s'il faut le garder, le vendre ou le mettre dans un trade-up.

A skin is a weapon's cosmetic item, with a resale price. A **trade-up** is an in-game contract: you give 10 skins of one rarity and get back 1 random skin of the next rarity. CS2Trade computes whether the average result, after fees, is worth more than the 10 skins you give.

## Try it

The calculation engine alone, with example prices (no Docker, no Steam account, no API key). Python 3.12+.

```bash
git clone https://github.com/Zlarien/CS2Trade.git && cd CS2Trade/apps/api
python -m venv .venv && . .venv/Scripts/activate   # Linux, macOS: . .venv/bin/activate
pip install -e ".[dev]"
python ../../docs/try_engine.py
```

```text
50%  AWP | Crakow! (Field-Tested)  20.00 EUR
50%  Zeus x27 | Dragon Snore (Field-Tested)  4.00 EUR
expected 12.00 - fees 1.44 - your 10 skins 10.00 = net +0.56 EUR
```

The lines above are written for Git Bash. In PowerShell, activate with `.venv\Scripts\Activate.ps1`.

The full app (web, API, PostgreSQL, Redis) runs with Docker: see [docs/run-full-app.md](docs/run-full-app.md).

## How it works

```mermaid
flowchart LR
  W[Next.js web] --> A[FastAPI]
  A --> S[Steam inventory]
  A --> E[engine: deterministic]
  E --> P[Skinport, then Steam Market]
  P --> R[(Redis cache)]
  E --> K[skin snapshot: 1974 skins]
  A --> D[(PostgreSQL)]
  A -. premium, optional .-> L[LLM summary]
```

Read first:

- [apps/api/engine/tradeup.py](apps/api/engine/tradeup.py): odds, output float, fees and net expected value of one contract.
- [apps/api/engine/recommend.py](apps/api/engine/recommend.py): keep, sell or trade-up for each item; excluded items are removed before any calculation.
- [apps/api/dependencies.py](apps/api/dependencies.py): how prices, cache, session and the optional LLM are wired into the routes.

The engine never imports the LLM module; `lint-imports` checks it in CI. The LLM only rewrites results in plain language.

One bug worth reading: the Redis price cache existed and was tested, but nothing plugged it in, and 85 items out of 85 came back without a price. [The test that guards it](apps/api/tests/test_pricing.py) checks that both price sources share the cache.

## Tests

```bash
cd apps/api && pytest -q
```

```text
........................................................................ [ 69%]
................................                                         [100%]
104 passed
```

No real network, PostgreSQL or Redis needed: the tests use fakes and an in-memory SQLite. `ruff check .` and `lint-imports` pass; in `apps/web`, `npm run lint` and `npm run build` pass.

## Limits

- Steam's public APIs do not give a skin's exact float (its wear value), so the engine uses the middle of the wear range and flags it.
- Trade-ups are grouped greedily by float, not searched for the best mix; an expected value is an average, so one contract can lose money.
- Recommendations only group skins of the same weapon category, so a profitable mix of rifles and pistols is missed.
- "Keep" is only returned when an item cannot be priced. To keep a skin, mark it as protected.
- The 5x Covert contract (knives, gloves) is not implemented, and Souvenir skins are never put in a trade-up.
- The interface is in French and there is no hosted version: you run it yourself.

## Context

Solo project started in September 2026, to decide what to do with a CS2 inventory from market prices and game rules. Built with a coding agent: 15 of the first 22 commits carry a Claude co-author line.

## License

[MIT](LICENSE)
