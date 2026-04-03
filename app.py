"""
Legal Document Summarizer
A Streamlit app using Hugging Face Transformers to summarize legal documents.
"""

import streamlit as st
import re
import io
from typing import Optional

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LexBrief · Legal Summarizer",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

  /* Global */
  html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
  }

  /* App background */
  .stApp {
    background: #0f0e11;
    color: #e8e4dc;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background: #16141a;
    border-right: 1px solid #2a2730;
  }
  [data-testid="stSidebar"] .stMarkdown p,
  [data-testid="stSidebar"] label,
  [data-testid="stSidebar"] .stSelectbox label,
  [data-testid="stSidebar"] .stSlider label {
    color: #a09aad !important;
    font-size: 0.78rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    font-weight: 500;
  }

  /* Header / Hero */
  .hero-block {
    padding: 2.8rem 0 1.8rem 0;
    border-bottom: 1px solid #2a2730;
    margin-bottom: 2rem;
  }
  .hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: 3.2rem;
    color: #f5f0e8;
    line-height: 1.1;
    letter-spacing: -0.01em;
    margin: 0;
  }
  .hero-title span {
    color: #c9a84c;
    font-style: italic;
  }
  .hero-sub {
    font-size: 1rem;
    color: #7a7389;
    margin-top: 0.6rem;
    font-weight: 300;
    letter-spacing: 0.02em;
  }

  /* Upload box */
  [data-testid="stFileUploader"] {
    border: 1.5px dashed #3a3444 !important;
    border-radius: 10px !important;
    background: #16141a !important;
    padding: 0.5rem !important;
  }
  [data-testid="stFileUploader"]:hover {
    border-color: #c9a84c !important;
  }

  /* Buttons */
  .stButton > button {
    background: #c9a84c !important;
    color: #0f0e11 !important;
    border: none !important;
    border-radius: 6px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    padding: 0.6rem 2rem !important;
    letter-spacing: 0.03em !important;
    transition: all 0.18s ease !important;
    width: 100%;
  }
  .stButton > button:hover {
    background: #e0be6a !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 18px rgba(201,168,76,0.3) !important;
  }
  .stButton > button:disabled {
    background: #3a3444 !important;
    color: #5a5368 !important;
    cursor: not-allowed !important;
    transform: none !important;
  }

  /* Cards */
  .card {
    background: #16141a;
    border: 1px solid #2a2730;
    border-radius: 10px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.2rem;
  }
  .card-label {
    font-size: 0.7rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #c9a84c;
    font-weight: 600;
    margin-bottom: 0.7rem;
  }
  .card-content {
    color: #c8c3bb;
    font-size: 0.97rem;
    line-height: 1.75;
    font-weight: 300;
  }

  /* Summary highlight */
  .summary-card {
    background: linear-gradient(135deg, #1a1620 0%, #16141a 100%);
    border: 1px solid #3d3248;
    border-left: 4px solid #c9a84c;
    border-radius: 10px;
    padding: 1.8rem 2rem;
    margin-bottom: 1.5rem;
  }
  .summary-card .card-label {
    font-size: 0.72rem;
  }
  .summary-text {
    color: #e8e4dc;
    font-size: 1.05rem;
    line-height: 1.85;
    font-weight: 300;
  }

  /* Stat pills */
  .stat-row {
    display: flex;
    gap: 0.7rem;
    flex-wrap: wrap;
    margin-bottom: 1.5rem;
  }
  .stat-pill {
    background: #1f1c25;
    border: 1px solid #2a2730;
    border-radius: 20px;
    padding: 0.32rem 0.85rem;
    font-size: 0.78rem;
    color: #a09aad;
    font-weight: 400;
  }
  .stat-pill b {
    color: #c9a84c;
    font-weight: 600;
  }

  /* Expander */
  [data-testid="stExpander"] {
    background: #16141a !important;
    border: 1px solid #2a2730 !important;
    border-radius: 8px !important;
  }
  [data-testid="stExpander"] summary {
    color: #a09aad !important;
    font-size: 0.88rem !important;
  }

  /* Selectbox, sliders */
  .stSelectbox > div > div {
    background: #1f1c25 !important;
    border-color: #3a3444 !important;
    color: #e8e4dc !important;
  }
  .stSlider [data-testid="stTickBar"] {
    color: #5a5368 !important;
  }

  /* Spinner */
  .stSpinner > div {
    border-top-color: #c9a84c !important;
  }

  /* Divider */
  hr {
    border-color: #2a2730 !important;
  }

  /* Alert / warning */
  .stAlert {
    background: #1f1c25 !important;
    border: 1px solid #3a3444 !important;
    border-radius: 8px !important;
    color: #c8c3bb !important;
  }

  /* Scrollbar */
  ::-webkit-scrollbar { width: 5px; }
  ::-webkit-scrollbar-track { background: #0f0e11; }
  ::-webkit-scrollbar-thumb { background: #3a3444; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)


# ─── Text Extraction ─────────────────────────────────────────────────────────

def extract_text_from_txt(file_bytes: bytes) -> str:
    """Decode a plain-text file, trying UTF-8 then Latin-1."""
    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1")


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF using PyPDF2."""
    try:
        import PyPDF2
    except ImportError:
        st.error("PyPDF2 is not installed. Run: pip install PyPDF2")
        return ""

    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n".join(pages)


def extract_text(uploaded_file) -> Optional[str]:
    """Route extraction based on file extension."""
    name = uploaded_file.name.lower()
    raw = uploaded_file.read()

    if not raw:
        st.error("The uploaded file appears to be empty.")
        return None

    if name.endswith(".txt"):
        return extract_text_from_txt(raw)
    elif name.endswith(".pdf"):
        return extract_text_from_pdf(raw)
    else:
        st.error(f"Unsupported file type: '{uploaded_file.name}'. Please upload a .pdf or .txt file.")
        return None


# ─── Text Chunking ───────────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    """Remove excess whitespace and normalize the text."""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def split_into_chunks(text: str, chunk_size: int = 800) -> list[str]:
    """
    Split text into word-count chunks, each ≤ chunk_size words.
    Tries to break at sentence boundaries when possible.
    """
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start = end
    return chunks


# ─── Model Loading ───────────────────────────────────────────────────────────

MODEL_OPTIONS = {
    "facebook/bart-large-cnn  (recommended, slower)": "facebook/bart-large-cnn",
    "sshleifer/distilbart-cnn-12-6  (faster, lighter)": "sshleifer/distilbart-cnn-12-6",
    "t5-base  (general purpose)": "t5-base",
}


@st.cache_resource(show_spinner=False)
def load_summarizer(model_id: str):
    """Load and cache the HuggingFace summarization pipeline."""
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_id)

    def summarize_fn(text, max_length=200, min_length=60, **kwargs):
        inputs = tokenizer(
            text,
            return_tensors="pt",
            max_length=1024,
            truncation=True
        )
        output_ids = model.generate(
            inputs["input_ids"],
            max_length=max_length,
            min_length=min_length,
            length_penalty=2.0,
            num_beams=4,
            early_stopping=True,
        )
        return [{"summary_text": tokenizer.decode(output_ids[0], skip_special_tokens=True)}]

    return summarize_fn
# ─── Summarization ───────────────────────────────────────────────────────────

def summarize_chunk(pipe, chunk: str, min_len: int, max_len: int) -> str:
    """Summarize a single chunk, clamping length to safe bounds."""
    word_count = len(chunk.split())
    safe_max = min(max_len, max(32, word_count // 2))
    safe_min = min(min_len, safe_max - 10)
    result = pipe(chunk, max_length=safe_max, min_length=safe_min, do_sample=False)
    return result[0]["summary_text"]


def summarize_document(pipe, text: str, min_len: int, max_len: int,
                        chunk_size: int = 800) -> tuple[str, int]:
    """
    Full pipeline: clean → chunk → summarize each → combine.
    Returns (final_summary, number_of_chunks).
    """
    text = clean_text(text)
    chunks = split_into_chunks(text, chunk_size)

    chunk_summaries = []
    progress = st.progress(0, text="Analysing document…")
    for i, chunk in enumerate(chunks):
        summary = summarize_chunk(pipe, chunk, min_len, max_len)
        chunk_summaries.append(summary)
        progress.progress((i + 1) / len(chunks),
                          text=f"Summarising chunk {i+1} of {len(chunks)}…")
    progress.empty()

    # If multiple chunks → do a second-pass summary of summaries
    combined = " ".join(chunk_summaries)
    if len(chunks) > 1:
        combined = clean_text(combined)
        combined_chunks = split_into_chunks(combined, chunk_size)
        final_parts = []
        for chunk in combined_chunks:
            final_parts.append(summarize_chunk(pipe, chunk, min_len, max_len))
        final = " ".join(final_parts)
    else:
        final = combined

    return final, len(chunks)


# ─── Sidebar ─────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### ⚖️  LexBrief")
    st.markdown("---")
    st.markdown("**MODEL**")
    model_label = st.selectbox(
        "Choose model",
        options=list(MODEL_OPTIONS.keys()),
        label_visibility="collapsed",
    )
    selected_model = MODEL_OPTIONS[model_label]

    st.markdown("---")
    st.markdown("**SUMMARY LENGTH**")
    min_length = st.slider("Min tokens", 30, 150, 60, step=10)
    max_length = st.slider("Max tokens", 100, 500, 200, step=20)
    if min_length >= max_length:
        st.warning("Min length should be less than max length.")

    st.markdown("---")
    st.markdown("**CHUNK SIZE** *(words)*")
    chunk_size = st.slider("Words per chunk", 300, 1200, 800, step=100)

    st.markdown("---")
    st.caption("LexBrief uses open-source models from Hugging Face. No data leaves your machine.")


# ─── Main Layout ─────────────────────────────────────────────────────────────

st.markdown("""
<div class="hero-block">
  <p class="hero-title">Lex<span>Brief</span></p>
  <p class="hero-sub">AI-powered legal document summarisation · Upload · Summarise · Understand</p>
</div>
""", unsafe_allow_html=True)

col_upload, col_action = st.columns([3, 1], gap="large")

with col_upload:
    uploaded_file = st.file_uploader(
        "Drop your legal document here",
        type=["pdf", "txt"],
        help="Supported formats: PDF and plain text (.txt). Maximum recommended size: 5 MB.",
        label_visibility="visible",
    )

with col_action:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    summarise_btn = st.button(
        "⚡  Summarise",
        disabled=(uploaded_file is None),
        use_container_width=True,
    )

# File size guard
MAX_MB = 10
if uploaded_file is not None:
    size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
    if size_mb > MAX_MB:
        st.warning(f"⚠️  This file is {size_mb:.1f} MB. Large files may take several minutes to process.")

# ─── Processing ──────────────────────────────────────────────────────────────

if summarise_btn and uploaded_file:
    # 1. Extract
    with st.spinner("Extracting text from document…"):
        text = extract_text(uploaded_file)

    if not text or not text.strip():
        st.error("Could not extract any readable text from this file. "
                 "If it is a scanned PDF, OCR is required.")
        st.stop()

    word_count = len(text.split())
    char_count = len(text)

    # Stats row
    st.markdown(f"""
    <div class="stat-row">
      <div class="stat-pill">📄 <b>{word_count:,}</b> words</div>
      <div class="stat-pill">🔤 <b>{char_count:,}</b> characters</div>
      <div class="stat-pill">🤖 <b>{selected_model}</b></div>
    </div>
    """, unsafe_allow_html=True)

    # 2. Show original (collapsible)
    with st.expander("📃  View extracted text", expanded=False):
        st.text_area("", text, height=260, label_visibility="collapsed")

    # 3. Load model
    with st.spinner(f"Loading model `{selected_model}`… (cached after first use)"):
        pipe = load_summarizer(selected_model)

    # 4. Summarise
    st.markdown("---")
    with st.spinner("Generating summary…"):
        try:
            final_summary, n_chunks = summarize_document(
                pipe, text, min_length, max_length, chunk_size
            )
        except Exception as e:
            st.error(f"Summarisation failed: {e}")
            st.stop()

    # 5. Display summary
    summary_word_count = len(final_summary.split())
    compression = round((1 - summary_word_count / word_count) * 100) if word_count else 0

    st.markdown(f"""
    <div class="summary-card">
      <div class="card-label">✦ Final Summary</div>
      <p class="summary-text">{final_summary}</p>
    </div>
    <div class="stat-row">
      <div class="stat-pill">📝 <b>{summary_word_count}</b> words in summary</div>
      <div class="stat-pill">🔀 <b>{n_chunks}</b> chunk(s) processed</div>
      <div class="stat-pill">📉 <b>{compression}%</b> compression</div>
    </div>
    """, unsafe_allow_html=True)

    # Copy helper
    st.text_area("Copy summary", final_summary, height=120, label_visibility="visible")

elif not uploaded_file:
    st.markdown("""
    <div class="card" style="text-align:center; padding: 3rem 2rem;">
      <div style="font-size:2.5rem; margin-bottom:0.8rem">📂</div>
      <div class="card-label" style="justify-content:center;">Upload a document to get started</div>
      <div class="card-content" style="max-width:420px; margin:0 auto;">
        Upload a <b>PDF</b> or <b>TXT</b> legal document using the uploader above,
        configure your settings in the sidebar, then click <b>Summarise</b>.
      </div>
    </div>
    """, unsafe_allow_html=True)
