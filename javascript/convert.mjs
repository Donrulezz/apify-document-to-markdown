// Convert PDF, DOCX, PPTX and XLSX files to Markdown, JSON tables and RAG chunks with the Apify Actor
// "Document to Markdown & JSON" (https://apify.com/donrulezz/document-to-markdown).
//
//   npm install
//   APIFY_TOKEN=... node convert.mjs https://example.com/report.pdf https://example.com/deck.pptx
//   (Windows PowerShell: $env:APIFY_TOKEN = "..."; node convert.mjs <urls>)
import { ApifyClient } from 'apify-client';

const urls = process.argv.slice(2);
if (urls.length === 0) urls.push('https://raw.githubusercontent.com/apache/poi/trunk/test-data/document/SampleDoc.docx');

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('donrulezz/document-to-markdown').call({
    fileUrls: urls,
    outputFormat: 'markdown',
    chunkTokens: 800,
    chunkOverlap: 100,
    tablesAsJson: true,
});

const { items } = await client.dataset(run.defaultDatasetId).listItems();
for (const item of items) {
    if (item.status !== 'ok') {
        console.log(`FAILED ${item.sourceUrl}: ${item.errorCode} - ${item.errorMessage}`);
        continue;
    }
    console.log(`OK ${item.fileName}: ${item.fileType}, ${item.billablePages} pages, ${item.wordCount} words, `
        + `${item.tableCount} tables, ${item.chunkCount} chunks`);
    console.log(item.markdown.slice(0, 300));
    for (const chunk of (item.chunks ?? []).slice(0, 2)) {
        console.log(`  chunk ${chunk.index} (${chunk.location}, ~${chunk.tokenEstimate} tokens)`);
    }
}
