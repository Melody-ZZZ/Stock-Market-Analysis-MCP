# Market News MCP Server

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) server for financial market analysis. It exposes a suite of tools that let AI assistants fetch news, analyze sentiment, retrieve prices, and predict next-day stock returns — all through a standard MCP interface.

## Architecture

The server combines two storage layers:
- **SQLite** (`data/market_news.db`) — stores fetched news articles and computed sentiment/price tables
- **Qdrant** (`data/qdrant_db/`) — vector database for semantic search over news text, powered by OpenAI embeddings

```
.
├── data/
│   ├── market_news.db       # SQLite: news, prices, and sentiment tables
│   └── qdrant_db/           # Qdrant: vector store for semantic search
├── models/                  # Trained Random Forest models (per ticker)
├── src/
│   ├── mcp_chatbot.py       # Example chatbot client
│   └── mcp_server/
│       ├── config/
│       │   └── settings.py  # App settings (name, host, port)
│       ├── scripts/
│       │   ├── load_vector_db.py  # Embeds news articles into Qdrant
│       │   └── store_news.py      # Writes fetched news into SQLite
│       ├── tools/
│       │   ├── fetch_news.py           # MarketAux API → SQLite
│       │   ├── fetch_prices.py         # yfinance → SQLite
│       │   ├── news_sentiment.py       # Daily sentiment aggregation
│       │   ├── performance_analytics.py # Sentiment + abnormal return vs SPY
│       │   ├── predict_return.py       # Inference with trained model
│       │   ├── train_model.py          # Random Forest training
│       │   └── vector_search.py        # Qdrant semantic search
│       ├── server.py    # FastMCP server — tool registration
│       ├── schemas.py   # Pydantic I/O schemas
│       └── utils.py     # Qdrant / embedding helpers
├── tests/
│   ├── manual_server_test.py       # End-to-end manual test script
│   └── mcp_server/                 # pytest test suite
├── docker-compose.yaml  # App + Qdrant service definitions
├── Dockerfile           # Main application image
├── Makefile             # Project automation commands
└── pyproject.toml       # Dependencies (managed by uv)
```

## Tools

| Tool | Description |
|------|-------------|
| `fetch_market_news` | Fetches news for a list of tickers over a date range via the [MarketAux API](https://www.marketaux.com/) and stores results in SQLite |
| `fetch_market_prices` | Retrieves OHLCV price data via yfinance and stores it in SQLite |
| `aggregate_sentiment_score` | Computes daily average sentiment per ticker from stored news |
| `analyze_stock_performance` | Calculates abnormal return vs SPY and combines it with sentiment trends |
| `train_prediction_model` | Trains a Random Forest regressor + classifier on sentiment/price features to predict next-day returns |
| `predict_stock_return` | Runs inference with the trained model to predict next-day return and price |
| `search_market_news` | Performs semantic search over stored news using Qdrant vector similarity |

### Typical workflow

```
fetch_market_news → fetch_market_prices → aggregate_sentiment_score
    → analyze_stock_performance
    → train_prediction_model → predict_stock_return
```

## Quick Start

### Prerequisites

- **Docker** and **Docker Compose**
- **Make**
- **Node.js** (optional — for MCP Inspector)

### 1. Configure environment

Copy `.env.example` to `.env` and fill in your API keys:

```
NEWS_API_KEY=<your MarketAux API key>
OPENAI_API_KEY=<your OpenAI key, used for embeddings>
ANTHROPIC_API_KEY=<your Anthropic key, used by the chatbot client>
```

### 2. Build and start services

```bash
make build-only      # Build the Docker image
make run-services    # Start the Qdrant vector database
```

### 3. Load the vector database

```bash
make load-db         # Embed stored news articles into Qdrant
```

### 4. Run tests

```bash
make test
```

## Running the Server

Start an interactive shell inside the container:

```bash
make run-interactive
```

Then run the server (STDIO transport, for use with MCP Inspector or Claude Desktop):

```bash
uv run python -m mcp_server.server
```

For HTTP transport:

```bash
uv run python -m mcp_server.server --http
```

## Connecting to the Server

### MCP Inspector

```bash
# On your host machine
npx @modelcontextprotocol/inspector
```

In the Inspector UI, connect via **STDIO** transport with command: `./run_mcp_server.sh`

### Claude Desktop / Claude Code

Add to your MCP client config:

```json
{
  "mcpServers": {
    "market-news": {
      "command": "./run_mcp_server.sh"
    }
  }
}
```

### Chatbot client

```bash
make run-chatbot
```

### VS Code / Cursor devcontainer

```bash
make devcontainer
# Then: "Dev Containers: Reopen in Container" from the Command Palette
```

## Development

### Running tests

```bash
make test

# Or run a specific file inside the container
make run-interactive
uv run pytest tests/mcp_server/test_fetch_news.py -v
```

### Linting and formatting

This project uses [`ruff`](https://docs.astral.sh/ruff/) enforced by [`pre-commit`](https://pre-commit.com/):

```bash
pre-commit install        # Install hooks
pre-commit run --all-files

ruff check .              # Lint
ruff format .             # Format
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `NEWS_API_KEY` | Yes | [MarketAux](https://www.marketaux.com/) API key for fetching news |
| `OPENAI_API_KEY` | Yes | OpenAI key for generating news embeddings |
| `ANTHROPIC_API_KEY` | For chatbot | Anthropic key used by the MCP chatbot client |
