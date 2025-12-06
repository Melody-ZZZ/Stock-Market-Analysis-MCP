"""Clear all collections from Qdrant vector database."""

import argparse
import logging

from mcp_server.utils import config, get_qdrant_client

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def clear_collection(collection_name: str) -> None:
    """Clear a specific collection from Qdrant."""
    client = get_qdrant_client()

    if client.collection_exists(collection_name):
        logger.info(f"Deleting collection '{collection_name}'...")
        client.delete_collection(collection_name)
        logger.info(f"✓ Collection '{collection_name}' deleted successfully")
    else:
        logger.info(f"Collection '{collection_name}' does not exist")


def list_collections() -> None:
    """List all collections in Qdrant."""
    client = get_qdrant_client()
    collections = client.get_collections()

    if not collections.collections:
        logger.info("No collections found in Qdrant")
        return

    logger.info("Existing collections:")
    for collection in collections.collections:
        logger.info(f"  - {collection.name}")


def main() -> None:
    """Clear collections from Qdrant vector database."""
    parser = argparse.ArgumentParser(
        description="Clear collections from Qdrant vector database"
    )
    parser.add_argument(
        "--collection",
        default=config.COLLECTION_NAME,
        help=f"Collection name to delete (default: {config.COLLECTION_NAME})",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all existing collections",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Delete all collections",
    )

    args = parser.parse_args()

    if args.list:
        list_collections()
        return

    if args.all:
        logger.info("Deleting all collections...")
        client = get_qdrant_client()
        collections = client.get_collections()

        if not collections.collections:
            logger.info("No collections to delete")
            return

        for collection in collections.collections:
            clear_collection(collection.name)
    else:
        clear_collection(args.collection)


if __name__ == "__main__":
    main()
