"""Small visual system for the Streamlit demo.

The demo is data-heavy, so the styling stays deliberately quiet: one dark
surface, one aurora accent, and a few reusable primitives (brand, hero,
metric cards) that make the pages feel like one product instead of separate
scripts.
"""
from __future__ import annotations

import streamlit as st


THEME_CSS = """
<style>
  :root {
    --cl-bg: #080d19;
    --cl-surface: #101a2e;
    --cl-surface-2: #16233a;
    --cl-line: rgba(148, 163, 184, 0.18);
    --cl-ink: #e8eefb;
    --cl-muted: #9aa9c2;
    --cl-violet: #8b5cf6;
    --cl-cyan: #22d3ee;
    --cl-mint: #34d399;
  }

  .stApp {
    color: var(--cl-ink);
    background:
      radial-gradient(1100px 620px at 12% -10%, rgba(139, 92, 246, 0.22), transparent 60%),
      radial-gradient(900px 540px at 92% 4%, rgba(34, 211, 238, 0.13), transparent 62%),
      linear-gradient(180deg, #080d19 0%, #0a1222 48%, #080d19 100%);
  }
  [data-testid="stHeader"] { background: transparent; }
  .stAppToolbar, [data-testid="stAppToolbar"],
  [data-testid="stAppDeployButton"] { display: none !important; }
  #MainMenu, footer { visibility: hidden; }
  .block-container {
    max-width: 1280px;
    padding-top: 2.1rem;
    padding-bottom: 3rem;
  }

  h1 {
    font-size: 2.35rem;
    line-height: 1.12;
    letter-spacing: -0.025em;
    font-weight: 800;
    background: linear-gradient(92deg, #f1e8ff 0%, #a5f3fc 55%, #86efac 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  h2, h3 { color: var(--cl-ink); letter-spacing: -0.01em; }
  p, li, label, [data-testid="stMarkdownContainer"] { color: #c6d2e6; }
  [data-testid="stCaptionContainer"] { color: var(--cl-muted); }
  a { color: #7dd3fc; }

  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #080d19 0%, #0d172b 58%, #0a1222 100%);
    border-right: 1px solid var(--cl-line);
  }
  [data-testid="stSidebar"] .block-container { padding-top: 1.1rem; }
  [data-testid="stSidebar"] [role="radiogroup"] > label {
    border-radius: 12px;
    padding: 0.28rem 0.55rem;
    margin: 0.08rem 0;
    transition: background 160ms ease, transform 160ms ease;
  }
  [data-testid="stSidebar"] [role="radiogroup"] > label:hover {
    background: rgba(139, 92, 246, 0.11);
    transform: translateX(2px);
  }

  [data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(22, 35, 58, 0.92), rgba(12, 21, 38, 0.94));
    border: 1px solid var(--cl-line);
    border-radius: 18px;
    padding: 0.9rem 1rem;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.16);
  }
  [data-testid="stMetricLabel"] { color: var(--cl-muted); }
  [data-testid="stMetricValue"] { color: #ffffff; font-weight: 800; }
  [data-testid="stMetricDelta"] { color: var(--cl-mint); }

  .stButton > button {
    border-radius: 999px;
    border: 1px solid var(--cl-line);
    background: rgba(18, 30, 50, 0.9);
    color: var(--cl-ink);
    transition: border-color 160ms ease, transform 160ms ease;
  }
  .stButton > button:hover {
    border-color: var(--cl-violet);
    transform: translateY(-1px);
  }

  [data-testid="stDataFrame"] {
    border: 1px solid var(--cl-line);
    border-radius: 16px;
    overflow: hidden;
  }
  [data-testid="stExpander"] {
    border: 1px solid var(--cl-line);
    border-radius: 16px;
    background: rgba(13, 23, 43, 0.55);
    overflow: hidden;
  }
  [data-testid="stAlert"] { border-radius: 14px; }

  .stTabs [data-baseweb="tab-list"] {
    gap: 0.35rem;
    border-bottom: 1px solid var(--cl-line);
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 999px;
    padding: 0.35rem 0.9rem;
    color: var(--cl-muted);
  }
  .stTabs [aria-selected="true"] {
    color: #ffffff;
    background: linear-gradient(100deg, rgba(139, 92, 246, 0.4), rgba(34, 211, 238, 0.22));
  }

  .cl-brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.2rem 0 1.1rem;
  }
  .cl-mark {
    width: 42px;
    height: 42px;
    border-radius: 14px;
    display: grid;
    place-items: center;
    font-weight: 900;
    font-size: 0.9rem;
    color: #07111f;
    background: linear-gradient(135deg, #c4b5fd, #67e8f9 55%, #86efac);
    box-shadow: 0 8px 24px rgba(34, 211, 238, 0.18);
  }
  .cl-name {
    font-size: 1.22rem;
    font-weight: 850;
    letter-spacing: -0.02em;
    background: linear-gradient(92deg, #f1e8ff, #a5f3fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .cl-sub { margin-top: 0.15rem; color: var(--cl-muted); font-size: 0.72rem; }

  .cl-hero {
    position: relative;
    overflow: hidden;
    margin: 0.1rem 0 1.25rem;
    padding: 1.3rem 1.5rem 1.2rem;
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 24px;
    background:
      radial-gradient(600px 260px at 0% 0%, rgba(139, 92, 246, 0.26), transparent 65%),
      radial-gradient(520px 260px at 100% 100%, rgba(34, 211, 238, 0.14), transparent 68%),
      rgba(14, 24, 43, 0.78);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.18);
  }
  .cl-eyebrow {
    color: #8be9fd;
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.18em;
    text-transform: uppercase;
  }
  .cl-hero h1 { margin: 0.35rem 0 0.35rem; }
  .cl-hero p { max-width: 760px; margin: 0; color: #aebbd2; font-size: 0.96rem; line-height: 1.55; }
  .cl-chips { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.85rem; }
  .cl-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    padding: 0.25rem 0.6rem;
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 999px;
    background: rgba(15, 25, 45, 0.7);
    color: #c7d2e5;
    font-size: 0.73rem;
  }
  .cl-chip strong { color: #f1e8ff; font-weight: 700; }

  .cl-story {
    margin: 0.15rem 0 1.05rem;
    padding: 0.9rem 1.05rem;
    border-left: 2px solid var(--cl-cyan);
    border-radius: 0 14px 14px 0;
    background: rgba(34, 211, 238, 0.055);
    color: #c7d2e5;
    line-height: 1.65;
  }
  .cl-story strong { color: #f1e8ff; }
  .cl-muted { color: var(--cl-muted); }

  [data-testid="stArrowVegaLiteChart"] { background: transparent; }
  [data-testid="stArrowVegaLiteChart"] canvas { border-radius: 16px; }
  hr { border-color: var(--cl-line); }
</style>
"""


