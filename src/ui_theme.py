"""
Shared Streamlit theme and editorial UI helpers.
"""

from __future__ import annotations

from html import escape
from textwrap import dedent
from typing import Sequence

import streamlit as st


def apply_editorial_theme(page_key: str) -> None:
    session_key = f"_editorial_theme_applied_{page_key}"
    if st.session_state.get(session_key):
        return

    st.markdown(
        dedent(
            """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

        :root {
            --ui-accent: #923219;
            --ui-accent-strong: #7e2c17;
            --ui-accent-soft: #f1ded6;
            --ui-accent-ghost: #faf1ec;
            --ui-text: #1a1a1a;
            --ui-muted: #6b6b6b;
            --ui-border: #e5e5e5;
            --ui-border-soft: #ebe3dc;
            --ui-bg: #fbf8f5;
            --ui-card: #ffffff;
            --ui-surface: #f7f4f1;
            --ui-shadow: 0 24px 80px rgba(18, 18, 18, 0.06);
        }

        html,
        body,
        button,
        input,
        textarea,
        select,
        option,
        [class*="css"],
        [data-testid="stAppViewContainer"] *,
        [data-baseweb] *,
        [role="listbox"] *,
        [role="dialog"] * {
            font-family: "Manrope", "Manrope Fallback", system-ui, sans-serif;
        }

        html, body, .stApp, [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at top right, rgba(241, 222, 214, 0.45), transparent 28%),
                linear-gradient(180deg, #ffffff 0%, var(--ui-bg) 100%);
            color: var(--ui-text);
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            max-width: 1240px;
            padding-top: 1.2rem;
            padding-bottom: 2.8rem;
        }

        [data-testid="stSidebar"] {
            background: rgba(255, 255, 255, 0.86);
            border-right: 1px solid var(--ui-border-soft);
            backdrop-filter: blur(12px);
        }

        [data-testid="stSidebar"] > div:first-child {
            padding-top: 2rem;
            padding-left: 1.25rem;
            padding-right: 1.25rem;
        }

        h1, h2, h3 {
            color: var(--ui-text);
            font-weight: 500;
            letter-spacing: -0.04em;
        }

        h1 {
            font-size: clamp(1.95rem, 2.8vw, 2.9rem);
            line-height: 1.02;
        }

        h2 {
            font-size: clamp(1.45rem, 2vw, 2.05rem);
            line-height: 1.08;
        }

        h3 {
            font-size: 1.12rem;
            line-height: 1.22;
        }

        p, li, label {
            color: var(--ui-text);
            font-size: 0.97rem;
        }

        a {
            color: var(--ui-text);
            text-decoration: none;
        }

        a:hover {
            color: var(--ui-accent);
        }

        hr, .stDivider {
            border-color: var(--ui-border-soft);
        }

        .editorial-kicker {
            margin: 0 0 1rem;
            color: var(--ui-accent);
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-size: 0.82rem;
            font-weight: 600;
        }

        .editorial-title {
            margin: 0;
            max-width: 12ch;
        }

        .editorial-lead {
            margin: 1.25rem 0 0;
            max-width: 39rem;
            color: var(--ui-muted);
            font-size: 1.18rem;
            line-height: 1.55;
        }

        .editorial-hero-card {
            position: relative;
            overflow: hidden;
            min-height: 320px;
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid var(--ui-border-soft);
            box-shadow: var(--ui-shadow);
        }

        .editorial-hero-card::before {
            content: "";
            position: absolute;
            left: 0;
            right: 0;
            top: 0;
            height: 38px;
            background: linear-gradient(90deg, rgba(241, 222, 214, 0.9), rgba(251, 248, 245, 0.2));
            border-bottom: 1px solid var(--ui-border-soft);
        }

        .editorial-hero-card-inner {
            padding: 3.15rem 1.35rem 1.35rem;
        }

        .editorial-card-kicker {
            color: var(--ui-muted);
            font-size: 0.82rem;
            margin-bottom: 1.1rem;
        }

        .editorial-preview-row {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 1rem;
            padding: 0.74rem 0;
            border-top: 1px solid var(--ui-border-soft);
        }

        .editorial-preview-row:first-child {
            border-top: 0;
            padding-top: 0;
        }

        .editorial-preview-label {
            color: var(--ui-muted);
            font-size: 0.92rem;
        }

        .editorial-preview-value {
            color: var(--ui-text);
            font-size: 0.98rem;
            font-weight: 600;
            text-align: right;
        }

        .editorial-stat-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 1rem;
            margin: 1.5rem 0 2rem;
        }

        .editorial-stat {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid var(--ui-border-soft);
            box-shadow: var(--ui-shadow);
            padding: 1.15rem 1.15rem 1.05rem;
        }

        .editorial-stat-label {
            color: var(--ui-accent);
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-size: 0.78rem;
            margin-bottom: 0.55rem;
        }

        .editorial-stat-value {
            color: var(--ui-text);
            font-size: 1.3rem;
            font-weight: 600;
            line-height: 1.15;
        }

        .editorial-stat-note {
            color: var(--ui-muted);
            font-size: 0.92rem;
            margin-top: 0.35rem;
            line-height: 1.45;
        }

        [data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid var(--ui-border-soft);
            box-shadow: var(--ui-shadow);
            padding: 1rem 1.05rem;
        }

        [data-testid="stMetricLabel"] {
            color: var(--ui-accent);
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-size: 0.78rem;
        }

        [data-testid="stMetricValue"] {
            color: var(--ui-text);
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 1.6rem;
            border-bottom: 1px solid var(--ui-border-soft);
            margin-bottom: 1.4rem;
        }

        .stTabs [data-baseweb="tab"] {
            height: auto;
            background: transparent;
            padding: 0 0 0.9rem 0;
            color: var(--ui-muted);
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-size: 0.78rem;
        }

        .stTabs [aria-selected="true"] {
            color: var(--ui-accent);
            border-bottom: 1px solid var(--ui-accent);
        }

        .stButton button,
        .stDownloadButton button {
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid var(--ui-border);
            color: var(--ui-text);
            border-radius: 0;
            padding: 0.72rem 1rem;
            font-weight: 600;
            font-size: 0.95rem;
            transition: all 0.16s ease;
            box-shadow: none;
        }

        .stButton button:hover,
        .stDownloadButton button:hover {
            border-color: var(--ui-accent);
            color: var(--ui-accent);
            background: var(--ui-accent-ghost);
        }

        .stButton button[kind="primary"],
        .stButton button[data-testid="stBaseButton-primary"],
        .stButton button[data-testid="baseButton-primary"] {
            background: #fff8f4 !important;
            color: var(--ui-accent) !important;
            border-color: rgba(146, 50, 25, 0.32) !important;
            box-shadow: 0 10px 28px rgba(146, 50, 25, 0.10);
        }

        .stButton button[kind="primary"]:hover,
        .stButton button[data-testid="stBaseButton-primary"]:hover,
        .stButton button[data-testid="baseButton-primary"]:hover {
            background: var(--ui-accent);
            color: #ffffff !important;
            border-color: var(--ui-accent) !important;
        }

        .stTextInput input,
        .stNumberInput input,
        .stTextArea textarea {
            background: rgba(255, 255, 255, 0.96) !important;
            border: 1px solid var(--ui-border-soft) !important;
            border-radius: 0 !important;
            color: var(--ui-text) !important;
            padding: 0.85rem 1rem !important;
        }

        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div {
            border-color: var(--ui-border-soft) !important;
            border-radius: 0 !important;
            background: rgba(255, 255, 255, 0.96) !important;
        }

        .stCheckbox label,
        .stRadio label {
            color: var(--ui-text) !important;
        }

        div[data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.8);
            border: 1px solid var(--ui-border-soft);
            box-shadow: var(--ui-shadow);
            padding: 1.2rem;
        }

        [data-testid="stChatMessage"] {
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid var(--ui-border-soft);
            box-shadow: var(--ui-shadow);
            border-radius: 0;
            padding: 1.1rem 1.25rem;
            margin-bottom: 1rem;
        }

        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p {
            font-size: 0.98rem;
            line-height: 1.65;
        }

        [data-testid="stChatInput"] {
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid var(--ui-border-soft);
            box-shadow: var(--ui-shadow);
            border-radius: 0;
        }

        [data-testid="stExpander"],
        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid var(--ui-border-soft);
            box-shadow: var(--ui-shadow);
        }

        [data-testid="stAlert"] {
            border-radius: 0;
            border: 1px solid var(--ui-border-soft);
            box-shadow: var(--ui-shadow);
        }

        [data-testid="stProgressBar"] > div > div {
            background: var(--ui-accent-ghost);
        }

        [data-testid="stProgressBar"] [role="progressbar"] {
            background: var(--ui-accent);
        }

        .editorial-note {
            color: var(--ui-muted);
            font-size: 0.95rem;
            line-height: 1.55;
        }
        </style>
        """
        ),
        unsafe_allow_html=True,
    )
    st.session_state[session_key] = True


