# Website QA Model API Documentation

Base URL for local demo:

```text
http://127.0.0.1:8000
```

Opening that URL in the browser shows the built-in web interface. The JSON API
routes below are used by the interface and can also be called directly.

## Run the API

Dependency-free server:

```bash
PYTHONPATH=src python3 -m website_qa.simple_server --port 8000
```

FastAPI server, after installing requirements:

```bash
python3 -m pip install -r requirements.txt
PYTHONPATH=src uvicorn website_qa.api_fastapi:app --reload --port 8000
```

FastAPI automatically provides interactive docs at:

```text
http://127.0.0.1:8000/docs
```

## GET /health

Checks whether the API is running and shows how many documents/chunks are indexed.

Example response:

```json
{
  "status": "ok",
  "documents": 1,
  "chunks": 1
}
```

## POST /ingest

Adds website pages or raw HTML documents to the QA index.

Request body:

```json
{
  "urls": ["https://www.islamweb.net/ar/"],
  "html_documents": [
    {
      "source_url": "عينة إسلام ويب",
      "html": "<html lang=\"ar\"><body><p>قسم الفتاوى يقدم فتاوى شرعية.</p></body></html>"
    }
  ]
}
```

Example response:

```json
{
  "ingested": ["sample"],
  "documents": 1,
  "chunks": 1
}
```

## POST /ask-website

Crawls internal pages from one website, builds a temporary index, and answers
the question from the crawled content.

Request body:

```json
{
  "url": "https://www.islamweb.net/ar/",
  "question": "هل يجوز أخذ مبلغ تقديري عند الصلح في السرقة؟",
  "max_pages": 12,
  "top_k": 8
}
```

Example response:

```json
{
  "question": "هل يجوز أخذ مبلغ تقديري عند الصلح في السرقة؟",
  "answer": "فإذا غلب على ظن المسروق منه أن قيمة المسروقات لا تنقص عن هذا المبلغ، فلا نرى حرجًا عليه في أخذه؛ لأن اليقين إذا تعذر جاز العمل بغلبة الظن.",
  "confidence": 0.38,
  "indexed_documents": 12,
  "indexed_chunks": 142,
  "sources": [
    {
      "source_url": "https://www.islamweb.net/ar/fatwa/531214/هل-يجوز-أخذ-مبلغ-تقديري-عند-الصلح-في-السرقة",
      "title": "IslamWeb",
      "chunk_id": "https-www-islamweb-net-ar-fatwa-531214-4",
      "score": 13.9697,
      "preview": "الإجابــة\nالحمد لله، والصلاة والسلام على رسول الله..."
    }
  ]
}
```

## POST /ask

Asks a natural-language question over the indexed website content.

Request body:

```json
{
  "question": "ماذا يقدم موقع إسلام ويب في قسم الفتاوى؟",
  "top_k": 5
}
```

Example response:

```json
{
  "question": "ماذا يقدم موقع إسلام ويب في قسم الفتاوى؟",
  "answer": "الفتاوى أضخم موقع للإفتاء على الإنترنت يقدم فتاوى شرعية مبنية على الكتاب والسنة",
  "confidence": 0.45,
  "sources": [
    {
      "source_url": "https://www.islamweb.net/ar/",
      "title": "إسلام ويب - سعادة تمتد",
      "chunk_id": "https-www-islamweb-net-ar-1",
      "score": 4.538,
      "preview": "الفتاوى أضخم موقع للإفتاء على الإنترنت..."
    }
  ]
}
```

## POST /reset

Clears all indexed documents.

Example response:

```json
{
  "status": "reset"
}
```
