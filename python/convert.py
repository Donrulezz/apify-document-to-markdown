"""Convert PDF, DOCX, PPTX and XLSX files to Markdown, JSON tables and RAG chunks with the Apify Actor
"Document to Markdown & JSON" (https://apify.com/donrulezz/document-to-markdown).

    pip install -r requirements.txt
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN = "..."
    python convert.py https://example.com/report.pdf https://example.com/deck.pptx

Each file's Markdown is saved to ./output/<file>.md and the chunks to ./output/<file>.chunks.json.
Failed files (private links, password-protected files, old .doc files) come back with an errorCode and are not charged.
Scanned PDF pages are read with OCR (charged per OCR page; set "ocr": False to skip them).
"""
import json
import os
import re
import sys
from pathlib import Path

from apify_client import ApifyClient

ACTOR = "donrulezz/document-to-markdown"


def dataset_id_of(run) -> str:
    # apify-client 2.x returns a dict, 3.x returns a model object
    return getattr(run, "default_dataset_id", None) or run["defaultDatasetId"]


def main(urls: list[str]) -> None:
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR).call(run_input={
        "fileUrls": urls,
        "outputFormat": "markdown",
        "chunkTokens": 800,      # 0 = no chunks
        "chunkOverlap": 100,
        "tablesAsJson": True,
        "includeSpeakerNotes": True,
    })
    out = Path("output")
    out.mkdir(exist_ok=True)
    for item in client.dataset(dataset_id_of(run)).iterate_items():
        if item["status"] != "ok":
            print(f"FAILED  {item['sourceUrl']}: {item['errorCode']} - {item['errorMessage']}")
            continue
        stem = re.sub(r"[^\w.-]+", "_", item["fileName"]).rsplit(".", 1)[0] or "document"
        (out / f"{stem}.md").write_text(item["markdown"], encoding="utf-8")
        (out / f"{stem}.chunks.json").write_text(json.dumps(item.get("chunks", []), indent=2, ensure_ascii=False),
                                                 encoding="utf-8")
        print(f"OK      {item['fileName']}: {item['fileType']}, {item['billablePages']} pages, "
              f"{item['wordCount']} words, {item['tableCount']} tables, {item['chunkCount']} chunks")
        for table in item.get("tables", [])[:1]:
            print(f"        first table ({table['location']}): {table['headers']}")
        for chunk in item.get("chunks", [])[:1]:
            print(f"        first chunk ({chunk['location']}, ~{chunk['tokenEstimate']} tokens): "
                  f"{chunk['text'][:100]!r}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["https://raw.githubusercontent.com/apache/poi/trunk/test-data/slideshow/SampleShow.pptx"])