def render_editorial_hero(
    *,
    kicker: str,
    title: str,
    lead: str,
    card_kicker: str,
    rows: Sequence[tuple[str, str]],
) -> None:
    left_col, right_col = st.columns([1.35, 1], gap="large")

    with left_col:
        st.html(
            dedent(
                f"""
                <p class="editorial-kicker">{escape(kicker)}</p>
                <h1 class="editorial-title">{escape(title)}</h1>
                <p class="editorial-lead">{escape(lead)}</p>
                """
            )
        )

    with right_col:
        row_blocks = "".join(
            dedent(
                f"""
                <div class="editorial-preview-row">
                    <div class="editorial-preview-label">{escape(label)}</div>
                    <div class="editorial-preview-value">{escape(value)}</div>
                </div>
                """
            )
            for label, value in rows
        )
        st.html(
            dedent(
                f"""
                <div class="editorial-hero-card">
                    <div class="editorial-hero-card-inner">
                        <div class="editorial-card-kicker">{escape(card_kicker)}</div>
                        {row_blocks}
                    </div>
                </div>
                """
            )
        )


def render_stat_grid(items: Sequence[tuple[str, str, str | None]]) -> None:
    cards = []
    for label, value, note in items:
        note_html = f'<div class="editorial-stat-note">{escape(note)}</div>' if note else ""
        cards.append(
            dedent(
                f"""
                <div class="editorial-stat">
                    <div class="editorial-stat-label">{escape(label)}</div>
                    <div class="editorial-stat-value">{escape(value)}</div>
                    {note_html}
                </div>
                """
            )
        )

    st.html(
        dedent(
            f"""
            <div class="editorial-stat-grid">
                {"".join(cards)}
            </div>
            """
        )
    )
