# Professor Discussion Notes

## Project Idea

This project is a Website Question Answering model. It takes website content,
cleans it, splits it into chunks, retrieves the chunks most related to the
question, and returns an answer with source evidence.

## Why This Approach Was Used

We used a retrieval-first QA pipeline because website pages can be long. Sending
the whole website to a model is inefficient, so we first find the most relevant
paragraphs and only answer from those paragraphs.

We used an extractive answerer instead of a fully generative model because the
project should be easy to run locally and safer for factual answers. Extractive
QA copies the best sentence from the website content, so it is less likely to
invent information.

We used BM25 for retrieval because it is a classic Information Retrieval
algorithm, works well for keyword-based questions, and does not require training
data or GPU resources. It is also easy to explain mathematically: terms that
match the question increase the score, rare terms are more important, and very
long chunks are normalized.

We used chunking because models and retrievers work better on focused text
segments than on a full page. Each chunk keeps its source URL and title so the
answer can show evidence.

We added a same-site crawler because many websites keep details on internal
pages. For this implementation, the chosen website is IslamWeb:
`https://www.islamweb.net/ar/`. It is suitable because it is Arabic and has many
question-and-answer pages. The crawler can follow links from the homepage or
fatwa listings to the individual fatwa page where the real answer exists.

We used a FastAPI-compatible API design because the assignment asks for API
deployment. The project also includes a dependency-free server so it can still
be demonstrated on machines where FastAPI is not installed.

## Pipeline Steps

1. Data collection: fetch HTML from a URL or load local HTML.
2. HTML parsing: extract useful text from titles, headings, paragraphs, and list
   items while ignoring scripts and styles.
3. Preprocessing: clean spaces, normalize Arabic characters, tokenize words, and
   remove common stopwords.
4. Chunking: split long page text into sentence-based chunks.
5. Crawling: follow relevant same-site links when using `/ask-website`.
6. Retrieval: rank chunks with BM25.
7. Answering: select the best matching sentence or list from the retrieved chunks.
8. API: expose `/ingest`, `/ask`, `/ask-website`, `/health`, and `/reset`.

## Questions You May Be Asked

**Why not use GPT directly?**

Because direct generation can hallucinate and may need paid APIs or internet
access. This project focuses on grounded answers from the website itself.

**Why not use BERT?**

BERT-style extractive QA is strong, but it usually needs the `transformers`
library and a downloaded model. BM25 plus extractive sentence selection is
lighter, explainable, and suitable for a student demo. BERT can be added later
as a stronger answer extraction layer.

**What is BM25?**

BM25 is a ranking algorithm. It gives a high score to chunks containing important
query terms, especially rare terms, while reducing bias toward very long chunks.

**What is RAG?**

RAG means Retrieval-Augmented Generation. In this project, we use the retrieval
part and a controlled extractive answer step. A future version could replace the
extractive answerer with T5, GPT, or another generator.

**Why chunk the website text?**

Chunking makes retrieval more accurate. If a whole page is one document, the
retriever may return too much unrelated text. Smaller chunks help locate the
exact paragraph that answers the question.

**How do you know the answer is correct?**

The API returns source chunks with each answer. During discussion, show the
source preview and explain that the answer is grounded in the retrieved website
text.

**Why did we add crawling?**

Because a homepage often contains only links and summaries. Crawling lets the
system follow relevant internal links, such as an individual IslamWeb fatwa page,
before answering.

**Does it support Arabic websites?**

The tokenizer supports Arabic Unicode characters and includes simple Arabic
normalization, such as unifying different forms of Alef, removing diacritics,
and lightly normalizing common Arabic prefixes and suffixes. The demo uses
IslamWeb Arabic content, so Arabic questions return Arabic extractive answers.

**Why is the answer Arabic?**

Because the answerer is extractive. It selects the best matching sentence from
the indexed Arabic website text instead of translating or generating a new
sentence. If the indexed source is Arabic, the returned answer is Arabic.

**Why is the UI English but the answer Arabic?**

The UI is only the application interface, so it can stay English. The question
and answer are Arabic because the selected website content is Arabic and the
answer is grounded in Arabic source text.

**What are the limitations?**

The current answerer is sentence-based, so it may struggle when the answer must
combine information from many paragraphs. It also depends on the quality of the
retrieved text; if a website blocks scraping or hides content in JavaScript, a
browser-based scraper such as Selenium would be needed.

**How can it be improved?**

Add a transformer QA model such as DistilBERT for answer span extraction, use
dense embeddings with FAISS for semantic search, crawl multiple pages
automatically, and add a web interface or chatbot.
