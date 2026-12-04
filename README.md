# PDF, DOCX, PPTX, XLSX to Markdown & RAG chunks: Python, JavaScript, LangChain, n8n and MCP examples

Ready-to-run examples for the Apify Actor **[Document to Markdown & JSON](https://apify.com/donrulezz/document-to-markdown)**. It turns PDF, Word, PowerPoint and Excel files into:

- **clean Markdown**: headings, lists and tables, with multi-column PDFs read in the right order;
- **JSON tables**: headers + rows, with Excel numbers and dates kept typed;
- **RAG chunks** (~800 tokens, configurable): each chunk carries its **page, slide or sheet** and its section path, so answers can cite sources;
- **PowerPoint speaker notes and chart data**.

You need no AI model and no API key besides your Apify token. You pay **$0.004 per converted document** (up to 50 pages), plus **$0.008 per scanned PDF page** read with OCR, and **failed files are free**: private links, password-protected files and old .doc files come back with an `errorCode`.

| Example | What it does |
|---|---|
| [`python/convert.py`](python/convert.py) | Converts files and saves `output/<file>.md` + `<file>.chunks.json` |
| [`python/langchain_documents.py`](python/langchain_documents.py) | Returns LangChain `Document`s, one per chunk, with page/slide metadata |
| [`javascript/convert.mjs`](javascript/convert.mjs) | The same in Node.js with `apify-client` |
| [`n8n/document-to-rag-chunks.json`](n8n/document-to-rag-chunks.json) | n8n workflow: file links → Markdown → one item per chunk (add your vector store) |
| [MCP config](#use-it-from-ai-agents-mcp) | Let Claude, Cursor or any MCP client convert documents |

## Get an Apify token

Create a free account at [apify.com](https://apify.com), then copy your token from **Console → Settings → API & Integrations**.

```bash
export APIFY_TOKEN=your_token            # Windows PowerShell: $env:APIFY_TOKEN = "your_token"
```

## Python

```bash
cd python
pip install -r requirements.txt
python convert.py https://example.com/report.pdf https://example.com/deck.pptx
```

```
OK      background-checks.pdf: pdf, 1 pages, 1736 words, 1 tables, 4 chunks
        first table (page 1): ['State / Territory', 'Permit Handgun Long Gun ...', ...]
OK      SampleShow.pptx: pptx, 2 pages, 72 words, 0 tables, 1 chunks
        first chunk (slides 1-2, ~98 tokens): '## Slide 1: Title of the first slide ...'
FAILED  https://example.com/missing.pdf: NOT_FOUND - The file was not found (HTTP 404).
```

The core of it:

```python
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("donrulezz/document-to-markdown").call(run_input={
    "fileUrls": ["https://example.com/report.pdf"],
    "chunkTokens": 800,
    "chunkOverlap": 100,
})
for item in client.dataset(run.default_dataset_id).iterate_items():   # run["defaultDatasetId"] on apify-client 2.x
    print(item["markdown"][:500])
    for chunk in item["chunks"]:
        print(chunk["location"], chunk["headingPath"], chunk["tokenEstimate"])
```

## LangChain (RAG)

```bash
pip install -r requirements-langchain.txt
python langchain_documents.py https://arxiv.org/pdf/1706.03762
```

```
15 documents
- page 1 | Attention Is All You Need > Abstract | ...
- pages 1-2 | Attention Is All You Need > Introduction | ...
- pages 2-3 | Attention Is All You Need > 3 Model Architecture | ...
```

Each `Document` has `metadata` with `source`, `file_name`, `location` (`"pages 3-4"`, `"slide 7"`, `"sheet Sales"`), `location_start`/`location_end` and `section`. Pass them to any vector store: `Chroma.from_documents(docs, embeddings)`.

## JavaScript / Node.js

```bash
cd javascript
npm install
node convert.mjs https://example.com/contract.docx
```

## n8n

1. In n8n, **Import from file** → `n8n/document-to-rag-chunks.json`.
2. Create a **Header Auth** credential: name `Authorization`, value `Bearer YOUR_APIFY_TOKEN`, and select it in the **Convert with Apify** node.
3. Put your links in **Document links**. Google Drive, Dropbox and OneDrive share links work if the file is shared with "anyone with the link".
4. Run it. Each output item is one chunk (`text`, `location`, `headingPath`, `fileName`). Connect Pinecone, Qdrant, Supabase or PGVector after **One item per chunk**.

The workflow calls `POST https://api.apify.com/v2/acts/donrulezz~document-to-markdown/run-sync-get-dataset-items`, which runs the Actor and returns the results in one request. Make, Zapier or any HTTP client can call the same endpoint.

## Use it from AI agents (MCP)

Add the Apify MCP server with this Actor loaded as a tool. For Cursor, Claude Code or any client that accepts a URL and headers:

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com/?tools=actors,donrulezz/document-to-markdown",
      "headers": { "Authorization": "Bearer YOUR_APIFY_TOKEN" }
    }
  }
}
```

The tool appears as `donrulezz--document-to-markdown`. Then ask: *"Convert this PowerPoint to Markdown with speaker notes: https://…/deck.pptx"*.

## Output fields

One item per file: `status`, `fileName`, `fileType`, `title`, `pageCount` / `slideCount` / `sheetCount`, `wordCount`, `markdown`, `tables[]` (`location`, `headers`, `rows`), `chunks[]` (`text`, `tokenEstimate`, `location`, `locationStart`, `locationEnd`, `headingPath`), `billablePages`, `truncated`, `warnings` and, for failed files, `errorCode` + `errorMessage`. The [Actor page](https://apify.com/donrulezz/document-to-markdown) has the full list and pricing.

Ready-made Actor tasks: [PPTX to Markdown with speaker notes](https://apify.com/donrulezz/document-to-markdown/examples/pptx-to-markdown-speaker-notes) · [DOCX to Markdown](https://apify.com/donrulezz/document-to-markdown/examples/docx-to-markdown) · [XLSX to JSON tables](https://apify.com/donrulezz/document-to-markdown/examples/xlsx-to-json-tables) · [PDF tables to JSON](https://apify.com/donrulezz/document-to-markdown/examples/pdf-tables-to-json) · [PDF to RAG chunks](https://apify.com/donrulezz/document-to-markdown/examples/pdf-to-rag-chunks) · [Two-column PDF to Markdown](https://apify.com/donrulezz/document-to-markdown/examples/research-paper-pdf-to-markdown)

## License

The examples in this repository are MIT licensed. The Actor itself runs on Apify and is billed per converted document.
