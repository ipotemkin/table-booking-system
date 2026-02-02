.PHONY: up down restart logs psql status ps clean help

# Default target
.DEFAULT_GOAL := help

# Variables
COMPOSE_FILE := docker-compose.yml
SERVICE_NAME := postgres

# Load .env file if it exists
ifneq (,$(wildcard .env))
    include .env
    export
endif

##@ PostgreSQL Management

up: ## Start PostgreSQL and pgAdmin containers
	@echo "Starting PostgreSQL and pgAdmin..."
	docker compose -f $(COMPOSE_FILE) up -d
	@echo "PostgreSQL and pgAdmin are starting..."
	@echo "pgAdmin will be available at http://localhost:5050"

down: ## Stop PostgreSQL and pgAdmin containers
	@echo "Stopping PostgreSQL and pgAdmin..."
	docker compose -f $(COMPOSE_FILE) down
	@echo "Containers stopped."

restart: ## Restart PostgreSQL and pgAdmin containers
	@echo "Restarting PostgreSQL and pgAdmin..."
	docker compose -f $(COMPOSE_FILE) restart
	@echo "Containers restarted."

logs: ## Show PostgreSQL logs
	docker compose -f $(COMPOSE_FILE) logs -f $(SERVICE_NAME)

psql: ## Connect to PostgreSQL database
	@while IFS= read -r line || [ -n "$$line" ]; do \
		case "$$line" in \
			\#*|'') continue;; \
			*=*) export "$$line";; \
		esac; \
	done < .env 2>/dev/null || true; \
	docker compose -f $(COMPOSE_FILE) exec $(SERVICE_NAME) \
		psql -U $${POSTGRES_USER:-postgres} -d $${POSTGRES_DB:-postgres}

create-db: ## Create database if it doesn't exist
	@echo "Creating database..."
	@while IFS= read -r line || [ -n "$$line" ]; do \
		case "$$line" in \
			\#*|'') continue;; \
			*=*) export "$$line";; \
		esac; \
	done < .env 2>/dev/null || true; \
	DB_NAME=$${POSTGRES_DB:-zerocoder-booking}; \
	docker compose -f $(COMPOSE_FILE) exec -T $(SERVICE_NAME) \
		psql -U $${POSTGRES_USER:-postgres} -d postgres -tc \
		"SELECT 1 FROM pg_database WHERE datname = '$$DB_NAME'" | grep -q 1 || \
	(docker compose -f $(COMPOSE_FILE) exec -T $(SERVICE_NAME) \
		psql -U $${POSTGRES_USER:-postgres} -d postgres -c \
		"CREATE DATABASE \"$$DB_NAME\";" && \
	echo "Database $$DB_NAME created successfully!") || \
	echo "Database $$DB_NAME already exists or creation failed."

status: ## Show PostgreSQL container status
	@docker compose -f $(COMPOSE_FILE) ps

ps: ## Show PostgreSQL container status (alias for status)
	@docker compose -f $(COMPOSE_FILE) ps

clean: ## Stop and remove containers and volumes
	@echo "Stopping and removing containers..."
	docker compose -f $(COMPOSE_FILE) down -v
	@echo "Containers and volumes removed."

help: ## Display this help message
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \
		<target>\n\nTargets:\n"} \
		/^[a-zA-Z_-]+:.*?##/ { printf "  %-15s %s\n", $$1, $$2 }' \
		$(MAKEFILE_LIST)
