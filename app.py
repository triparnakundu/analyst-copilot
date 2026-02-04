"""
Analyst Copilot — Streamlit app.
CRM Q&A · Report summarization · SQL + Viz · Docs RAG · Trends · Dashboard.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.agent import complete, get_agent_mode
from src.crm import (
    load_opportunities,
    load_accounts,
    get_pipeline_by_stage,
    get_pipeline_by_region,
    get_pipeline_by_manager,
    get_pipeline_by_segment,
    get_pipeline_by_owner,
    get_top_opportunities,
    get_top_accounts,
    get_crm_summary,
)
from src.reports import list_reports, load_report_content, summarize_report
from src.suggestions import suggest_next_analyses
from src.evaluation import log_interaction, get_usage_stats
from src import trends


def _md_to_html(text: str) -> str:
    import re
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    s = s.replace("\n", "<br>")
    return s


st.set_page_config(
    page_title="Analyst Copilot",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for polished look
st.markdown("""
<style>
    /* Header */
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.25rem;
    }
    .main-subtitle {
        color: #64748b;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    /* Response card */
    .response-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-top: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    /* Metric highlight */
    .metric-highlight {
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
        padding: 1rem 1.25rem;
        border-radius: 10px;
        border-left: 4px solid #2563eb;
    }
    /* Section title */
    .section-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #334155;
        margin: 1.5rem 0 0.75rem 0;
    }
