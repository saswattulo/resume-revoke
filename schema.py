"""Structured resume content.

The LLM fills this schema from the candidate's resume + the job description.
The fields map 1:1 onto the Jake's Resume LaTeX template (templates/jake_resume.tex.j2),
so the rendered .tex is always structurally valid.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class Heading(BaseModel):
    name: str
    phone: str = ""
    email: str = ""
    # Social links WITHOUT the scheme, e.g. "linkedin.com/in/jake".
    linkedin: str = ""
    github: str = ""
    kaggle: str = ""


class Education(BaseModel):
    institution: str
    dates: str = ""
    degree: str = ""
    # 4th slot, rendered bold, e.g. "8.78 CGPA" or "94%".
    detail: str = ""


class Experience(BaseModel):
    title: str
    dates: str = ""
    organization: str = ""
    location: str = ""
    bullets: List[str] = Field(default_factory=list)
    # Rendered as a bold "Tools: ..." bullet after the regular bullets.
    tools: str = ""


class Project(BaseModel):
    name: str
    dates: str = ""
    bullets: List[str] = Field(default_factory=list)
    tools: str = ""


class SkillGroup(BaseModel):
    category: str
    items: str


class ResumeContent(BaseModel):
    heading: Heading
    education: List[Education] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    skills: List[SkillGroup] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
