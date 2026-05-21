# AI Cover Letter Generator

An end-to-end document automation pipeline that turns a job posting into a formatted, print-ready cover letter using structured LLM output and LaTeX rendering. Supports both OpenAI and Google Gemini as interchangeable backends, and generates letters in English or German.

---

## How it works

```
Job description (text)
        │
        ▼
  Flask REST API  ──────────────────────────────────────────┐
        │                                                    │
        ▼                                                    │
  LLM (OpenAI / Gemini)                                     │
  Structured JSON output via schema-constrained prompting   │
        │                                                    │
        ▼                                                    │
  Jinja2 LaTeX template rendering                           │
        │                                                    │
        ▼                                                    │
  .tex file  →  compile with pdflatex  →  cover_letter.pdf ◄┘
```

The core engineering challenge is reliable structured output: the system prompt enforces a strict JSON schema so every LLM response maps directly to named template variables, with a sanitization step that catches malformed escape sequences before `json.loads()`.

---

## Features

- **Multi-provider LLM abstraction** — swap between OpenAI GPT and Google Gemini with a single dropdown; identical interface, no code changes needed
- **Schema-constrained generation** — the JSON schema is injected into the system prompt, enforcing consistent output structure across providers
- **Bilingual** — English and German system prompts with language-specific LaTeX templates
- **LaTeX output** — professional typesetting via XCharter font, precise geometry control, and fancyhdr for header/footer rules
- **Minimal frontend** — single HTML file, no build step, opens directly in a browser

---

## Tech stack

| Layer | Technology |
|---|---|
| LLM APIs | OpenAI (`openai` SDK), Google Gemini (`google-genai` SDK) |
| Backend | Python, Flask, Flask-CORS |
| Prompt rendering | Jinja2 (also used for LaTeX templates) |
| Document generation | LaTeX (XCharter, geometry, fancyhdr) |
| Frontend | Vanilla HTML/CSS/JS |

---

## Project structure

```
cover-letter-generator/
├── backend/
│   ├── app.py                  # Flask API — single /generate endpoint
│   ├── automation.py           # Orchestration: prompt → LLM → JSON → .tex
│   ├── llm_generation.py       # Provider-agnostic generate_content()
│   ├── prompts/
│   │   ├── system_prompt_en.txt
│   │   └── system_prompt_de.txt
│   ├── templates/
│   │   ├── template_en.tex     # Jinja2-rendered LaTeX (English)
│   │   └── template_de.tex     # Jinja2-rendered LaTeX (German)
│   ├── cv.txt.example          # Template — copy to cv.txt and fill in your details
│   └── outputs/                # Generated .tex files land here (git-ignored)
├── frontend/
│   └── index.html              # Browser UI — open directly, no build needed
├── .env.example                # API key template
├── requirements.txt
└── README.md
```

---

## Setup

### Prerequisites
- Python 3.10+
- A LaTeX distribution for compiling `.tex` → `.pdf` (e.g. [TeX Live](https://www.tug.org/texlive/) or [MiKTeX](https://miktex.org/))

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/cover-letter-generator.git
cd cover-letter-generator
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
cp .env.example .env
# Edit .env and add your OpenAI and/or Gemini API keys
```

### 3. Add your CV

```bash
cp backend/cv.txt.example backend/cv.txt
# Edit backend/cv.txt with your own profile, education, and experience
```

### 4. Fill in your contact details in the templates

Open `backend/templates/template_en.tex` and `template_de.tex` and replace the `YOUR_NAME`, `YOUR_STREET`, `YOUR_EMAIL`, etc. placeholders with your actual details.

### 5. Start the backend

```bash
cd backend
python app.py
```

### 6. Open the frontend

Open `frontend/index.html` directly in your browser. Paste a job description, select language and model, and click **Generate**.

The `.tex` file is saved to `backend/outputs/`. Compile it with:

```bash
pdflatex backend/outputs/CompanyName_Position_cover_letter.tex
```

---

## Prompt engineering notes

The system prompt does three things:
1. Defines the **writing style** — structured three-part body (hook, experience, motivation), no clichés, no CV verbatim repetition
2. Injects the **JSON schema** — so the LLM understands the exact fields it must populate, including the nested `employer_address` object extracted from the job posting
3. Enforces **JSON hygiene** — explicit rules against raw backslashes and unescaped sequences, since LaTeX content passed through JSON is a common source of parse errors

The `automation.py` post-processes the response with a regex sanitizer as a fallback before calling `json.loads()`.

---

## License

MIT
