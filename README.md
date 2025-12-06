# Market News MCP Server

## Project Overview

This project provides a Model Context Protocol (MCP) server for financial market analysis. It offers a suite of tools to fetch market news, analyze sentiment, retrieve stock prices, and explore correlations between news sentiment and price movements. The server is designed to be consumed by MCP-aware clients, including AI assistants, to augment financial analysis workflows.

The system leverages a combination of a traditional SQLite database for storing news articles and a Qdrant vector database for powerful semantic search capabilities. It is containerized with Docker for easy deployment and consistent environments.

## Features & Tools

The MCP server exposes the following tools for analysis:

- **`fetch_news`**: Fetches the latest market news from various sources.
- **`fetch_prices`**: Retrieves historical and current stock prices for specified tickers.
- **`news_sentiment`**: Analyzes the sentiment of news articles to gauge market mood.
- **`sentiment_price`**: Investigates the relationship between news sentiment and stock price changes.
- **`performance_analytics`**: Calculates key performance indicators and analytics for financial instruments.
- **`predict_return`**: Uses a model to predict potential stock returns based on available data.
- **`vector_search`**: Performs semantic search over the news corpus to find articles related to a specific query, powered by Qdrant.

## Project Structure

```
.
├── data/
│   ├── market_news.db       # SQLite database for storing news articles
│   └── qdrant_db/           # Qdrant vector database for semantic search
├── src/
│   ├── mcp_chatbot.py       # Example chatbot client for interacting with the server
│   └── mcp_server/          # MCP server implementation
│       ├── config/
│       │   └── settings.py    # Application settings
│       ├── scripts/           # Helper scripts for database management
│       │   ├── load_vector_db.py # Loads data into Qdrant
│       │   └── store_news.py     # Stores fetched news into SQLite
│       ├── tools/             # MCP tools for financial analysis
│       │   ├── corpus_answer.py
│       │   ├── fetch_news.py
│       │   ├── fetch_prices.py
│       │   ├── news_sentiment.py
│       │   ├── performance_analytics.py
│       │   ├── predict_return.py
│       │   ├── sentiment_price.py
│       │   ├── text_profile.py
│       │   └── vector_search.py
│       ├── server.py          # Main FastMCP server application
│       ├── schemas.py         # Pydantic models for tool inputs/outputs
│       └── utils.py           # Utility functions
├── tests/
│   ├── manual_server_test.py # Script for manual end-to-end testing
│   └── mcp_server/          # Pytest tests for MCP tools
├── docker-compose.yaml      # Docker services definition (e.g., Qdrant)
├── Dockerfile               # Main application Dockerfile
├── Makefile                 # Project automation commands (build, test, run)
├── pyproject.toml           # Python dependencies (managed by uv)
└── README.md
```

## Quick Start

### Prerequisites

Ensure you have the following installed on your host machine:
- **Docker**: For running the application and services in containers.
- **Make**: For using the simplified project commands.
- **Node.js**: Required for the optional MCP Inspector testing tool.

### Setup & Installation

1.  **Build the Docker Image**:
    This command builds the main application image with all necessary dependencies.
    ```bash
    make build-only
    ```

2.  **Run Dependent Services**:
    This starts the Qdrant vector database service, which is required for semantic search.
    ```bash
    make run-services
    ```

3.  **Load Databases**:
    This script populates the SQLite and Qdrant databases with initial news data.
    ```bash
    make load-db
    ```

4.  **Run Tests**:
    Verify that the setup is correct and all components are functioning as expected.
    ```bash
    make test
    ```

## Usage

### Running the Server

To start the MCP server, first enter an interactive shell inside the container:

```bash
make run-interactive
```

Once inside the container's shell, run the server:

```bash
uv run python -m mcp_server.server
```

The server will now be running and ready to accept connections.

### Interacting with the Server

You can interact with the running server in several ways:

1.  **Manual Test Script**:
    Run the provided script to send predefined requests to the tools and see their outputs.
    ```bash
    # In a separate terminal, while the server is running
    make run-interactive
    uv run python tests/manual_server_test.py
    ```

2.  **MCP Inspector (Recommended)**:
    Use the official MCP Inspector for a rich, interactive UI to explore and test tools.
    - Start the server as described above.
    - On your **host machine** (not in the container), run:
      ```bash
      npx @modelcontextprotocol/inspector
      ```
    - In the Inspector UI, connect to the server using the **STDIO** transport option with the command: `./run_mcp_server.sh`.

### Development with VS Code/Cursor

For an integrated development experience, you can use the provided devcontainer configuration:

```bash
# Prepare the devcontainer
make devcontainer

# In VS Code/Cursor, use the Command Palette (Cmd/Ctrl+Shift+P)
# and select "Dev Containers: Reopen in Container".
```

## Testing and Code Quality

### Running Tests

To run the full suite of automated tests:
```bash
make test
```

To run a specific test file:
```bash
# Enter an interactive session first
make run-interactive
# Then run the test
uv run pytest tests/mcp_server/test_fetch_news.py -v
```

### Code Style

We use [`ruff`](https://docs.astral.sh/ruff/) for linting and formatting, enforced by [`pre-commit`](https://pre-commit.com/). The checks run automatically before each commit.

To manually run the checks inside the container:
```bash
# Install the pre-commit hooks
pre-commit install

# Run checks on all files
pre-commit run --all-files
```

You can also run `ruff` directly:
```bash
# Check for linting errors
ruff check .

# Format code
ruff format .
```