</style>
""", unsafe_allow_html=True)

mode = get_agent_mode()
st.sidebar.markdown("### 📊 Analyst Copilot")
st.sidebar.markdown("---")
st.sidebar.markdown(f"**LLM mode:** `{mode}`")
if mode == "demo":
    st.sidebar.info("Run `ollama serve` and `ollama pull llama3.2` for full LLM answers, or set `OPENAI_API_KEY`.")
else:
    st.sidebar.success("LLM ready")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigate", ["Copilot", "Dashboard"], label_visibility="collapsed")

if page == "Copilot":
    st.markdown('<p class="main-header">Analyst Copilot</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="main-subtitle">Ask questions over CRM data, summarize reports, generate SQL, search docs, and get suggested next analyses.</p>',
        unsafe_allow_html=True,
    )

    tab_q, tab_report, tab_suggest, tab_sql, tab_docs = st.tabs(
        ["CRM Q&A", "Summarize report", "Suggest next analyses", "SQL + Viz", "Docs Q&A"]
    )

    with tab_q:
        query = st.text_input(
            "Ask a question",
            key="qa_query",
            placeholder="e.g. What are the top 5 opportunities in EMEA? How much pipeline do Mid-Market reps own?",
            label_visibility="collapsed",
        )
        if query:
            with st.spinner("Querying CRM and generating answer…"):
                summary = get_crm_summary()
                top = get_top_opportunities(5)
                top_accounts = get_top_accounts(5)
                by_region = get_pipeline_by_region()
                by_manager = get_pipeline_by_manager().head(10)
                by_segment = get_pipeline_by_segment()
                by_owner = get_pipeline_by_owner().head(10)
                context = (
                    f"CRM summary: {summary['open_opportunities']} open opps, "
                    f"${summary['total_open_pipeline']:,.0f} pipeline. "
                    f"Top opportunities:\n{top.to_string() if not top.empty else 'N/A'}. "
                    f"Top accounts by ARR:\n{top_accounts.to_string() if not top_accounts.empty else 'N/A'}. "
                    f"Pipeline by region:\n{by_region.to_string() if not by_region.empty else 'N/A'}. "
                    f"Pipeline by manager:\n{by_manager.to_string() if not by_manager.empty else 'N/A'}. "
                    f"Pipeline by segment:\n{by_segment.to_string() if not by_segment.empty else 'N/A'}. "
                    f"Pipeline by owner:\n{by_owner.to_string() if not by_owner.empty else 'N/A'}."
                )
                system = (
                    "You are an analyst assistant. Answer the user's question about the CRM data "
                    "using only the context below. Be concise; include numbers where relevant. "
                    "If the context does not contain the answer, say so."
                )
                answer = complete(f"Context:\n{context}\n\nQuestion: {query}", system=system)
            st.markdown(f'<div class="response-card">{_md_to_html(answer)}</div>', unsafe_allow_html=True)
            log_interaction("qa", query=query, response_length=len(answer), mode=mode)

    with tab_report:
        reports = list_reports()
        if not reports:
            st.warning("No reports in `data/reports/`. Add some `.md` files.")
        else:
            chosen = st.selectbox("Choose a report", [name for name, _ in reports], key="report_select")
            if chosen:
                path = next(p for n, p in reports if n == chosen)
                content = load_report_content(path)
                if st.button("Summarize report", key="summarize_btn", type="primary"):
                    with st.spinner("Summarizing…"):
                        summary_text = summarize_report(content, title=chosen)
                    st.markdown(f'<div class="response-card">{_md_to_html(summary_text)}</div>', unsafe_allow_html=True)
                    log_interaction("summarize", query=chosen, response_length=len(summary_text), mode=mode)

    with tab_suggest:
        st.markdown("Get suggested next analyses or reports based on CRM and recent context.")
        if st.button("Suggest next analyses", key="suggest_btn", type="primary"):
            with st.spinner("Generating suggestions…"):
                suggestions = suggest_next_analyses(use_llm=(mode in ("ollama", "openai")))
            st.markdown('<div class="response-card"><ul>' + ''.join(f'<li>{s}</li>' for s in suggestions) + '</ul></div>', unsafe_allow_html=True)
            log_interaction("suggest", response_length=sum(len(s) for s in suggestions), mode=mode)

    with tab_sql:
        st.markdown("Ask a business question; the copilot writes SQL, runs it, visualizes results, and explains findings.")
        sql_question = st.text_input(
            "Question",
            key="sql_question",
            placeholder="e.g. Show top 10 owners by open pipeline amount",
            label_visibility="collapsed",
        )
        if st.button("Run SQL analysis", key="sql_btn", type="primary") and sql_question:
            with st.spinner("Generating SQL and running query…"):
                from src import sql_agent
                result = sql_agent.answer_sql_question(sql_question)
            if result.error:
                st.error(f"SQL error: {result.error}")
            else:
                st.code(result.sql, language="sql")
                if result.dataframe is not None and not result.dataframe.empty:
                    st.dataframe(result.dataframe, use_container_width=True)
                    numeric_cols = result.dataframe.select_dtypes(include="number").columns
                    if len(numeric_cols) >= 1 and len(result.dataframe.columns) >= 2:
                        x_col = result.dataframe.columns[0]
                        y_col = numeric_cols[0]
                        fig_sql = px.bar(result.dataframe, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
                        fig_sql.update_layout(margin=dict(t=40), template="plotly_white")
                        st.plotly_chart(fig_sql, use_container_width=True)
                if result.summary:
                    st.markdown(f'<div class="response-card">{_md_to_html(result.summary)}</div>', unsafe_allow_html=True)

    with tab_docs:
        st.markdown("Ask questions over internal reports and documentation (RAG).")
        doc_question = st.text_input(
            "Docs question",
            key="doc_question",
            placeholder="e.g. What were the major churn risks in Q1?",
            label_visibility="collapsed",
        )
        if st.button("Search docs", key="doc_btn", type="primary") and doc_question:
            with st.spinner("Retrieving relevant documents…"):
                from src import rag
                rag_result = rag.rag_answer(doc_question)
            st.markdown(f'<div class="response-card">{_md_to_html(rag_result["answer"])}</div>', unsafe_allow_html=True)
            if rag_result["sources"]:
                st.caption("Sources: " + ", ".join(rag_result["sources"]))

else:
    st.markdown('<p class="main-header">Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="main-subtitle">Pipeline and usage visualizations.</p>', unsafe_allow_html=True)

    opps = load_opportunities()
    accounts = load_accounts()
    summary = get_crm_summary()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total accounts", summary["total_accounts"])
    with col2:
        st.metric("Open pipeline ($)", f"{summary['total_open_pipeline']:,.0f}")
    with col3:
        st.metric("Open opportunities", summary["open_opportunities"])

    if not opps.empty:
        by_stage = get_pipeline_by_stage()
        by_region = get_pipeline_by_region()

        c1, c2 = st.columns(2)
        with c1:
            fig_stage = px.bar(
                by_stage,
                x="stage",
                y="total_amount",
                title="Pipeline by stage",
                labels={"total_amount": "Amount ($)", "stage": "Stage"},
                color="total_amount",
                color_continuous_scale="Blues",
            )
            fig_stage.update_layout(showlegend=False, margin=dict(t=40), template="plotly_white")
            st.plotly_chart(fig_stage, use_container_width=True)
        with c2:
            fig_region = px.pie(
                by_region,
                values="total_amount",
                names="region",
                title="Pipeline by region",
                hole=0.4,
            )
            fig_region.update_layout(margin=dict(t=40), template="plotly_white")
            st.plotly_chart(fig_region, use_container_width=True)

    if not accounts.empty:
        arr_by_region = accounts.groupby("region", as_index=False)["arr"].sum()
        fig_arr = px.bar(
            arr_by_region,
            x="region",
            y="arr",
            title="ARR by region",
            labels={"arr": "ARR ($)", "region": "Region"},
            color="arr",
            color_continuous_scale="Greens",
        )
        fig_arr.update_layout(showlegend=False, margin=dict(t=40), template="plotly_white")
        st.plotly_chart(fig_arr, use_container_width=True)

    st.markdown("---")
    st.subheader("Trend detection")
    trend_summary_text = trends.trend_summary()
    st.markdown(f'<div class="response-card">{_md_to_html(trend_summary_text)}</div>', unsafe_allow_html=True)
    trend_fig = trends.monthly_trend_chart()
    if trend_fig:
        trend_fig.update_layout(template="plotly_white")
        st.plotly_chart(trend_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Usage & evaluation")
    stats = get_usage_stats()
    if stats["total_interactions"] == 0:
        st.caption("Use the Copilot tab to generate interactions; metrics will appear here.")
    else:
        u1, u2, u3 = st.columns(3)
        with u1:
            st.metric("Total interactions", stats["total_interactions"])
        with u2:
            st.metric("Avg response length", f"{stats['avg_response_length']:.0f} chars")
        with u3:
            modes = stats.get("by_mode", {})
            st.metric("Mode", ", ".join(f"{k}: {v}" for k, v in modes.items()) or "—")
        by_kind = stats.get("by_kind", {})
        if by_kind:
            fig_usage = go.Figure(data=[go.Bar(x=list(by_kind.keys()), y=list(by_kind.values()))])
            fig_usage.update_layout(
                title="Interactions by type",
                xaxis_title="Type",
                yaxis_title="Count",
                margin=dict(t=40),
                template="plotly_white",
            )
            st.plotly_chart(fig_usage, use_container_width=True)
