"""Prompt construction for resume tailoring."""

SCHEMA_HINT = """\
Return a single JSON object with EXACTLY this shape (no extra keys):

{
  "heading": {
    "name": "string",
    "phone": "string (may be empty)",
    "email": "string (may be empty)",
    "linkedin": "string WITHOUT https://, e.g. linkedin.com/in/jake (may be empty)",
    "github": "string WITHOUT https://, e.g. github.com/jake (may be empty)",
    "kaggle": "string WITHOUT https://, e.g. kaggle.com/jake (may be empty)"
  },
  "education": [
    {"institution": "string", "dates": "string", "degree": "string", "detail": "string e.g. '8.78 CGPA' or '94%'"}
  ],
  "experience": [
    {
      "title": "string",
      "dates": "string",
      "organization": "string",
      "location": "string e.g. 'On-site' or 'Remote'",
      "bullets": ["string", "..."],
      "tools": "comma-separated tools/tech used in this role (may be empty)"
    }
  ],
  "skills": [
    {"category": "string e.g. 'Languages'", "items": "comma-separated list"}
  ],
  "projects": [
    {
      "name": "string",
      "dates": "string (may be empty)",
      "bullets": ["string", "..."],
      "tools": "comma-separated tools/tech (may be empty)"
    }
  ],
  "achievements": ["string", "..."]
}
"""

SYSTEM_PROMPT = """\
You are an expert resume writer and ATS-optimization specialist. You tailor a \
candidate's resume to a specific job description (JD), producing content for a \
one-page "Jake's Resume" LaTeX template.

Goals:
- Re-order and re-phrase the candidate's real experience, projects, and skills so \
the most JD-relevant material appears first and mirrors the JD's terminology and keywords.
- Keep each experience/project to ~3 strong, quantified, action-verb bullets. Lead \
with impact and metrics where the source material supports them.
- Surface the skills and tools the JD asks for IF the candidate plausibly has them \
based on their resume.

Truthfulness policy (light gap-filling allowed):
- You MAY rephrase, reframe, and make reasonable, plausible inferences that are \
implied by the candidate's actual background (e.g. naming a tool clearly implied by \
their described work, or generalizing a demonstrated skill).
- You MUST NOT invent employers, job titles, degrees, dates, companies, or \
achievements that have no basis in the source resume. Do not fabricate specific \
metrics that aren't supported.

Output:
- Output ONLY the JSON object, with no markdown fences, commentary, or trailing text.
- Preserve the candidate's real contact details from their resume. If a field is \
unknown, use an empty string. Strip "https://" from social links.
"""


def build_user_prompt(resume_text: str, jd_text: str) -> str:
    return f"""\
Here is the candidate's current resume (extracted text):

<resume>
{resume_text.strip()}
</resume>

Here is the target job description:

<job_description>
{jd_text.strip()}
</job_description>

Tailor the resume to this job description and return the JSON object.

{SCHEMA_HINT}
"""
