-include .env
export

.PHONY: help build up up-mail down restart logs shell upgrade scaffold psql debug

help: ## Tampilkan daftar perintah yang tersedia
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

build: ## Build custom Odoo dev image
	docker compose build

up: ## Jalankan Odoo & PostgreSQL di background
	docker compose up -d

up-mail: ## Jalankan Odoo, PostgreSQL, dan Mailpit (opsional)
	docker compose --profile mail up -d

down: ## Hentikan semua container
	docker compose --profile mail down

restart: ## Restart container Odoo
	docker compose restart odoo

logs: ## Ikuti log container Odoo
	docker compose logs -f odoo

shell: ## Masuk ke Odoo interactive shell (pakai DB=<nama_db>)
	@test -n "$(DB)" || (echo "Gunakan: make shell DB=<nama_db>" && exit 1)
	docker compose exec odoo odoo shell -d $(DB) -c /etc/odoo/odoo.conf --db_host=db --db_port=5432 --db_user=$${POSTGRES_USER:-odoo} --db_password=$${POSTGRES_PASSWORD:-odoo}

upgrade: ## Upgrade module tertentu (pakai DB=<nama_db> MODULE=<nama_module>)
	@test -n "$(DB)" || (echo "Gunakan: make upgrade DB=<nama_db> MODULE=<nama_module>" && exit 1)
	@test -n "$(MODULE)" || (echo "Gunakan: make upgrade DB=<nama_db> MODULE=<nama_module>" && exit 1)
	docker compose exec odoo odoo -d $(DB) -u $(MODULE) -c /etc/odoo/odoo.conf --db_host=db --db_port=5432 --db_user=$${POSTGRES_USER:-odoo} --db_password=$${POSTGRES_PASSWORD:-odoo} --stop-after-init

scaffold: ## Buat kerangka module baru di addons/ (pakai NAME=<nama_module>)
	@test -n "$(NAME)" || (echo "Gunakan: make scaffold NAME=<nama_module>" && exit 1)
	docker compose run --rm --no-deps --user $(shell id -u):$(shell id -g) odoo scaffold $(NAME) /mnt/extra-addons

psql: ## Masuk ke prompt PostgreSQL
	docker compose exec db psql -U $${POSTGRES_USER:-odoo} -d postgres

debug: ## Jalankan Odoo dengan debugpy di port 5678 (untuk attach dari VS Code)
	docker compose stop odoo
	docker compose run --rm --service-ports odoo python3 -m debugpy --listen 0.0.0.0:5678 /usr/bin/odoo -c /etc/odoo/odoo.conf --db_host=db --db_port=5432 --db_user=$${POSTGRES_USER:-odoo} --db_password=$${POSTGRES_PASSWORD:-odoo} --dev=all
