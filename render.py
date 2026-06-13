"""Render a ResumeContent object into LaTeX via the Jake's Resume template.

Jinja is configured with non-standard delimiters (<< >>, <% %>) so the template's
own LaTeX braces don't collide with Jinja syntax. All user-supplied values pass
through the `latex` filter, which escapes LaTeX special characters.
"""

from __future__ import annotations

import os
import re

import jinja2

from schema import ResumeContent

_TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "templates")
_TEMPLATE_NAME = "jake_resume.tex.j2"

# LaTeX special characters. Order matters only in that the regex below matches the
# longest keys first; the single-pass substitution avoids double-escaping backslashes.
_LATEX_ESCAPE = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}
_LATEX_PATTERN = re.compile(
    "|".join(re.escape(k) for k in sorted(_LATEX_ESCAPE, key=len, reverse=True))
)


def escape_latex(value) -> str:
    return _LATEX_PATTERN.sub(lambda m: _LATEX_ESCAPE[m.group()], str(value))


def _env() -> jinja2.Environment:
    env = jinja2.Environment(
        block_start_string="<%",
        block_end_string="%>",
        variable_start_string="<<",
        variable_end_string=">>",
        comment_start_string="<#",
        comment_end_string="#>",
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=False,
        loader=jinja2.FileSystemLoader(_TEMPLATE_DIR),
    )
    env.filters["latex"] = escape_latex
    return env


def render_resume(content: ResumeContent) -> str:
    template = _env().get_template(_TEMPLATE_NAME)
    # Pass the Pydantic objects (not model_dump()): with dicts, `s.items` in the
    # template would resolve to dict.items() instead of the "items" field.
    return template.render(
        heading=content.heading,
        education=content.education,
        experience=content.experience,
        skills=content.skills,
        projects=content.projects,
        achievements=content.achievements,
    )
