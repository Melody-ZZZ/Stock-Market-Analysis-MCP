"""Load sample scientific papers into Qdrant vector database."""

import argparse
import logging
import sqlite3

from llama_index.core import Document, VectorStoreIndex

from mcp_server.utils import (
    config,
    get_embed_model,
    get_qdrant_client,
    init_storage_context,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def check_collection_exists() -> bool:
    """Check if the collection already exists in Qdrant."""
    client = get_qdrant_client()
    return client.collection_exists(config.COLLECTION_NAME)


def main() -> None:
    """Load papers from data/sample_papers into Qdrant using shared utilities."""
    parser = argparse.ArgumentParser(
        description="Load market news into Qdrant vector database"
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        default=False,
        help="Overwrite existing collection if it exists (default: False)",
    )

    args = parser.parse_args()

    # Check if collection exists
    if check_collection_exists():
        if args.overwrite:
            logger.info(
                "Collection '%s' exists. Overwriting...", config.COLLECTION_NAME
            )
        else:
            logger.info(
                "Collection '%s' already exists. Use --overwrite to replace it.",
                config.COLLECTION_NAME,
            )
            logger.info("Exiting without changes.")
            return

    # Check for news
    if not config.NEWS_DB.exists():
        raise FileNotFoundError(f"Database not found: {config.NEWS_DB}")

    # Load news
    logger.info("Loading documents...")
    conn = sqlite3.connect(config.NEWS_DB)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            ticker,
            source,
            title,
            summary,
            link,
            published,
            sentiment
        FROM news_articles
        ORDER BY published DESC
    """)

    rows = cursor.fetchall()

    if not rows:
        print("No news found in database.")
        return []

    # Convert rows → Document objects
    docs = [
        Document(
            text=row["summary"],
            metadata={
                "ticker": row["ticker"],
                "source": row["source"],
                "title": row["title"],
                "link": row["link"],
                "published": row["published"],
                "sentiment": row["sentiment"],
            },
        )
        for row in rows
    ]
    logger.info("Loaded %d news database")

    # Setup storage context
    logger.info("Connecting to Qdrant...")
    storage_context = init_storage_context(
        config.COLLECTION_NAME, create_collection_if_missing=True
    )

    # Get embedding model
    embed_model = get_embed_model()

    # Create index and load documents
    logger.info("Creating vector index and storing embeddings...")
    VectorStoreIndex.from_documents(
        docs,
        storage_context=storage_context,
        embed_model=embed_model,
        show_progress=True,
    )

    logger.info("✓ Successfully loaded %d chunks into Qdrant", len(rows))
    logger.info("  Collection name: %s", config.COLLECTION_NAME)


if __name__ == "__main__":
    main()
