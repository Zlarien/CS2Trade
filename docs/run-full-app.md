# Run the full app

Needs Docker. From the repository root:

```bash
cp .env.example .env
docker compose -f infra/docker-compose.yml up
docker compose -f infra/docker-compose.yml exec api python -m db.init_db   # second terminal: creates the tables
```

Web on http://localhost:3000, API docs on http://localhost:8000/docs.

## Importing an inventory

No Steam password is ever asked.

- **Sign in with Steam (OpenID)**: the inventory is read for your account, and you can exclude items the tool must never touch.
- **SteamID64 or profile URL**: one-off read of a public inventory. A vanity name (`/id/<name>`) also needs `STEAM_API_KEY` in `.env` (free, https://steamcommunity.com/dev/apikey).

## Portfolio history

`docker compose -f infra/docker-compose.yml exec api python -m scripts.daily_sync` adds the total value of each linked inventory to `inventory_snapshots`. There is no built-in scheduler: run it from your own cron.

## LLM advice (premium, optional)

`POST /me/investor-advice` rewrites the computed recommendations in plain language. It needs a `premium` account (`python -m scripts.set_tier <steamid64> premium` inside the `api` container, operator only, no billing) and a key, chosen by `LLM_PROVIDER`:

- `anthropic` (default): `ANTHROPIC_API_KEY`
- `groq`: `GROQ_API_KEY`

`LLM_MODEL` overrides the default model.

## Cases

The tool never recommends opening, keeping or buying a case as an investment. It only prices items already in your inventory.
