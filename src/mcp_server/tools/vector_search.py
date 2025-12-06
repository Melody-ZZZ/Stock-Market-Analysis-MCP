"""Vector search tool using Qdrant for semantic search."""

from mcp_server.utils import get_vector_index


def search_news(query: str, top_k: int = 5, return_nodes: bool = False) -> str:
    """Search market news for relevant information.

    Arguments:
        query: Research query to search for
        top_k: Number of top results to return
        return_nodes: If want nodes as output

    Returns:
        Formatted string with relevant paper excerpts
    """
    index = get_vector_index()
    retriever = index.as_retriever(similarity_top_k=top_k)

    nodes = retriever.retrieve(query)

    if return_nodes:
        return nodes

    if not nodes:
        return "No relevant news found in the database."

    results = []
    for i, node in enumerate(nodes, 1):
        results.append(f"Result {i}:")
        results.append(f"Score: {node.score:.3f}")
        results.append(f"Title: {node.metadata.get('title', 'Unknown')}")
        results.append(f"Summary: {node.text}")
        results.append(f"Link to full ariticle: {node.metadata.get('link')}")
        results.append("")

    return "\n".join(results)
