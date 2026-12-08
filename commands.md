# Panduan Perintah Terminal — Odoo 20.0 Local Development

Kumpulan perintah `docker compose` dan Odoo CLI yang disesuaikan dengan environment project ini (`odoo`, `db`, `mailpit`, named volumes resmi, dan `config/odoo.conf`).

---

## 1. Menyalakan, Mematikan & Monitoring Container

```bash
# Nyalakan Odoo + PostgreSQL di background
docker compose up -d

# Nyalakan beserta Mailpit (SMTP catcher lokal)
docker compose --profile mail up -d

# Cek status container yang berjalan
docker compose ps

# Pantau log Odoo secara live (Ctrl+C untuk keluar)
docker compose logs -f odoo

# Pantau 50 baris log terakhir saja
docker compose logs --tail=50 odoo

# Restart container Odoo (wajib setelah ubah odoo.conf, __manifest__.py, atau kode Python jika tanpa watchdog)
docker compose restart odoo

# Matikan semua container (database & filestore tetap aman)
docker compose --profile mail down
```

---

## 2. Membuat, Install & Upgrade Module

Karena kredensial DB sudah ada di `config/odoo.conf`, perintah install/upgrade cukup ditulis singkat (khusus `scaffold` tambahkan `--user $(id -u):$(id -g)` agar folder barunya dimiliki user host):

```bash
# Buat kerangka module baru di folder addons/
docker compose run --rm --no-deps --user $(id -u):$(id -g) odoo scaffold NAMA_MODULE /mnt/extra-addons

# Restart Odoo agar folder module baru terbaca di addons_path
docker compose restart odoo

# Install module pertama kali ke database
docker compose exec odoo odoo -d NAMA_DB -i NAMA_MODULE --stop-after-init

# Upgrade module (setelah ubah XML view, data, security ir.access.csv, atau tambah/ubah field model)
docker compose exec odoo odoo -d NAMA_DB -u NAMA_MODULE --stop-after-init

# Upgrade beberapa module sekaligus
docker compose exec odoo odoo -d NAMA_DB -u mod_a,mod_b --stop-after-init

# Restart web server setelah install/upgrade CLI agar Registry browser ikut ter-refresh
docker compose restart odoo
```

---

## 3. Interactive Shell & PostgreSQL

```bash
# Masuk ke Odoo Python shell (bisa langsung uji ORM: env['perpustakaan.buku'].search([]))
docker compose exec odoo odoo shell -d NAMA_DB

# Masuk ke shell bash di dalam container Odoo
docker compose exec odoo bash

# Masuk ke prompt PostgreSQL (database default)
docker compose exec db psql -U odoo -d postgres

# Masuk ke prompt PostgreSQL langsung ke database Odoo tertentu
docker compose exec db psql -U odoo -d NAMA_DB

# Cek daftar database yang ada di PostgreSQL
docker compose exec db psql -U odoo -l
```

---

## 4. Menjalankan Unit Test

```bash
# Jalankan seluruh test di satu module
docker compose exec odoo odoo -d NAMA_DB -u NAMA_MODULE --test-enable --test-tags /NAMA_MODULE --stop-after-init

# Jalankan test spesifik berdasarkan nama class/tag
docker compose exec odoo odoo -d NAMA_DB --test-enable --test-tags .nama_test_method --stop-after-init
```

---

## 5. Backup, Restore & Reset

```bash
# Backup database PostgreSQL ke file .sql di host
docker compose exec -T db pg_dump -U odoo NAMA_DB > backup_NAMA_DB.sql

# Restore database dari file .sql (pastikan DB tujuan sudah dibuat dulu)
docker compose exec -T db createdb -U odoo NAMA_DB_BARU
docker compose exec -T db psql -U odoo -d NAMA_DB_BARU < backup_NAMA_DB.sql

# Salin ulang source code core Odoo ke .odoo-src/ (untuk Go to Definition di IDE)
rm -rf .odoo-src && mkdir -p .odoo-src
docker compose exec -T odoo tar -C /usr/lib/python3/dist-packages -cf - odoo | tar -C .odoo-src -xf -

# Reset total environment (PERHATIAN: menghapus database PostgreSQL di volume odoo-db-data!)
docker compose --profile mail down -v
```

---

## 6. URL Akses Lokal

- **Odoo Web:** `http://127.0.0.1:8069`
- **Odoo Developer Mode:** `http://127.0.0.1:8069/odoo?debug=1`
- **Odoo Database Manager:** `http://127.0.0.1:8069/web/database/selector` *(Master password: `admin`)*
- **Mailpit UI (jika profile `mail` aktif):** `http://127.0.0.1:8025`
