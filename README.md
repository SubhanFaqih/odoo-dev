# Odoo 20.0 Local Development (Full Docker)

A clean, official-defaults local development environment for **Odoo 20.0 Community + PostgreSQL 16** running entirely in Docker. It uses official Docker Hub images, named volumes for persistent data, and localhost-only (`127.0.0.1`) port bindings to keep your local machine safe.

---

## Prerequisites

- **Docker** & **Docker Compose** (v2+)
- **VS Code** or a VS Code-compatible editor *(on Windows, WSL2 Ubuntu is recommended)*
- **Python 3** on your host (`/usr/bin/python3`) — only needed for your IDE's language server (Odoo itself and all its dependencies run inside Docker)

---

## Project Structure

```text
odoo-dev/
├── addons/                 # Your custom Odoo modules (mounted to /mnt/extra-addons)
├── config/
│   └── odoo.conf           # Odoo config (addons_path, DB connection, admin_passwd, http_interface)
├── .vscode/
│   └── settings.json       # Python interpreter & Ruff Format On Save settings
├── community/              # Local copy of Odoo core source for IDE navigation (git-ignored)
├── docker-compose.yml      # db (postgres:16) & odoo (odoo:20.0) services
├── odools.toml             # Official Odoo Language Server (Odoo.odoo) configuration
└── commands.md             # Handy terminal commands for daily development
```

---

## Getting Started

### 1. Clone & Start the Containers

```bash
git clone <your-repo-url>
cd odoo-dev

# Start Odoo and PostgreSQL in the background
docker compose up -d
```

Check that everything is up and running:

```bash
docker compose ps
docker compose logs -f odoo
```

Open **`http://127.0.0.1:8069`** in your browser and create your first database:
- **Master Password:** `admin` *(configured in `config/odoo.conf`)*
- To enable **Developer Mode**, visit `http://127.0.0.1:8069/odoo?debug=1`.

---

### 2. Copy Odoo Core Source for IDE Support (`community/`)

Because Odoo lives inside the Docker container, copy its core source code into `community/` so your editor can give you full autocomplete and **Go to Definition** (`F12`):

```bash
rm -rf community && mkdir -p community
docker compose exec -T odoo tar -C /usr/lib/python3/dist-packages -cf - odoo | tar -C community -xf -
```

> **Tip:** Streaming with `tar` via `docker compose exec -T` avoids the `invalid symlink` error that `docker compose cp` hits on font symlinks. `community/` is already in `.gitignore`, so it won't clutter your Git repo.

---

### 3. Install Extensions & Enable the Official Odoo Language Server

Open the **Extensions** panel (`Ctrl+Shift+X`) and install these extensions *(make sure they are installed in your WSL environment if you use WSL)*:

1. **`Odoo`** (`Odoo.odoo` — official extension by **Odoo**)  
   Powered by **Odoo Language Server (`odoo-ls`)** for ORM autocomplete, `self.env['...']`, `_inherit`, XML IDs, and **Go to Definition** (`F12` / `Ctrl+Click`).
2. **`Python`** (`ms-python.python`)  
   Provides basic Python interpreter support in the editor.
3. **`Ruff`** (`charliermarsh.ruff`)  
   Fast Python formatter & linter (*Format On Save* and *Organize Imports* are already preconfigured in `.vscode/settings.json`).
4. **`XML`** (`redhat.vscode-xml`)  
   Keeps your Odoo XML files (`views/`, `data/`, `report/`) neatly formatted.

> **Note:** If you previously installed another Python type checker like **Pyrefly**, disable it so it doesn't conflict with `Odoo.odoo`.

#### Activate the `odools.toml` Profile
1. Press `Ctrl+Shift+P` → **Developer: Reload Window**.
2. Open any `.py` file inside `addons/`.
3. If the bottom-right status bar shows **Select Python Interpreter**, pick `/usr/bin/python3`.
4. Click **`Odoo (...)`** in the bottom status bar and verify the **`default`** profile (from `odools.toml`) is selected.
5. Give it a few seconds to finish initial indexing—then autocomplete and **Go to Definition** are ready to go!

---

## Daily Development Workflow

### Create a New Module (`scaffold`)
Use `--user $(id -u):$(id -g)` when scaffolding so the generated files in `addons/` are owned by your host user:

```bash
docker compose run --rm --no-deps --user $(id -u):$(id -g) odoo odoo scaffold my_module /mnt/extra-addons
docker compose restart odoo
```

### Install & Upgrade a Module
```bash
# First-time install
docker compose exec odoo odoo -d YOUR_DB -i my_module --stop-after-init
docker compose restart odoo

# Upgrade (after editing XML views, data, security ir.access.csv, or model fields)
docker compose exec odoo odoo -d YOUR_DB -u my_module --stop-after-init
docker compose restart odoo
```

### Quick Reference: Restart vs. Upgrade
- **Python logic changes only** → `docker compose restart odoo`
- **Model schema, XML views/menus, `ir.access.csv`, or `__manifest__.py`** → upgrade (`-u my_module`) + `docker compose restart odoo`
- **JS / OWL / SCSS changes** → Hard refresh in the browser (`Ctrl+Shift+R`)

For more everyday commands (`odoo shell`, `psql`, unit tests, backup/restore, and resetting volumes), check out **[commands.md](commands.md)**.

---

## Local Endpoints & Credentials

| Service | Address / URL | Details |
| :--- | :--- | :--- |
| **Odoo Web** | `http://127.0.0.1:8069` | Master Password: `admin` |
| **Odoo Dev Mode** | `http://127.0.0.1:8069/odoo?debug=1` | Developer Tools enabled |
| **PostgreSQL** | `127.0.0.1:5432` | User: `odoo` / Password: `odoo` |
