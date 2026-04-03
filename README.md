# ⚖️ LexBrief — Legal Document Summarizer

AI-powered legal document summarisation built with **Streamlit** and **Hugging Face Transformers**.

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note on PyTorch**: The line above installs the CPU version of PyTorch.
> If you have a CUDA GPU and want faster inference, visit https://pytorch.org
> and install the appropriate GPU build first.

### 2. Run the app

```bash
streamlit run app.py
```

The browser will open automatically at `http://localhost:8501`.

---

## 🗂 Project Structure

```
legal_summarizer/
├── test/            # Contains some testing files
├── app.py           # Main Streamlit application
├── requirements.txt # Python dependencies
└── README.md        # This file
```

---

## 🧠 How It Works

```
┌──────────────┐     ┌────────────────┐     ┌────────────────────┐
│  Upload file │────▶│  Extract text  │────▶│  Clean & normalise │
│  (PDF / TXT) │     │  PyPDF2 / utf8 │     │  (whitespace etc.) │
└──────────────┘     └────────────────┘     └────────┬───────────┘
                                                     │
                                          ┌──────────▼───────────┐
                                          │  Split into chunks   │
                                          │  (≤ N words each)    │
                                          └──────────┬───────────┘
                                                     │
                                          ┌──────────▼───────────┐
                                          │  HuggingFace pipeline│
                                          │  summarize each chunk│
                                          └──────────┬───────────┘
                                                     │
                                          ┌──────────▼───────────┐
                                          │  Merge chunk summaries│
                                          │  (2nd-pass if needed) │
                                          └──────────┬───────────┘
                                                     │
                                          ┌──────────▼───────────┐
                                          │   Display final      │
                                          │   summary in UI      │
                                          └──────────────────────┘
```

### Key design decisions

| Decision | Reason |
|---|---|
| `@st.cache_resource` on model loader | Model is loaded once and reused across re-runs — prevents slow re-downloads |
| Chunking at word level | Transformers have a token limit (~1024); splitting avoids truncation |
| Second-pass summarisation | When chunk summaries are combined they may exceed the limit again |
| Graceful fallbacks | `safe_max` clamping avoids errors when chunks are very short |

---

## ⚙️ Available Models

| Label | Model ID | Notes |
|---|---|---|
| BART Large CNN | `facebook/bart-large-cnn` | Best quality, ~1.6 GB, slow on CPU |
| DistilBART | `sshleifer/distilbart-cnn-12-6` | Good quality, ~600 MB, faster |
| T5-base | `t5-base` | General purpose, ~240 MB, fastest |

Models are downloaded automatically from Hugging Face on first use and cached locally (`~/.cache/huggingface`).

---

## ⚠️ Limitations

- **Scanned PDFs** (image-only) are not supported without an OCR layer (e.g., `pytesseract`).
- CPU inference is slow for BART Large. Expect 1–3 min per 1,000 words on a modern laptop.
- Very long documents (>50 pages) may require significant RAM.
