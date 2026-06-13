# Resume Revoke

A small Streamlit POC that tailors your resume to a specific job description and
renders it with the **Jake's Resume** LaTeX template — giving you both the `.tex`
and a compiled **PDF**.

How it works:

1. Upload your current resume (PDF / DOCX / TXT) and paste a job description.
2. An LLM (Groq, DeepSeek, or Anthropic — your pick) rewrites and re-orders your
   content as structured JSON, tailoring it to the JD.
3. The JSON is rendered into the Jake's Resume `.tex` template (LaTeX-escaped, so
   it always compiles), then compiled to PDF with [Tectonic](https://tectonic-typesetting.github.io/).

The LLM only ever fills a fixed schema, so the LaTeX structure can't break.

## Setup

### 1. Python deps

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. A LaTeX engine (for PDF output)

Tectonic is recommended — it's a single binary that auto-downloads the LaTeX
packages this template needs (`fontawesome5`, `multicol`, …):

```bash
# macOS
brew install tectonic

# Debian/Ubuntu
sudo apt-get install -y tectonic   # or use the install script below

# Anywhere (downloads ./tectonic)
curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net | sh
sudo mv tectonic /usr/local/bin/
```

If no engine is installed you still get the `.tex` — paste it into
[Overleaf](https://overleaf.com) to produce the PDF. The app also falls back to
`latexmk`/`pdflatex` if you have a full TeX distribution.

### 3. API keys

```bash
cp .env.example .env
# then edit .env and add a key for whichever provider(s) you'll use
```

You only need a key for the provider you select. Get keys from:
[Groq](https://console.groq.com/keys) · [DeepSeek](https://platform.deepseek.com/api_keys) · [Anthropic](https://console.anthropic.com/settings/keys)

## Run

```bash
streamlit run app.py
```

Open the URL it prints (default <http://localhost:8501>). Pick a provider/model in
the sidebar, upload your resume, paste the JD, and click **Tailor my resume**.

## Providers & models

| Provider  | Default model              | Notes                                   |
| --------- | -------------------------- | --------------------------------------- |
| Groq      | `llama-3.3-70b-versatile`  | Default — fast & cheap                  |
| DeepSeek  | `deepseek-chat`            | OpenAI-compatible                       |
| Anthropic | `claude-opus-4-8`          | Highest quality; switch to `claude-haiku-4-5` for cheaper |

You can type any model name the provider supports into the **Model** box.

## Customizing the template

The base template is `templates/jake_resume.tex.j2` — your Jake's Resume with the
content sections turned into Jinja loops. Its placeholders map onto the fields in
[`schema.py`](schema.py). If you change the schema, update the template (and the
`SCHEMA_HINT` in [`prompts.py`](prompts.py)) to match.

## Project layout

```
app.py            Streamlit UI
pipeline.py       resume text + JD -> tailored content -> LaTeX
providers.py      Groq / DeepSeek / Anthropic behind one interface
schema.py         Pydantic schema (drives both the LLM output and the template)
prompts.py        system + user prompts
extract.py        PDF / DOCX / TXT text extraction
render.py         Jinja -> LaTeX with proper escaping
compile_pdf.py    LaTeX -> PDF (Tectonic / latexmk / pdflatex)
templates/jake_resume.tex.j2
```

## Notes

- **Truthfulness:** the prompt allows *light gap-filling* (plausible inferences from
  your real background) but forbids inventing employers, titles, degrees, or dates.
  Always review the output before sending it anywhere.
- This is a POC — no auth, no persistence, no rate limiting.
