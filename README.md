# Odoo 20.0 Local Development (Full Docker)

Setup development lokal **Odoo 20.0 Community + PostgreSQL 16** menggunakan image resmi Docker Hub, *named volumes* resmi, dan port yang terikat ke `127.0.0.1` agar aman untuk lingkungan lokal.

---

## Prasyarat

- **Docker** & **Docker Compose** (v2+)
- **VS Code** / editor kompatibel VS Code *(jika di Windows, disarankan melalui WSL2 Ubuntu)*
- **Python 3** di host (`/usr/bin/python3`) — hanya digunakan oleh Language Server IDE (runtime Odoo dan seluruh dependensinya berjalan penuh di dalam container Docker)

---

## Struktur Project

```text
odoo-dev/
├── addons/                 # Custom module Odoo (di-mount ke /mnt/extra-addons)
├── config/
│   └── odoo.conf           # Konfigurasi Odoo (addons_path, DB, admin_passwd, http_interface)
├── .vscode/
│   └── settings.json       # Konfigurasi Python interpreter & Ruff Format On Save
├── .odoo-src/              # Salinan source core Odoo dari container untuk IDE (di-ignore Git)
├── docker-compose.yml      # Service db (postgres:16) & odoo (odoo:20.0)
├── odools.toml             # Konfigurasi Official Odoo Language Server (Odoo.odoo)
└── commands.md             # Kumpulan perintah terminal development sehari-hari
```

---

## Langkah Setup hingga Siap Development

### 1. Clone & Jalankan Container

```bash
git clone <url-repo-ini>
cd odoo-dev

# Jalankan Odoo + PostgreSQL di background
docker compose up -d
```

Pastikan container sudah berjalan normal:

```bash
docker compose ps
docker compose logs -f odoo
```

Buka **`http://127.0.0.1:8069`** di browser lalu buat database pertama kamu:
- **Master Password:** `admin` *(diatur di `config/odoo.conf`)*
- Untuk **Developer Mode**, buka `http://127.0.0.1:8069/odoo?debug=1`.

---

### 2. Salin Source Code Core Odoo untuk IDE (`.odoo-src/`)

Karena Odoo berjalan di dalam Docker, salin source code Odoo dari container ke `.odoo-src/` agar fitur *Autocomplete* dan *Go to Definition* (`F12`) di editor berfungsi penuh:

```bash
rm -rf .odoo-src && mkdir -p .odoo-src
docker compose exec -T odoo tar -C /usr/lib/python3/dist-packages -cf - odoo | tar -C .odoo-src -xf -
```

> **Catatan:** Menggunakan `tar` via `docker compose exec -T` menghindari error *invalid symlink* yang biasa terjadi pada `docker compose cp`. Folder `.odoo-src/` sudah masuk `.gitignore` sehingga tidak akan ikut ter-commit.

---

### 3. Install Extensions & Aktifkan Odoo Language Server di Editor

Buka panel **Extensions** (`Ctrl+Shift+X`) lalu install ekstensi berikut *(pastikan terpasang di environment WSL jika memakai WSL)*:

1. **`Odoo`** (`Odoo.odoo` — publisher resmi **Odoo**)  
   Menyediakan *Odoo Language Server (`odoo-ls`)* untuk autocomplete ORM, `self.env['...']`, `_inherit`, XML ID, serta *Go to Definition* (`F12` / `Ctrl+Click`).
2. **`Python`** (`ms-python.python`)  
   Dukungan interpreter Python dasar di editor.
3. **`Ruff`** (`charliermarsh.ruff`)  
   Formatter & linter Python cepat (*Format On Save* dan *Organize Imports* sudah dikonfigurasi di `.vscode/settings.json`).
4. **`XML`** (`redhat.vscode-xml`)  
   Formatter rapi untuk file XML Odoo (`views/`, `data/`, `report/`).

> **Penting:** Jika sebelumnya memasang Python type checker lain seperti **Pyrefly**, nonaktifkan agar tidak bentrok dengan `Odoo.odoo`.

#### Aktivasi Profil `odools.toml`
1. Tekan `Ctrl+Shift+P` → **Developer: Reload Window**.
2. Buka salah satu file `.py` di `addons/`.
3. Jika muncul tombol **Select Python Interpreter** di status bar kanan bawah, pilih `/usr/bin/python3`.
4. Klik tulisan **`Odoo (...)`** di status bar bawah → pilih profil **`main`** (didefinisikan di `odools.toml`).
5. Tunggu beberapa detik sampai indexing selesai — *Go to Definition* dan *Autocomplete* siap digunakan.

---

## Workflow Development Harian

### Membuat Module Baru (`scaffold`)
Gunakan flag `--user $(id -u):$(id -g)` khusus saat `scaffold` agar file module yang dibuat di `addons/` dimiliki oleh user host kamu:

```bash
docker compose run --rm --no-deps --user $(id -u):$(id -g) odoo scaffold nama_module /mnt/extra-addons
docker compose restart odoo
```

### Install & Upgrade Module
```bash
# Install pertama kali
docker compose exec odoo odoo -d NAMA_DB -i nama_module --stop-after-init
docker compose restart odoo

# Upgrade (setelah ubah XML view, data, security ir.access.csv, atau tambah/ubah field model)
docker compose exec odoo odoo -d NAMA_DB -u nama_module --stop-after-init
docker compose restart odoo
```

### Kapan Perlu Restart vs Upgrade?
- **Ubah logika Python saja** → `docker compose restart odoo`
- **Tambah/ubah field model, XML view, menu, security CSV, `__manifest__.py`** → upgrade (`-u nama_module`) + `docker compose restart odoo`
- **Ubah JS/OWL/SCSS** → Hard Refresh browser (`Ctrl+Shift+R`)

Untuk daftar perintah lengkap (`odoo shell`, `psql`, unit test, backup/restore, dan reset environment), lihat **[commands.md](commands.md)**.

---

## Ringkasan Akses & Kredensial Lokal

| Layanan | URL / Alamat | Keterangan |
| :--- | :--- | :--- |
| **Odoo Web** | `http://127.0.0.1:8069` | Master Password: `admin` |
| **Odoo Dev Mode** | `http://127.0.0.1:8069/odoo?debug=1` | Developer Tools aktif |
| **PostgreSQL** | `127.0.0.1:5432` | User: `odoo` / Pass: `odoo` |
