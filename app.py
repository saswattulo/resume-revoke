"""Resume Revoke — tailor a resume to a job description using the Jake's Resume template."""

from __future__ import annotations

import base64

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from compile_pdf import CompileError, available_engine, compile_to_pdf
from extract import extract_text
from pipeline import tailor, to_latex
from providers import PROVIDER_ORDER, PROVIDERS, has_key

load_dotenv()

st.set_page_config(page_title="Resume Revoke", page_icon="📄", layout="wide")
st.title("📄 Resume Revoke")
st.caption("Upload your resume, paste a job description, and get a tailored Jake's Resume — as .tex and PDF.")


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("Settings")

    provider = st.selectbox(
        "LLM provider",
        PROVIDER_ORDER,
        index=0,  # Groq is the default
        format_func=lambda p: f"{p} {'✅' if has_key(p) else '🔑❌'}",
    )
    cfg = PROVIDERS[provider]

    if not has_key(provider):
        st.error(f"No API key found. Set `{cfg.api_key_env}` in your `.env`.")

    model = st.text_input("Model", value=cfg.default_model)

    st.divider()
    engine = available_engine()
    if engine:
        st.success(f"PDF engine: `{engine}`")
    else:
        st.warning("No LaTeX engine found — you'll still get the `.tex`, but no PDF. Install Tectonic (see README).")


# ---------------------------------------------------------------- inputs
left, right = st.columns(2)

with left:
    st.subheader("Your resume")
    uploaded = st.file_uploader("Upload PDF, DOCX, or TXT", type=["pdf", "docx", "txt"])

with right:
    st.subheader("Job description")
    jd_text = st.text_area("Paste the JD here", height=260, placeholder="Paste the full job description…")

generate_clicked = st.button("✨ Tailor my resume", type="primary", use_container_width=True)


# ---------------------------------------------------------------- run
def _show_pdf(pdf_bytes: bytes) -> None:
    b64 = base64.b64encode(pdf_bytes).decode()
    components.html(
        f'<iframe src="data:application/pdf;base64,{b64}" '
        f'width="100%" height="820" style="border:none;"></iframe>',
        height=840,
    )


if generate_clicked:
    if uploaded is None:
        st.error("Please upload your resume first.")
        st.stop()
    if not jd_text.strip():
        st.error("Please paste a job description.")
        st.stop()
    if not has_key(provider):
        st.error(f"Set `{cfg.api_key_env}` in your `.env` before generating.")
        st.stop()

    try:
        resume_text = extract_text(uploaded.name, uploaded.getvalue())
    except Exception as exc:  # noqa: BLE001
        st.error(f"Could not read the resume: {exc}")
        st.stop()

    if not resume_text.strip():
        st.error("No text could be extracted from that file. Try a text-based PDF or DOCX.")
        st.stop()

    with st.spinner(f"Tailoring with {provider} ({model})…"):
        try:
            content = tailor(provider, model, resume_text, jd_text)
            tex_source = to_latex(content)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Generation failed: {exc}")
            st.stop()

    st.session_state["tex_source"] = tex_source
    st.session_state["content_name"] = content.heading.name or "resume"

    pdf_bytes = None
    if available_engine():
        with st.spinner("Compiling PDF…"):
            try:
                pdf_bytes = compile_to_pdf(tex_source)
            except CompileError as exc:
                st.error(str(exc))
                with st.expander("LaTeX log"):
                    st.code(exc.log or "(no log)", language="text")
    st.session_state["pdf_bytes"] = pdf_bytes


# ---------------------------------------------------------------- output
if "tex_source" in st.session_state:
    tex_source = st.session_state["tex_source"]
    pdf_bytes = st.session_state.get("pdf_bytes")
    base_name = st.session_state.get("content_name", "resume").strip().replace(" ", "_") or "resume"

    st.divider()
    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            "⬇️ Download .tex",
            data=tex_source,
            file_name=f"{base_name}.tex",
            mime="text/plain",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            "⬇️ Download PDF",
            data=pdf_bytes or b"",
            file_name=f"{base_name}.pdf",
            mime="application/pdf",
            use_container_width=True,
            disabled=pdf_bytes is None,
        )

    pdf_tab, tex_tab = st.tabs(["PDF preview", "LaTeX source"])
    with pdf_tab:
        if pdf_bytes:
            _show_pdf(pdf_bytes)
        else:
            st.info("No PDF available. Install a LaTeX engine (Tectonic) or compile the .tex on Overleaf.")
    with tex_tab:
        st.code(tex_source, language="latex")
