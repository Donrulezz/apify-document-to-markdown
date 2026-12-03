"""Turn PDF / DOCX / PPTX / XLSX files into LangChain Documents (one per RAG chunk, with page or slide
metadata) using the Apify Actor "Document to Markdown & JSON" (https://apify.com/donrulezz/document-to-markdown).

    pip install -r requirements-langchain.txt
    export APIFY_TOKEN=...
    python langchain_documents.py https://arxiv.org/pdf/1706.03762

Pass the returned Documents to any vector store, e.g. `Chroma.from_documents(docs, embeddings)`.
"""
import os
import sys

from apify_client import ApifyClient
from langchain_core.documents import Document

ACTOR = "donrulezz/document-to-markdown"


def load_documents(urls: list[str], chunk_tokens: int = 800, overlap: int = 100) -> list[Document]:
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR).call(run_input={"fileUrls": urls, "chunkTokens": chunk_tokens,
                                              "chunkOverlap": overlap, "tablesAsJson": False})
    dataset_id = getattr(run, "default_dataset_id", None) or run["defaultDatasetId"]
    docs = []
    for item in client.dataset(dataset_id).iterate_items():
        if item["status"] != "ok":
            print(f"skipped {item['sourceUrl']}: {item['errorCode']}", file=sys.stderr)
            continue
        for chunk in item["chunks"]:
            docs.append(Document(
                page_content=chunk["text"],
                metadata={
                    "source": item["sourceUrl"],
                    "file_name": item["fileName"],
                    "file_type": item["fileType"],
                    "title": item.get("title"),
                    "location": chunk["location"],          # e.g. "pages 3-4", "slide 7", "sheet Sales"
                    "location_start": chunk.get("locationStart"),
                    "location_end": chunk.get("locationEnd"),
                    "section": chunk.get("headingPath"),    # e.g. "3 Model Architecture > 3.2 Attention"
                    "chunk_index": chunk["index"],
                },
            ))
    return docs


if __name__ == "__main__":
    documents = load_documents(sys.argv[1:] or ["https://arxiv.org/pdf/1706.03762"])
    print(f"{len(documents)} documents")
    for doc in documents[:3]:
        print("-", doc.metadata["location"], "|", doc.metadata["section"], "|", doc.page_content[:80].replace("\n", " "))