def inject_theme() -> None:
    """Apply the global visual system once per Streamlit run."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)


def first_visit_theme() -> None:
    """Give the welcome and example screens a focused reading width."""
    st.markdown(
        """
        <style>
          [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
          [data-testid="stSidebarOpenButton"] { display: none !important; }
          [data-testid="stMainBlockContainer"], .block-container { max-width: 880px; }
          .st-key-first_visit_welcome {
            padding-top: clamp(1rem, 8vh, 5rem);
            animation: cl-guide-enter 520ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
          }
          .st-key-first_visit_step_1 iframe {
            border: 1px solid #384a61;
            border-radius: 16px;
          }
          [class*="st-key-first_visit_step_"] {
            animation: cl-guide-enter 420ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
          }
          [class*="st-key-first_visit_step_"] [data-testid="stMetric"] {
            animation: cl-metric-enter 480ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
          }
          [class*="st-key-first_visit_step_"] [data-testid="stAlert"] {
            animation: cl-metric-enter 520ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
          }
          [data-testid="stProgress"] > div > div > div > div {
            transition: width 520ms cubic-bezier(0.2, 0.8, 0.2, 1);
          }
          @keyframes cl-guide-enter {
            0% { opacity: 0; transform: translateY(14px) scale(0.995); filter: blur(3px); }
            100% { opacity: 1; transform: translateY(0) scale(1); filter: blur(0); }
          }
          @keyframes cl-metric-enter {
            0% { opacity: 0; transform: translateY(8px) scale(0.985); }
            100% { opacity: 1; transform: translateY(0) scale(1); }
          }
          @media (prefers-reduced-motion: reduce) {
            .st-key-first_visit_welcome,
            [class*="st-key-first_visit_step_"],
            [class*="st-key-first_visit_step_"] [data-testid="stMetric"],
            [class*="st-key-first_visit_step_"] [data-testid="stAlert"],
            .cl-guide-progress [aria-current="step"]::after {
              animation: none;
            }
            [data-testid="stProgress"] > div > div > div > div { transition: none; }
          }
          .cl-guide-progress {
            margin: 0 0 0.1rem;
            padding: 0;
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem 1.25rem;
            list-style: none;
            color: var(--cl-muted);
            font-size: 0.84rem;
          }
          .cl-guide-progress [aria-current="step"] { color: var(--cl-cyan); font-weight: 700; }
          .cl-guide-progress [aria-current="step"]::after {
            content: "●";
            margin-left: 0.3rem;
            font-size: 0.55rem;
            vertical-align: 0.12rem;
            animation: cl-pulse 1.8s ease-in-out infinite;
          }
          @keyframes cl-pulse {
            0%, 100% { opacity: 0.45; transform: scale(0.85); }
            50% { opacity: 1; transform: scale(1.1); }
          }
          :is(.st-key-first_visit_welcome, [class*="st-key-first_visit_step_"]) .stButton button,
          [class*="st-key-first_visit_step_"] .stExpander summary {
            color: #f7fbff;
            background: #3d536d;
            border: 1px solid #9cb2cf;
          }
          :is(.st-key-first_visit_welcome, [class*="st-key-first_visit_step_"])
            .stButton button:is([kind="primary"], [data-testid="stBaseButton-primary"]) {
            background: #276b89;
            border-color: #92ddf8;
          }
          :is(.st-key-first_visit_welcome, [class*="st-key-first_visit_step_"]) .stButton button:hover,
          [class*="st-key-first_visit_step_"] .stExpander summary:hover {
            border-color: #e2f5ff;
          }
          :is(.st-key-first_visit_welcome, [class*="st-key-first_visit_step_"]) .stButton button
            :is(p, [data-testid="stMarkdownContainer"]),
          [class*="st-key-first_visit_step_"] .stExpander summary :is(p, [data-testid="stMarkdownContainer"]) {
            color: inherit;
          }
          :is(.st-key-guide_timeline_actions, .st-key-guide_map_panel) .stExpander details { border: 0; }
          :is(.st-key-guide_timeline_actions, .st-key-guide_map_panel) .stExpander:has(details:not([open])) {
            width: fit-content;
            max-width: 100%;
          }
          .st-key-guide_timeline_actions .stExpander summary,
          .st-key-guide_timeline_actions .stButton button,
          .st-key-guide_map_panel .stExpander summary {
            border-radius: 10px;
            min-height: 42px;
            padding: 0.5rem 0.8rem;
          }
          .st-key-guide_map_panel button[data-variant="segmented_control"] {
            min-height: 42px;
            color: #f7fbff;
            background: #3d536d;
            border-color: #9cb2cf;
          }
          .st-key-guide_map_panel .stButtonGroup button[data-variant="segmented_control"][aria-checked="true"] {
            background: #276b89;
            border-color: #92ddf8;
            font-weight: 700;
          }
          .st-key-guide_map_panel button[data-variant="segmented_control"] p { color: inherit; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def home_embed_theme() -> None:
    """Full-width shell for the embedded B2 homepage."""
    st.markdown(
        """
        <style>
          [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
          [data-testid="stSidebarOpenButton"] { display: none !important; }
          [data-testid="stMainBlockContainer"], .block-container {
            max-width: 1240px;
            padding-top: 0.35rem;
            padding-bottom: 0.6rem;
          }
          [data-testid="stAppViewContainer"] > .main { background: #080d19; }
          .st-key-home_embed iframe {
            border: 0;
            border-radius: 18px;
            box-shadow: 0 24px 70px rgba(0, 0, 0, 0.35);
          }
          .st-key-home_embed { animation: cl-home-embed-in 520ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
          @keyframes cl-home-embed-in {
            from { opacity: 0; transform: translateY(14px); }
            to { opacity: 1; transform: translateY(0); }
          }
          @media (prefers-reduced-motion: reduce) {
            .st-key-home_embed { animation: none; }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def guide_progress(step: int, labels: tuple[str, ...] | None = None) -> None:
    labels = labels or ("看变化", "看研究版图", "看预测怎么验证")
    entries = []
    for index, label in enumerate(labels, start=1):
        current = ' aria-current="step"' if index == step else ""
        entries.append(f"<li{current}>{index}. {label}</li>")
    st.markdown(
        '<ol class="cl-guide-progress" aria-label="新手引导进度">' + "".join(entries) + "</ol>",
        unsafe_allow_html=True,
    )


def sidebar_brand() -> None:
    st.sidebar.markdown(
        """
        <div class="cl-brand">
          <div class="cl-mark">CL</div>
          <div>
            <div class="cl-name">Concept Life</div>
            <div class="cl-sub">学术概念生命周期 · AI3602</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def hero(
    eyebrow: str,
    title: str,
    subtitle: str,
    chips: list[str] | None = None,
) -> None:
    """Render a page hero with an optional row of compact facts."""
    chip_html = ""
    if chips:
        chip_html = (
            '<div class="cl-chips">'
            + "".join(f'<span class="cl-chip">{chip}</span>' for chip in chips)
            + "</div>"
        )
    st.markdown(
        f"""
        <section class="cl-hero">
          <div class="cl-eyebrow">{eyebrow}</div>
          <h1>{title}</h1>
          <p>{subtitle}</p>
          {chip_html}
        </section>
        """,
        unsafe_allow_html=True,
    )


def story(text: str) -> None:
    st.markdown(f'<div class="cl-story">{text}</div>', unsafe_allow_html=True)

