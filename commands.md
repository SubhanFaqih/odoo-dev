# Terminal Commands — Odoo 20.0 Local Development

A handy cheat sheet of `docker compose` and Odoo CLI commands tailored to this project (`odoo`, `db`, official named volumes, and `config/odoo.conf`).

---

## 1. Starting, Stopping & Monitoring Containers

```bash
# Start Odoo and PostgreSQL in the background
docker compose up -d

# Check running container status
docker compose ps

# Stream live Odoo logs (press Ctrl+C to exit)
docker compose logs -f odoo

# View only the last 50 lines of Odoo logs
docker compose logs --tail=50 odoo

# Restart the Odoo container (after editing odoo.conf, __manifest__.py, or Python logic)
docker compose restart odoo

# Stop and remove containers (databases & filestore in named volumes stay safe)
docker compose down
```

---

## 2. Scaffolding, Installing & Upgrading Modules

Since DB credentials are configured in `config/odoo.conf`, install and upgrade commands stay short. For `scaffold`, pass `--user $(id -u):$(id -g)` so the generated module folder is owned by your host user:

```bash
# Scaffold a new module inside addons/
docker compose run --rm --no-deps --user $(id -u):$(id -g) odoo odoo scaffold MODULE_NAME /mnt/extra-addons

# Restart Odoo so the new module folder is picked up in addons_path
docker compose restart odoo

# Install a module for the first time
docker compose exec odoo odoo -d DB_NAME -i MODULE_NAME --stop-after-init

# Upgrade a module (after editing XML views, data, security ir.access.csv, or model fields)
docker compose exec odoo odoo -d DB_NAME -u MODULE_NAME --stop-after-init

# Upgrade multiple modules at once
docker compose exec odoo odoo -d DB_NAME -u mod_a,mod_b --stop-after-init

# Restart Odoo after CLI install/upgrade so the web server reloads the latest Registry
docker compose restart odoo
```

---

## 3. Interactive Shell & PostgreSQL

```bash
# Open the Odoo Python shell (e.g. test ORM queries: env['res.partner'].search([]))
docker compose exec odoo odoo shell -d DB_NAME

# Open a bash shell inside the Odoo container
docker compose exec odoo bash

# Open the PostgreSQL prompt (default postgres database)
docker compose exec db psql -U odoo -d postgres

# Open the PostgreSQL prompt directly on a specific Odoo database
docker compose exec db psql -U odoo -d DB_NAME

# List all databases in PostgreSQL
docker compose exec db psql -U odoo -l
```

---

## 4. Running Unit Tests

```bash
# Run all tests for a single module
docker compose exec odoo odoo -d DB_NAME -u MODULE_NAME --test-enable --test-tags /MODULE_NAME --stop-after-init

# Run a specific test class or method by tag
docker compose exec odoo odoo -d DB_NAME --test-enable --test-tags .test_method_name --stop-after-init
```

---

## 5. Backup, Restore & Reset

```bash
# Dump a PostgreSQL database to a local .sql file
docker compose exec -T db pg_dump -U odoo DB_NAME > backup_DB_NAME.sql

# Restore a database from a .sql dump (create the target database first)
docker compose exec -T db createdb -U odoo NEW_DB_NAME
docker compose exec -T db psql -U odoo -d NEW_DB_NAME < backup_DB_NAME.sql

# Refresh the local Odoo core source copy in community/ (for IDE Go to Definition)
rm -rf community && mkdir -p community
docker compose exec -T odoo tar -C /usr/lib/python3/dist-packages -cf - odoo | tar -C community -xf -

# Full environment reset (WARNING: deletes all PostgreSQL databases and filestore volumes!)
docker compose down -v
```

---

## 6. Local URLs

- **Odoo Web:** `http://127.0.0.1:8069`
- **Odoo Developer Mode:** `http://127.0.0.1:8069/odoo?debug=1`
- **Odoo Database Manager:** `http://127.0.0.1:8069/web/database/selector` *(Master password: `admin`)*
