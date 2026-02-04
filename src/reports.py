"""
Report loading and summarization.
"""
from pathlib import Path
import re
from typing import Optional

from .agent import complete


def _reports_path() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "reports"


def list_reports() -> list[tuple[str, str]]:
    """Return list of (filename, path) for markdown reports."""
    path = _reports_path()
    if not path.exists():
        return []
    out = []
    for f in sorted(path.glob("*.md")):
        out.append((f.name, str(f)))
    return out


def load_report_content(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def _tidy_markdown(text: str) -> str:
    def tidy_line(line: str) -> str:
        if not line.strip():
            return ""
        prefix = ""
        match = re.match(r"^(\s*[-*\d\.\)]+\s+)(.*)$", line)
        if match:
            prefix, body = match.groups()
        else:
            body = line
        body = re.sub(r",(?=\S)", ", ", body)
        body = body.replace(" ,", ", ")
        body = re.sub(r"(?<=\S)\(", " (", body)
        body = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", body)
        body = re.sub(r"\s{2,}", " ", body)
        return f"{prefix}{body.strip()}"

    return "\n".join(tidy_line(line) for line in text.splitlines())


def summarize_report(
    content: str,
    title: Optional[str] = None,
    use_llm: bool = True,
) -> str:
    """
    Summarize report content into bullets and takeaways.
    If use_llm is False or LLM unavailable, returns a simple extract (first 500 chars + structure).
    """
    if use_llm:
        system = (
            "You are an analyst assistant. Summarize the following report in 4-6 bullet points. "
            "Include key numbers and one or two recommended next steps. Be concise."
        )
        prompt = f"Report title: {title or 'Untitled'}\n\nContent:\n{content[:6000]}"
        summary = complete(prompt, system=system)
        return _tidy_markdown(summary)
    # Fallback: simple extract
    lines = [l.strip() for l in content.split("\n") if l.strip() and not l.strip().startswith("#")]
    head = " ".join(lines[:15])[:500]
    return _tidy_markdown(
        f"**Short extract (no LLM):**\n\n{head}...\n\n*Enable Ollama for a full summary.*"
    )
