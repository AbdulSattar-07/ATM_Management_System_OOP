import os
import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import MarkdownHeaderTextSplitter

# Configuration for local vector store
CHROMA_PATH = "chroma_db"

def ingest_rules(filepath: str):
    """
    Ingests an MD file with company rules into the vector database.
    """
    if not os.path.exists(filepath):
        print(f"File {filepath} does not exist.")
        return

    with open(filepath, 'r') as f:
        content = f.read()

    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
    ]

    markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    md_header_splits = markdown_splitter.split_text(content)

    # Setup ChromaDB
    client = chromadb.PersistentClient(path=CHROMA_PATH)

    # Using a simple default embedding function (can be replaced with OpenAI)
    default_ef = embedding_functions.DefaultEmbeddingFunction()

    collection = client.get_or_create_collection(
        name="erp_standards",
        embedding_function=default_ef
    )

    # Prepare data for insertion
    ids = [f"id_{i}" for i in range(len(md_header_splits))]
    documents = [doc.page_content for doc in md_header_splits]
    metadatas = [doc.metadata for doc in md_header_splits]

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )
    print(f"Ingested {len(ids)} chunks from {filepath} into collection 'erp_standards'.")

def get_relevant_rules(query: str, n_results: int = 3):
    """
    Retrieves the most relevant chunks from the vector database.
    """
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    default_ef = embedding_functions.DefaultEmbeddingFunction()
    collection = client.get_collection(name="erp_standards", embedding_function=default_ef)

    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    return results['documents'][0]

if __name__ == "__main__":
    # Test ingestion
    ingest_rules("erp_rules.md")

    # Test retrieval
    print("\nTest Retrieval for 'PHP database connection':")
    rules = get_relevant_rules("PHP database connection")
    for rule in rules:
        print(f"- {rule}")
