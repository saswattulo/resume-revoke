"""End-to-end: resume text + JD -> tailored ResumeContent -> LaTeX -> PDF."""

from __future__ import annotations

from dataclasses import dataclass

from prompts import SYSTEM_PROMPT, build_user_prompt
from providers import generate
from render import render_resume
from schema import ResumeContent


def _strip_scheme(url: str) -> str:
    url = (url or "").strip()
    for prefix in ("https://", "http://"):
        if url.lower().startswith(prefix):
            url = url[len(prefix):]
    return url.rstrip("/")


def _normalize(content: ResumeContent) -> ResumeContent:
    h = content.heading
    h.linkedin = _strip_scheme(h.linkedin)
    h.github = _strip_scheme(h.github)
    h.kaggle = _strip_scheme(h.kaggle)
    return content


def tailor(provider: str, model: str, resume_text: str, jd_text: str) -> ResumeContent:
    user = build_user_prompt(resume_text, jd_text)
    content = generate(provider, model, SYSTEM_PROMPT, user)
    return _normalize(content)


def to_latex(content: ResumeContent) -> str:
    return render_resume(content)
