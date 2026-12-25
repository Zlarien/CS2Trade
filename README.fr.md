# CS2Trade

Outil qui analyse ton inventaire CS2 (Counter-Strike 2) et recommande, objet par objet, de le garder, de le vendre ou de le mettre dans un trade-up. Le calcul (espérance de gain des trade-up, valorisation) est entièrement déterministe : aucune IA n'est nécessaire pour l'usage de base.

![Page inventaire de CS2Trade (inventaire de démonstration) : chaque skin marqué vendre ou trade-up avec son prix, puis un skin marqué protégé, ce qui fait passer la valeur à la vente de 183,77 à 170,68 EUR](docs/inventory.gif)

[English version](README.md)

Un **trade-up** est un contrat du jeu : on donne 10 skins d'une même rareté et on reçoit 1 skin au hasard de la rareté au-dessus.

## Essayer sans Docker

Le moteur de calcul seul, avec des prix d'exemple (ni compte Steam ni clé). Python 3.12 ou plus, commandes pour Git Bash :

```bash
git clone https://github.com/Zlarien/CS2Trade.git && cd CS2Trade/apps/api
python -m venv .venv && . .venv/Scripts/activate   # Linux, macOS : . .venv/bin/activate
pip install -e ".[dev]"
python ../../docs/try_engine.py
pytest -q                                          # 104 tests
```

## Statut

Moteur de calcul, import Steam (public et OpenID), recommandations, exclusions, historique de portefeuille, palier premium et IA investisseur : écrits et couverts par des tests sans réseau réel. Interface Next.js minimale (`apps/web`). Le projet tourne en local, il n'est pas hébergé.

**Limite connue** : les API publiques de Steam ne donnent pas le float exact d'un objet (son usure précise) sans lien d'inspection et connexion au Game Coordinator, hors périmètre de la V1. Le moteur travaille sur un float approximé (milieu de la plage d'usure), toujours signalé par `float_is_estimated: true`.

**Ce que l'outil ne fait pas** : il ne conseille jamais d'ouvrir ou d'acheter une caisse, et ne chiffre jamais le contenu d'une caisse fermée. Les caisses, stickers, agents et autres objets sans usure déjà dans l'inventaire sont seulement chiffrés (vendre au prix du marché, ou garder si aucun prix n'est trouvé). Les trade-up conseillés ne regroupent que des skins de la même catégorie d'arme : un mélange rentable de fusils et de pistolets passe à côté. Aucun échange automatique, aucun résultat garanti : chaque recommandation est un calcul sur les prix du moment.

## Structure

- `apps/web` : Next.js, présentation uniquement.
- `apps/api` : FastAPI (Python). `engine/` est le cœur de calcul, sans dépendance à une IA. `llm/` est un module optionnel (premium) isolé : il ne modifie jamais un calcul, il résume en langage naturel les résultats d'`engine/`.
- `infra/docker-compose.yml` : postgres, redis, api, web.

## Lancer l'application complète (Docker)

Depuis la racine du dépôt :

```bash
cp .env.example .env
docker compose -f infra/docker-compose.yml up
docker compose -f infra/docker-compose.yml exec api python -m db.init_db   # second terminal : crée les tables
```

L'interface est sur http://localhost:3000, la documentation de l'API sur http://localhost:8000/docs.

## Import de l'inventaire

Aucun des deux modes ne demande ton mot de passe Steam.

1. **Connexion Steam (OpenID)**, `GET /auth/steam/login` : lecture de ton inventaire (`GET /inventory/me/recommendations`), avec des objets à exclure (`POST /me/excluded-items`) que l'outil ne doit jamais toucher.
2. **SteamID64 ou URL de profil**, `GET /inventory/recommendations?identifier=...` : lecture ponctuelle de l'inventaire public, sans compte lié. Un nom personnalisé (`/id/<nom>`) demande en plus `STEAM_API_KEY` (gratuite, https://steamcommunity.com/dev/apikey).

## Historique de la valeur du portefeuille

`docker compose -f infra/docker-compose.yml exec api python -m scripts.daily_sync` recalcule la valeur de l'inventaire de chaque utilisateur lié et l'ajoute à `inventory_snapshots`. Pas de planificateur embarqué : à brancher sur ton propre cron.

## IA investisseur (premium)

`POST /me/investor-advice` résume en langage naturel les recommandations déjà calculées par `engine/` (voir `llm/investor.py`). Il faut un compte `premium` (`python -m scripts.set_tier <steamid64> premium` dans le conteneur `api`, réservé à l'opérateur, aucune facturation) et une clé, choisie par `LLM_PROVIDER` :

- `anthropic` (défaut) : `ANTHROPIC_API_KEY`
- `groq` : `GROQ_API_KEY`

`LLM_MODEL` remplace le modèle par défaut.

## Contexte

Projet mené seul depuis septembre 2026, avec un agent de code : 15 des 22 premiers commits portent la signature de co-auteur de Claude.

## Licence

MIT, voir [LICENSE](LICENSE).
