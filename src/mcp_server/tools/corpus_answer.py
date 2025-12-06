"""Corpus answer tool for answering queries using TF-IDF search.

This tool searches a local corpus of documents and returns answers with citations.
"""

import re

from sklearn.feature_extraction.text import TfidfVectorizer

from mcp_server.config.settings import config
from mcp_server.schemas import AnswerWithCitations, Source

# Global variables for the TF-IDF index
# These will be initialized when the first query is made
_vectorizer = None
_matrix = None
_doc_ids: list[str] = []
_docs: list[str] = []

# Regular expression for sentence splitting
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _load_corpus() -> tuple[list[str], list[str]]:
    """Load all .txt files from the corpus directory.

    Returns:
        tuple[list[str], list[str]]: Document IDs and document texts
    """
    # TODO: Implement corpus loading

    corpus_path = config.get_corpus_path()
    paths = sorted(corpus_path.glob("*.txt"))

    ids, texts = [], []
    for _p in paths:
        # TODO: Read the file and append to ids and texts
        pass

    return ids, texts


def _ensure_index() -> None:
    """Ensure the TF-IDF index is built and ready.

    This function builds the index on first call, then reuses it.
    """
    global _vectorizer, _matrix, _doc_ids, _docs

    if _vectorizer is not None:
        return  # Already initialized

    # TODO: Load the corpus
    _doc_ids, _docs = _load_corpus()

    if not _docs:
        # Provide a fallback if no documents are found
        _doc_ids = ["README.md"]
        _docs = ["Add .txt files to data/corpus/ to enable corpus answering."]

    # TODO: Create TF-IDF vectorizer with settings from config
    _vectorizer = TfidfVectorizer(
        # TODO: Fill in parameters
        stop_words="english",
    )

    # TODO: Fit the vectorizer and transform the documents
    _matrix = _vectorizer.fit_transform(_docs)


def _synthesize_answer(text: str, limit_words: int | None = None) -> str:
    """Create a short answer snippet from a document.

    Args:
        text: The full document text
        limit_words: Maximum number of words in the snippet

    Returns:
        str: A short snippet (first 1-2 sentences, truncated to limit_words)
    """
    if limit_words is None:
        limit_words = config.max_answer_words

    # TODO: Implement answer synthesis

    return text[:400] + "…"  # Placeholder - replace this


def corpus_answer(query: str) -> AnswerWithCitations:
    """Answer a query using the document corpus.

    Args:
        query: The question or search query

    Returns:
        AnswerWithCitations: Answer with supporting sources
    """
    # TODO: Implement the full corpus answer pipeline
    # 1. Ensure the index is built
    _ensure_index()

    # 2. Transform the query using the vectorizer
    _vectorizer.transform([query])
    # 3. Calculate cosine similarity with all documents
    # 4. Get the top N documents (use config.top_sources_count)
    # 5. Create Source objects for each top document
    # 6. Generate the main answer from the best match
    # 7. Return AnswerWithCitations

    # Placeholder return - replace this with your implementation
    return AnswerWithCitations(
        answer="TODO: Implement corpus answer",
        sources=[
            Source(doc_id="example.txt", snippet="This is a placeholder", score=0.0)
        ],
    )
