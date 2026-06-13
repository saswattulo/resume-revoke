"""Compile LaTeX source to a PDF.

Prefers Tectonic (self-contained, auto-fetches packages). Falls back to latexmk or
pdflatex if a full TeX installation is present instead.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile


class CompileError(RuntimeError):
    """Raised when LaTeX compilation fails; `log` carries the engine output."""

    def __init__(self, message: str, log: str = ""):
        super().__init__(message)
        self.log = log


def available_engine() -> str | None:
    for engine in ("tectonic", "latexmk", "pdflatex"):
        if shutil.which(engine):
            return engine
    return None


def compile_to_pdf(tex_source: str, timeout: int = 180) -> bytes:
    engine = available_engine()
    if engine is None:
        raise CompileError(
            "No LaTeX engine found. Install Tectonic (recommended) — see the README — "
            "or a TeX distribution providing latexmk/pdflatex."
        )

    with tempfile.TemporaryDirectory() as workdir:
        tex_path = os.path.join(workdir, "resume.tex")
        with open(tex_path, "w", encoding="utf-8") as fh:
            fh.write(tex_source)

        if engine == "tectonic":
            cmd = ["tectonic", "--chatter", "minimal", "--keep-logs", "-o", workdir, tex_path]
            runs = [cmd]
        elif engine == "latexmk":
            runs = [["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", tex_path]]
        else:  # pdflatex — run twice so refs/layout settle
            base = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "resume.tex"]
            runs = [base, base]

        last = None
        for run in runs:
            last = subprocess.run(
                run, cwd=workdir, capture_output=True, text=True, timeout=timeout
            )
            if last.returncode != 0:
                log = (last.stdout or "") + "\n" + (last.stderr or "")
                raise CompileError(f"{engine} failed to compile the resume.", log=log.strip())

        pdf_path = os.path.join(workdir, "resume.pdf")
        if not os.path.exists(pdf_path):
            log = ((last.stdout if last else "") or "") + "\n" + ((last.stderr if last else "") or "")
            raise CompileError("Compilation finished but no PDF was produced.", log=log.strip())

        with open(pdf_path, "rb") as fh:
            return fh.read()
