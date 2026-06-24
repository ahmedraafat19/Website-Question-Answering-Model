APP_HTML = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Website QA Agent</title>
    <style>
      :root {
        color-scheme: light;
        --bg: #f6f8fb;
        --panel: #ffffff;
        --text: #1f2937;
        --muted: #5b6472;
        --line: #d7dde7;
        --accent: #0f766e;
        --accent-dark: #0b5f59;
        --warn: #b45309;
      }

      * {
        box-sizing: border-box;
      }

      body {
        margin: 0;
        background: var(--bg);
        color: var(--text);
        font-family: Arial, Helvetica, sans-serif;
        line-height: 1.5;
      }

      main {
        width: min(1080px, calc(100% - 32px));
        margin: 0 auto;
        padding: 28px 0 40px;
      }

      header {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 16px;
        margin-bottom: 18px;
      }

      h1 {
        margin: 0;
        font-size: 30px;
        font-weight: 700;
      }

      .status {
        color: var(--muted);
        font-size: 14px;
      }

      .grid {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(300px, 0.86fr);
        gap: 16px;
      }

      .panel {
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 18px;
      }

      h2 {
        margin: 0 0 14px;
        font-size: 18px;
      }

      label {
        display: block;
        margin: 14px 0 6px;
        color: var(--muted);
        font-size: 13px;
        font-weight: 700;
      }

      input,
      textarea {
        width: 100%;
        border: 1px solid var(--line);
        border-radius: 6px;
        color: var(--text);
        font: inherit;
        padding: 10px 11px;
      }

      textarea {
        min-height: 160px;
        resize: vertical;
      }

      input[type="number"] {
        max-width: 140px;
      }

      .actions {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 14px;
      }

      button {
        border: 0;
        border-radius: 6px;
        background: var(--accent);
        color: white;
        cursor: pointer;
        font: inherit;
        font-weight: 700;
        min-height: 40px;
        padding: 0 14px;
      }

      button.secondary {
        background: #e8eef5;
        color: var(--text);
      }

      button:hover {
        background: var(--accent-dark);
      }

      button.secondary:hover {
        background: #dbe3ee;
      }

      .answer {
        min-height: 120px;
        border-left: 4px solid var(--accent);
        background: #eef7f6;
        padding: 12px;
        white-space: pre-wrap;
      }

      .sources {
        display: grid;
        gap: 10px;
        margin-top: 14px;
      }

      .source {
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 10px;
      }

      .source strong {
        display: block;
        margin-bottom: 4px;
      }

      .source p {
        color: var(--muted);
        font-size: 13px;
        margin: 0;
      }

      .message {
        color: var(--warn);
        font-size: 14px;
        margin-top: 10px;
        min-height: 20px;
      }

      @media (max-width: 820px) {
        header,
        .grid {
          display: block;
        }

        .panel {
          margin-bottom: 16px;
        }
      }
    </style>
  </head>
  <body>
    <main>
      <header>
        <div>
          <h1>Website QA Agent</h1>
          <div class="status" id="status">Ready</div>
        </div>
        <button class="secondary" id="resetButton">Clear index</button>
      </header>

      <div class="grid">
        <section class="panel">
          <h2>Website</h2>
          <label for="urlInput">Website URL</label>
          <input id="urlInput" value="https://www.islamweb.net/ar/" />

          <label for="maxPagesInput">Pages to crawl</label>
          <input id="maxPagesInput" type="number" min="1" max="25" value="12" />

          <label for="htmlInput">Optional local HTML</label>
          <textarea id="htmlInput"></textarea>

          <div class="actions">
            <button id="sampleButton" class="secondary">Load Arabic sample</button>
          </div>
          <div class="message" id="websiteMessage"></div>
        </section>

        <section class="panel">
          <h2>Ask</h2>
          <label for="questionInput">Question</label>
          <input
            id="questionInput"
            dir="auto"
            value="ماذا يقدم موقع إسلام ويب في قسم الفتاوى؟"
          />

          <div class="actions">
            <button id="askWebsiteButton">Ask website</button>
          </div>

          <label>Answer</label>
          <div class="answer" id="answerOutput" dir="auto">Enter a website and ask an Arabic question.</div>
          <div class="sources" id="sourcesOutput"></div>
        </section>
      </div>
    </main>

    <script>
      const sampleHtml = `<!doctype html>
<html lang="ar" dir="rtl">
  <head><title>إسلام ويب - عينة عربية</title></head>
  <body>
    <main>
      <h1>إسلام ويب</h1>
      <p>إسلام ويب موقع عربي يقدم مواد شرعية وثقافية وتربوية، ويضم أقساما متعددة مثل الفتوى والمقالات والاستشارات والمكتبة الإسلامية.</p>
      <h2>الفتاوى</h2>
      <p>قسم الفتاوى في إسلام ويب يقدم فتاوى شرعية مبنية على الكتاب والسنة، ويساعد الزائر على البحث في موضوعات الفقه والعقيدة والأسرة والمعاملات.</p>
      <h2>الاستشارات</h2>
      <p>قسم الاستشارات يتيح للمستخدمين إرسال أسئلتهم في الجوانب النفسية والاجتماعية والتربوية، ثم الحصول على إجابات من مختصين.</p>
      <h2>المكتبة الإسلامية</h2>
      <p>المكتبة الإسلامية تعرض كتبا ومراجع في علوم الدين والسيرة والتفسير والحديث، وتساعد الباحث على الوصول إلى النصوص بسهولة.</p>
    </main>
  </body>
</html>`;

      const statusEl = document.getElementById("status");
      const answerEl = document.getElementById("answerOutput");
      const sourcesEl = document.getElementById("sourcesOutput");
      const websiteMessageEl = document.getElementById("websiteMessage");

      async function postJson(path, payload) {
        const response = await fetch(path, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.error || data.detail || "Request failed");
        }
        return data;
      }

      function escapeHtml(value) {
        return String(value)
          .replaceAll("&", "&amp;")
          .replaceAll("<", "&lt;")
          .replaceAll(">", "&gt;")
          .replaceAll('"', "&quot;")
          .replaceAll("'", "&#039;");
      }

      function renderAnswer(result) {
        const details = [
          `Confidence: ${result.confidence}`,
          `Indexed pages: ${result.indexed_documents ?? "-"}`,
          `Chunks: ${result.indexed_chunks ?? "-"}`,
        ];
        answerEl.textContent = `${result.answer}\\n\\n${details.join(" | ")}`;
        sourcesEl.innerHTML = result.sources
          .map(
            (source) => `<div class="source">
              <strong>${escapeHtml(source.title || source.source_url)}</strong>
              <p>Score: ${source.score} | ${escapeHtml(source.source_url)}</p>
              <p>${escapeHtml(source.preview)}</p>
            </div>`
          )
          .join("");
      }

      document.getElementById("sampleButton").addEventListener("click", () => {
        document.getElementById("urlInput").value = "";
        document.getElementById("htmlInput").value = sampleHtml;
        websiteMessageEl.textContent = "Local Arabic sample loaded.";
      });

      document.getElementById("askWebsiteButton").addEventListener("click", async () => {
        answerEl.textContent = "Searching the website...";
        sourcesEl.innerHTML = "";
        websiteMessageEl.textContent = "";
        statusEl.textContent = "Crawling pages...";
        try {
          const question = document.getElementById("questionInput").value.trim();
          const url = document.getElementById("urlInput").value.trim();
          const html = document.getElementById("htmlInput").value.trim();
          const maxPages = Number(document.getElementById("maxPagesInput").value) || 8;
          let result;
          if (html && !url) {
            await postJson("/reset", {});
            await postJson("/ingest", {
              html_documents: [{ source_url: "local-sample", html }],
            });
            result = await postJson("/ask", { question, top_k: 6 });
            result.indexed_documents = 1;
            result.indexed_chunks = result.sources.length;
          } else {
            if (!url) throw new Error("Website URL is required.");
            result = await postJson("/ask-website", {
              url,
              question,
              max_pages: maxPages,
              top_k: 6,
            });
          }
          renderAnswer(result);
          statusEl.textContent = "Done";
        } catch (error) {
          answerEl.textContent = error.message;
          statusEl.textContent = "Ready";
        }
      });

      document.getElementById("resetButton").addEventListener("click", async () => {
        await postJson("/reset", {});
        answerEl.textContent = "Enter a website and ask an Arabic question.";
        sourcesEl.innerHTML = "";
        websiteMessageEl.textContent = "Index cleared.";
        statusEl.textContent = "Ready";
      });
    </script>
  </body>
</html>
"""
