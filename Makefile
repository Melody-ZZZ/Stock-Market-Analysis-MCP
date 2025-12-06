
# Default target
.DEFAULT_GOAL := help

# general
mkfile_path := $(abspath $(firstword $(MAKEFILE_LIST)))
current_dir := $(notdir $(patsubst %/,%,$(dir $(mkfile_path))))
current_abs_path := $(subst Makefile,,$(mkfile_path))

# PROJECT_NAME
project_name := "2025-autumn-mcp"
project_dir := "$(current_abs_path)"

# environment variables (optional - .env may not exist)
-include .env

# Build Docker image 
# Optional data directory mount (if DATA_DIR is set)
mount_data := $(if $(DATA_DIR),-v $(DATA_DIR):/project/data,)

.PHONY: build-only run-interactive run-services stop-services clear-db load-db test-search test clean help devcontainer build-chatbot run-chatbot run-chatbot-interactive

# Build Docker image 
build-only: ## Build Docker image only
	docker compose build

run-interactive: build-only ## Run interactive bash session in container
	docker compose run --rm --service-ports $(mount_data) $(project_name) /bin/bash

run-services: ## Start Qdrant service in detached mode
	docker compose up qdrant -d

stop-services: ## Stop Qdrant service without deleting volumes
	docker compose stop qdrant


clear-db: build-only ## Clear all collections from Qdrant database
	docker compose run --rm $(mount_data) $(project_name) uv run python -m mcp_server.scripts.clear_vector_db --all

load-db: build-only ## Load sample papers into Qdrant vector database
	docker compose run --rm $(mount_data) $(project_name) uv run python -m mcp_server.scripts.load_vector_db

test-search: build-only ## Test vector search functionality
	docker compose run --rm $(mount_data) $(project_name) uv run python -m mcp_server.scripts.test_vector_search

test: build-only ## Run all tests with pytest
	docker compose run --rm $(mount_data) $(project_name) uv run python -m pytest -v

clean: ## Clean up Docker images and containers
	docker compose down --rmi all --volumes --remove-orphans
	docker image prune -f

devcontainer: ## Build and prepare devcontainer (run this before opening in VS Code/Cursor)
	docker compose build
	@echo "Dev container ready! Open this folder in VS Code/Cursor and select 'Reopen in Container'"

# Chatbot commands
build-chatbot: ## Build chatbot Docker image
	docker build -f Dockerfile.chatbot -t mcp-chatbot .

run-chatbot: build-chatbot ## Run chatbot with volume mapping (requires ANTHROPIC_API_KEY env var)
	docker run --rm -it -v "$$(pwd)/data:/app/data" --env-file .env mcp-chatbot

help: ## Show this help message
	@echo "Available commands:"
	@echo ""
	@echo "  build-only        Build Docker image only"
	@echo "  build-chatbot     Build chatbot Docker image"
	@echo "  clean             Clean up Docker images and containers"
	@echo "  clear-db          Clear all collections from Qdrant database"
	@echo "  devcontainer      Build and prepare devcontainer for VS Code/Cursor"
	@echo "  help              Show this help message"
	@echo "  load-db           Load sample papers into Qdrant vector database"
	@echo "  run-chatbot       Run chatbot with volume mapping (papers persist on host)"
	@echo "  run-interactive   Run interactive bash session in container"
	@echo "  run-services      Start Qdrant service in detached mode"
	@echo "  stop-services     Stop Qdrant service without deleting volumes"
	@echo "  test              Run all tests with pytest"
	@echo "  test-search       Test vector search functionality"
	@echo ""
	@echo "Optional environment variables (.env file):"
	@echo "  DATA_DIR - Custom data directory path (defaults to ./data)"
	@echo "  ANTHROPIC_API_KEY - Required for chatbot functionality"
	@echo ""
	@echo "Quick start:"
	@echo "  1. make run-services    # Start Qdrant"
	@echo "  2. make load-db         # Load sample papers"
	@echo "  3. make test-search     # Test vector search"
	@echo ""
	@echo "Chatbot usage:"
	@echo "  1. make run-chatbot              # Run chatbot (papers persist on host)"
	@echo "  2. Use /prompts to list available prompts"
	@echo "  3. Use /prompt <name> <args> to execute prompts"
	@echo "  4. Papers are automatically saved to ./data/sample_papers on your host"
	@echo ""


