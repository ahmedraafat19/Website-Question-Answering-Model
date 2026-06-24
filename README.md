# Website Question Answering Model

This project implements the NLP assignment described in `NLP project 2.docx`.
It builds a lightweight Website QA system that can ingest webpage HTML, clean
and chunk the text, retrieve relevant chunks with BM25, and return an
extractive answer through a CLI or API.

## Project Structure

```text
website_qa_model/
  src/website_qa/
    html_parser.py      # website fetching and HTML text extraction
    preprocessing.py    # cleaning, tokenization, Arabic normalization, chunking
    retrieval.py        # BM25 retrieval
    answering.py        # extractive answer selection
    crawler.py          # small same-site crawler for internal pages
    pipeline.py         # end-to-end WebsiteQASystem
    simple_server.py    # dependency-free JSON API
    api_fastapi.py      # FastAPI version
  data/sample_site.html # local demo website page
  tests/test_pipeline.py
  API_DOCUMENTATION.md
  PROFESSOR_QA.md
```

## Quick Demo

From this folder:

```bash
PYTHONPATH=src python3 -m website_qa.cli \
  --html data/sample_site.html \
  --question "ماذا يقدم قسم الفتاوى في إسلام ويب؟"
```

Expected answer:

```text
قسم الفتاوى في إسلام ويب يقدم فتاوى شرعية مبنية على الكتاب والسنة...
```

Chosen website from the assignment file: `https://www.islamweb.net/ar/`.

Live IslamWeb crawl demo:

```bash
PYTHONPATH=src python3 -m website_qa.cli \
  --url https://www.islamweb.net/ar/ \
  --crawl \
  --max-pages 12 \
  --question "هل يجوز أخذ مبلغ تقديري عند الصلح في السرقة؟"
```

Expected answer:

```text
فإذا غلب على ظن المسروق منه أن قيمة المسروقات لا تنقص عن هذا المبلغ، فلا نرى حرجًا عليه في أخذه...
```

## Run Tests

```bash
PYTHONPATH=src python3 -m unittest discover tests
```

## Run The API

Dependency-free API:

```bash
PYTHONPATH=src python3 -m website_qa.simple_server --port 8000
```

Then open `http://127.0.0.1:8000`. The page is in English and uses
`https://www.islamweb.net/ar/` as the selected Arabic website example.

FastAPI API:

```bash
python3 -m pip install -r requirements.txt
PYTHONPATH=src uvicorn website_qa.api_fastapi:app --reload --port 8000
```

See `API_DOCUMENTATION.md` for endpoint examples.

## Main Design Choice

The project uses a retrieval-first extractive QA pipeline. This means it first
finds the most relevant website chunks and then selects the best sentence or
list as the answer. It can also crawl relevant internal pages on the same site,
which is important when the homepage links to the real answer page.
