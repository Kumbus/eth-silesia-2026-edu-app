# Database setup

Create your local `.env` file first with the same structure as `.env.example`


Use a fresh volume when you want Postgres to rerun the SQL init files.

```bash
docker compose down -v
```

## Development

Default development mode prepares an MVP-ready database with:

- schema
- static learning content
- badges and coins
- demo users and agent
- learning progress
- balances, pools, exchanges, events, and agent actions

Launch it with:

```bash
docker compose down -v
docker compose up -d
```

## Deploy

Deploy/reference-only mode prepares only:

- schema
- static learning content
- badges and coins

It skips the synthetic development fixture data.

Launch it with:

```bash
DB_DEV_SEED_PATH=./db/init/03_noop.sql docker compose down -v
DB_DEV_SEED_PATH=./db/init/03_noop.sql docker compose up -d
```

## Validation

Run the validation script against the full development dataset:

```bash
docker exec db psql -U postgres -d postgres -f /db-tests/01_validate.sql
```

Recommended flow:

```bash
docker compose down -v
docker compose up -d
docker exec db psql -U postgres -d postgres -f /db-tests/01_validate.sql
```

## Seed files

- `db/init/01_schema.sql` sets up the schema
- `db/init/02_seed.sql` loads static reference content
- `db/init/03_dev_seed.sql` loads development-only fixture data
- `db/init/03_noop.sql` disables the development fixture layer
- `db/tests/01_validate.sql` runs integrity and constraint checks
