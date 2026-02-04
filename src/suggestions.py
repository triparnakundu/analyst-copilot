"""
Next-analysis and next-report suggestions.
Uses agent when available; otherwise rule-based suggestions from CRM/report context.
"""
from .agent import complete
from .crm import get_crm_summary, get_pipeline_by_stage, get_pipeline_by_region


def suggest_next_analyses(
    context: str = "",
    last_question: str = "",
    use_llm: bool = True,
) -> list[str]:
    """
    Suggest 3–5 next analyses or reports to run.
    context can be a report summary or CRM summary; last_question is the last user question.
    """
    if use_llm:
        summary = get_crm_summary()
        pipeline_stage = get_pipeline_by_stage()
        pipeline_region = get_pipeline_by_region()
        data_context = (
            f"CRM: {summary['open_opportunities']} open opportunities, "
            f"${summary['total_open_pipeline']:,.0f} pipeline. "
            f"Regions: {', '.join(summary['regions'])}. "
            f"Last question: {last_question or 'None'}. "
            f"Context: {context[:500] if context else 'None'}."
        )
        system = (
            "You are an analyst assistant. Suggest 3 to 5 specific next analyses or reports "
            "that would be useful (e.g. 'Run stage velocity by region', 'Build win/loss report'). "
            "One short line per suggestion. No preamble."
        )
        out = complete(
            f"Based on this context, suggest next analyses.\n\n{data_context}",
            system=system,
        )
        lines = [l.strip() for l in out.split("\n") if l.strip()]
        # Take lines that look like suggestions (start with number, bullet, or dash)
        suggestions = []
        for line in lines:
            line = line.lstrip("0123456789.-*•)\t ")
            if len(line) > 10 and len(suggestions) < 5:
                suggestions.append(line)
        return suggestions[:5] if suggestions else _rule_based_suggestions()
    return _rule_based_suggestions()


def _rule_based_suggestions() -> list[str]:
    """Rule-based suggestions when LLM is not used."""
    return [
        "Run pipeline by stage and compare WoW change.",
        "Run pipeline by region; flag regions below target.",
        "Build win/loss report for Closed Lost deals.",
        "Stage velocity: average time in each stage by region.",
        "Forecast rollup by owner for leadership review.",
    ]
