# Production Database Migration Guide (PostgreSQL)

During Phase 3 development, we encountered limitations with SQLite when Alembic attempted to generate migrations for `ALTER TABLE` commands (specifically altering primary keys to `UUID`). SQLite has very limited support for `ALTER TABLE`.

When deploying this application to Production with PostgreSQL, Alembic's autogenerate and upgrade features will work natively because PostgreSQL fully supports robust `ALTER` commands and the `UUID` data type.

## Steps for Production Deployment

1. **Configure Postgres DSN**
   Ensure your `.env` file points `DATABASE_URL` to the production PostgreSQL cluster.
   `DATABASE_URL=postgresql://user:password@db-host:5432/polyglot`

2. **Generate Initial Production Revision**
   If this is the first deployment to the Postgres database, run:
   ```bash
   alembic revision --autogenerate -m "Initial Postgres Schema"
   ```

3. **Handling UUIDs in Postgres**
   Postgres handles UUIDs natively via `sqlalchemy.dialects.postgresql.UUID`. Ensure that the `gen_random_uuid()` extension is enabled if you are generating UUIDs at the database level:
   ```sql
   CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
   -- or in newer Postgres versions:
   CREATE EXTENSION IF NOT EXISTS pgcrypto;
   ```

4. **Running Migrations**
   ```bash
   alembic upgrade head
   ```

## Downgrades & Rollbacks
If a schema migration fails during CI/CD, use:
```bash
alembic downgrade -1
```
PostgreSQL supports transactional DDL (unlike MySQL), meaning if a migration fails halfway through, the entire schema change is rolled back automatically. This guarantees zero-downtime consistency!
