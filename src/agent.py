"""
LLM agent.
Primary: Ollama (local). Optional: OpenAI if OPENAI_API_KEY is set.
Fallback: demo mode with no API calls.
"""
import os
import re
from typing import Optional

# Optional: only used if Ollama is available
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

# Optional: OpenAI (only if OPENAI_API_KEY is set)
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


DEFAULT_MODEL = "llama3.2"
DEMO_MODE = "demo"
OPENAI_DEFAULT_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")


def _ollama_available() -> bool:
    if os.environ.get("DISABLE_OLLAMA", "").strip() in {"1", "true", "yes"}:
        return False
    if not OLLAMA_AVAILABLE:
        return False
    try:
        ollama.list()
        return True
    except Exception:
        return False


def _openai_available() -> bool:
    key = os.environ.get("OPENAI_API_KEY")
    return bool(key) and OPENAI_AVAILABLE


def _strip_code_blocks(text: str) -> str:
    """Remove markdown code blocks if present."""
    if "```" in text:
        text = re.sub(r"```[\w]*\n?", "", text)
    return text.strip()


def complete(
    prompt: str,
    system: Optional[str] = None,
    model: str = DEFAULT_MODEL,
    use_demo_if_unavailable: bool = True,
) -> str:
    """
    Get a completion from the LLM.
    Uses Ollama if available; otherwise returns demo response if use_demo_if_unavailable.
    """
    prefer_openai = os.environ.get("OPENAI_PREFERRED", "").strip() in {"1", "true", "yes"}
    if _ollama_available() and not prefer_openai:
        try:
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            out = ollama.chat(model=model, messages=messages)
            reply = (out.get("message") or {}).get("content") or ""
            return _strip_code_blocks(reply)
        except Exception as e:
            if use_demo_if_unavailable:
                return _demo_response(prompt, error=str(e))
            raise
    if _openai_available():
        try:
            client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            out = client.chat.completions.create(
                model=OPENAI_DEFAULT_MODEL,
                messages=messages,
            )
            reply = out.choices[0].message.content or ""
            return _strip_code_blocks(reply)
        except Exception as e:
            if use_demo_if_unavailable:
                return _demo_response(prompt, error=str(e))
            raise
    if use_demo_if_unavailable:
        return _demo_response(prompt)
    raise RuntimeError(
        "No LLM is available. Install Ollama and run 'ollama pull llama3.2', "
        "or set OPENAI_API_KEY, or run in demo mode."
    )


def _demo_response(prompt: str, error: Optional[str] = None) -> str:
    """Predefined answers for demo mode (no LLM calls)."""
    prompt_lower = prompt.lower()
    if error:
        return (
            f"[Demo mode — Ollama was unavailable: {error}]\n\n"
            "Here is a sample answer based on typical CRM data:\n\n"
            + _demo_response(prompt, error=None)
        )
    if "top" in prompt_lower and ("opportunit" in prompt_lower or "deal" in prompt_lower):
        return (
            "**Top 5 opportunities by amount (open pipeline):**\n\n"
            "1. Gamma Platform Expansion — $80,000 (APAC, Negotiation)\n"
            "2. Epsilon Health Module — $60,000 (AMER, Discovery)\n"
            "3. Theta Analytics Pack — $55,000 (AMER, Negotiation)\n"
            "4. Eta Systems Integration — $42,000 (EMEA, Qualification)\n"
            "5. Acme Enterprise Renewal — $45,000 (EMEA, Closed Won)\n\n"
            "*Source: opportunities dataset. Excludes Closed Lost.*"
        )
    if "emea" in prompt_lower or "region" in prompt_lower or "pipeline" in prompt_lower:
        return (
            "**Pipeline by region (open opportunities):**\n\n"
            "- **EMEA:** $129,000 across 4 opportunities (e.g. Eta Systems, Acme Add-on, Kappa Renewal).\n"
            "- **AMER:** $170,000 across 3 opportunities (Beta, Epsilon, Theta).\n"
            "- **APAC:** $140,000 across 3 opportunities (Gamma, Iota, Zeta).\n\n"
            "EMEA has more deals but lower total value; APAC has the largest single deal (Gamma)."
        )
    if "summar" in prompt_lower or "report" in prompt_lower:
        return (
            "**Report summary:**\n\n"
            "- Pipeline increased ~8% WoW; EMEA +15%, APAC flat.\n"
            "- Key risks: Delta (Closed Lost); Gamma in Negotiation needs legal/security review.\n"
            "- Suggested next steps: stage velocity report, win/loss analysis, forecast rollup by region."
        )
    if "suggest" in prompt_lower or "next" in prompt_lower or "analysis" in prompt_lower:
        return (
            "**Suggested next analyses:**\n\n"
            "1. **Stage velocity** — Compare time-in-stage by region (EMEA vs AMER).\n"
            "2. **Win/loss** — Analyze Closed Lost reasons (e.g. Delta); tag by competitor/price.\n"
            "3. **Forecast rollup** — Roll pipeline by region for leadership; flag at-risk deals.\n"
            "4. **ARR vs pipeline** — Map open pipeline to next quarter ARR plan by segment."
        )
    # Default
    return (
        "Based on the CRM data and reports:\n\n"
        "- **Accounts:** 10 total; EMEA and AMER have the highest ARR.\n"
        "- **Pipeline:** Open pipeline is spread across Qualification, Discovery, Proposal, and Negotiation.\n"
        "- **Suggestions:** Run a pipeline-by-stage view and a regional breakdown for your next report.\n\n"
        "*This is a demo response. For full NL answers, run Ollama with e.g. `ollama run llama3.2`.*"
    )


def get_agent_mode() -> str:
    """Returns 'ollama', 'openai', or 'demo'."""
    prefer_openai = os.environ.get("OPENAI_PREFERRED", "").strip() in {"1", "true", "yes"}
    if prefer_openai and _openai_available():
        return "openai"
    if _ollama_available():
        return "ollama"
    if _openai_available():
        return "openai"
    return DEMO_MODE
