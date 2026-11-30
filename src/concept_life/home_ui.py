"""B2-inspired visual primitives for the native Streamlit homepage.

The homepage is still made of Streamlit widgets, but the shell, hero, cards,
cues and takeaways use the same palette and spacing as the B2 prototype.
"""
from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

HOME_ROOT = Path(__file__).resolve().parents[2]


def asset_uri(name: str) -> str:
    path = HOME_ROOT / "experiments" / name
    mime = "image/svg+xml" if path.suffix.lower() == ".svg" else "image/png"
    payload = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{payload}"


def home_theme() -> None:
    st.markdown(
        """
        <style>
          [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
          [data-testid="stSidebarOpenButton"] { display: none !important; }
          [data-testid="stMainBlockContainer"], .block-container {
            max-width: 1160px;
            padding-top: 1.1rem;
            padding-bottom: 2.2rem;
          }
          [data-testid="stAppViewContainer"] > .main { background: #080d19; }
          .st-key-first_visit_welcome { animation: cl-home-rise 520ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
          [class*="st-key-home_beat_"] {
            position: relative;
            overflow: hidden;
            padding: 1.35rem 1.55rem 1.4rem;
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 24px;
            background:
              radial-gradient(680px 320px at 0% 0%, rgba(139, 92, 246, 0.13), transparent 65%),
              radial-gradient(620px 300px at 100% 100%, rgba(34, 211, 238, 0.075), transparent 68%),
              linear-gradient(155deg, rgba(18, 31, 54, 0.96), rgba(9, 17, 31, 0.98));
            box-shadow: 0 24px 60px rgba(0, 0, 0, 0.24);
            animation: cl-home-rise 420ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
          }
          [class*="st-key-home_beat_"]::before {
            content: "";
            position: absolute;
            left: 0;
            top: 0;
            width: 100%;
            height: 1.5px;
            background: linear-gradient(90deg, rgba(167, 139, 250, 0.85), rgba(34, 211, 238, 0.35), transparent 72%);
          }
          [class*="st-key-home_beat_"] h1 {
            margin: 0.25rem 0 0.7rem;
            color: #f7fbff;
            font-size: clamp(2rem, 3.4vw, 2.9rem);
            line-height: 1.14;
            letter-spacing: -0.035em;
            background: none;
            -webkit-text-fill-color: #f7fbff;
          }
          [class*="st-key-home_beat_"] h2, [class*="st-key-home_beat_"] h3 { color: #f7fbff; }
          [class*="st-key-home_beat_"] p, [class*="st-key-home_beat_"] li { color: #b7c3d8; }
          [class*="st-key-home_beat_"] [data-testid="stCaptionContainer"] { color: #8fa3c0; }
          [class*="st-key-home_beat_"] [data-testid="stMetric"] {
            border-radius: 16px;
            border: 1px solid rgba(148, 163, 184, 0.2);
            background: rgba(8, 13, 25, 0.42);
            padding: 0.8rem 0.9rem;
            animation: cl-home-metric 460ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
          }
          [class*="st-key-home_beat_"] [data-testid="stMetricValue"] { color: #ffffff; }
          [class*="st-key-home_beat_"] [data-testid="stMetricLabel"] { color: #9aa9c2; }
          [class*="st-key-home_beat_"] [data-testid="stMetricDelta"] { color: #8be9fd; }
          [class*="st-key-home_beat_"] [data-testid="stAlert"] {
            border-radius: 14px;
            border: 1px solid rgba(251, 191, 36, 0.23);
            background: rgba(251, 191, 36, 0.06);
          }
          [class*="st-key-home_beat_"] .stButton button,
          .st-key-first_visit_welcome .stButton button {
            border-radius: 999px;
            border: 1px solid rgba(148, 163, 184, 0.32);
            background: rgba(15, 27, 48, 0.9);
            color: #e8eefb;
            min-height: 44px;
            font-weight: 700;
          }
          [class*="st-key-home_beat_"] .stButton button:hover,
          .st-key-first_visit_welcome .stButton button:hover { border-color: #67e8f9; }
          [class*="st-key-home_beat_"] .stButton button:is([kind="primary"], [data-testid="stBaseButton-primary"]),
          .st-key-first_visit_welcome .stButton button:is([kind="primary"], [data-testid="stBaseButton-primary"]) {
            border-color: transparent;
            background: linear-gradient(100deg, #7c5cff, #156d8a);
            color: #ffffff;
            box-shadow: 0 8px 24px rgba(34, 211, 238, 0.16);
          }
          [data-testid="stProgress"] > div > div > div > div {
            background: linear-gradient(90deg, #8b5cf6, #22d3ee);
            transition: width 520ms cubic-bezier(0.2, 0.8, 0.2, 1);
          }
          .cl-home-hero {
            position: relative;
            overflow: hidden;
            padding: clamp(2rem, 5vw, 3.4rem) clamp(1.4rem, 4vw, 3rem);
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 28px;
            background:
              radial-gradient(680px 420px at 8% -10%, rgba(139, 92, 246, 0.26), transparent 65%),
              radial-gradient(620px 380px at 96% 28%, rgba(34, 211, 238, 0.11), transparent 68%),
              linear-gradient(125deg, #090f1e, #121d3a 58%, #0a2937);
            box-shadow: 0 28px 70px rgba(0, 0, 0, 0.3);
          }
          .cl-home-hero::after {
            content: "";
            position: absolute;
            right: -70px;
            top: -90px;
            width: 300px;
            height: 300px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 50%;
          }
          .cl-home-brand { display: flex; align-items: center; gap: 0.65rem; margin-bottom: 1.2rem; color: #e8eefb; font-weight: 800; letter-spacing: -0.02em; }
          .cl-home-mark {
            display: grid; place-items: center; width: 34px; height: 34px; border-radius: 11px;
            color: #07111f; font-size: 0.7rem; font-weight: 900;
            background: linear-gradient(135deg, #c4b5fd, #67e8f9 58%, #86efac);
            box-shadow: 0 8px 24px rgba(34, 211, 238, 0.18);
          }
          .cl-home-brand small { display: block; color: #8fa3c0; font-size: 0.58rem; letter-spacing: 0.12em; font-weight: 600; }
          .cl-home-eyebrow { color: #8be9fd; font-size: 0.72rem; font-weight: 800; letter-spacing: 0.2em; }
          .cl-home-hero h1 {
            margin: 0.6rem 0 0.8rem;
            max-width: 980px;
            color: #f7fbff;
            font-size: clamp(2.5rem, 5.2vw, 4.4rem);
            line-height: 1.06;
            letter-spacing: -0.045em;
            -webkit-text-fill-color: #f7fbff;
            background: none;
          }
          .cl-home-hero h1 em { color: #67e8f9; font-style: normal; }
          .cl-home-lead { max-width: 780px; margin: 0; color: #b7c3d8; font-size: 1.05rem; line-height: 1.65; }
          .cl-home-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            margin-top: 1.1rem;
            padding: 0.35rem 0.7rem;
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 999px;
            color: #b7c3d8;
            font-size: 0.76rem;
          }
          .cl-home-pill::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: #22d3ee; }
          .cl-home-questions {
            display: grid;
            grid-template-columns: 1fr 1fr;
            margin-top: 2rem;
            border-top: 1px solid rgba(148, 163, 184, 0.18);
          }
          .cl-home-question { padding: 1.4rem 1.7rem 0 0; }
          .cl-home-question + .cl-home-question { border-left: 1px solid rgba(148, 163, 184, 0.18); padding-left: 1.7rem; }
          .cl-home-question .qnum { color: #a78bfa; font-size: 0.72rem; font-weight: 900; letter-spacing: 0.14em; }
          .cl-home-question h3 { margin: 0.45rem 0 0.35rem; color: #f7fbff; font-size: 1.55rem; line-height: 1.25; }
          .cl-home-question p { margin: 0; max-width: 430px; color: #9aa9c2; font-size: 0.9rem; line-height: 1.55; }
          .cl-home-question .tag { display: inline-block; margin-top: 0.8rem; color: #67e8f9; font-size: 0.72rem; letter-spacing: 0.05em; }
          .cl-home-footnote { margin-top: 0.8rem; color: #7f8ea8; font-size: 0.74rem; letter-spacing: 0.06em; }
          .cl-beat-kicker { color: #22d3ee; font-size: 0.72rem; font-weight: 800; letter-spacing: 0.14em; text-transform: uppercase; }
          .cl-beat-question { margin: 0.3rem 0 0.55rem; color: #f7fbff; font-size: clamp(1.8rem, 3.3vw, 2.6rem); line-height: 1.16; letter-spacing: -0.03em; }
          .cl-cue {
            display: flex; gap: 0.7rem; align-items: flex-start;
            margin: 0.8rem 0 1.1rem; padding: 0.7rem 0.9rem;
            border: 1px solid rgba(34, 211, 238, 0.22); border-radius: 13px;
            background: rgba(34, 211, 238, 0.055); color: #c7d2e5; font-size: 0.86rem;
          }
          .cl-cue b { flex: none; color: #22d3ee; font-size: 0.7rem; letter-spacing: 0.1em; padding-top: 0.12rem; }
          .cl-takeaway {
            display: flex; gap: 0.75rem; align-items: flex-start;
            margin-top: 1.1rem; padding: 0.85rem 1rem;
            border-left: 2px solid #34d399; border-radius: 0 13px 13px 0;
            background: rgba(52, 211, 153, 0.055); color: #c7d2e5; font-size: 0.9rem;
          }
          .cl-takeaway b { flex: none; color: #34d399; font-size: 0.7rem; letter-spacing: 0.1em; padding-top: 0.12rem; }
          .cl-takeaway strong { color: #fff; }
          .cl-figure { margin: 0.4rem 0 0.7rem; overflow: hidden; border: 1px solid rgba(148, 163, 184, 0.2); border-radius: 18px; background: #08111f; }
          .cl-figure img { display: block; width: 100%; height: auto; }
          .cl-stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 0.55rem; margin: 0.7rem 0; }
          .cl-stat { padding: 0.7rem 0.8rem; border: 1px solid rgba(148, 163, 184, 0.2); border-radius: 13px; background: rgba(8, 13, 25, 0.38); }
          .cl-stat b { display: block; color: #fff; font-size: 1.35rem; line-height: 1; }
          .cl-stat span { display: block; margin-top: 0.3rem; color: #9aa9c2; font-size: 0.68rem; }
          .cl-event-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.55rem; margin: 0.8rem 0; }
          .cl-event { padding: 0.7rem 0.8rem; border: 1px solid rgba(148, 163, 184, 0.2); border-radius: 13px; background: rgba(8, 13, 25, 0.38); }
          .cl-event b { display: block; font-size: 0.68rem; letter-spacing: 0.08em; }
          .cl-event strong { display: block; margin-top: 0.25rem; color: #fff; font-size: 1.45rem; line-height: 1; }
          .cl-event span { display: block; margin-top: 0.3rem; color: #9aa9c2; font-size: 0.68rem; }
          .cl-two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 0.8rem; margin: 0.7rem 0; }
          .cl-pair { padding: 0.8rem 0.9rem; border: 1px solid rgba(148, 163, 184, 0.2); border-radius: 14px; background: rgba(8, 13, 25, 0.38); }
          .cl-pair .pair { display: flex; align-items: center; gap: 0.45rem; flex-wrap: wrap; font-size: 1rem; font-weight: 700; }
          .cl-pair .old { color: #c4b5fd; }
          .cl-pair .new { color: #67e8f9; }
          .cl-pair .arrow { color: #9aa9c2; font-weight: 400; }
          .cl-pair p { margin: 0.35rem 0 0; color: #9aa9c2; font-size: 0.72rem; }
          .cl-bar-list { display: grid; gap: 0.55rem; margin: 0.8rem 0; }
          .cl-bar-row { display: grid; grid-template-columns: minmax(120px, 1.2fr) 2fr 3.5rem; gap: 0.65rem; align-items: center; }
          .cl-bar-label { color: #c7d2e5; font-size: 0.8rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
          .cl-bar-track { height: 9px; border-radius: 99px; background: rgba(148, 163, 184, 0.16); overflow: hidden; }
          .cl-bar-fill { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, #8b5cf6, #22d3ee); }
          .cl-bar-count { color: #fff; font-size: 0.78rem; font-weight: 700; text-align: right; }
          @keyframes cl-home-rise {
            from { opacity: 0; transform: translateY(14px) scale(0.995); filter: blur(3px); }
            to { opacity: 1; transform: translateY(0) scale(1); filter: blur(0); }
          }
          @keyframes cl-home-metric {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: translateY(0); }
          }
          @media (max-width: 760px) {
            .cl-home-questions, .cl-two-col, .cl-event-grid { grid-template-columns: 1fr; }
            .cl-home-question + .cl-home-question { border-left: 0; border-top: 1px solid rgba(148,163,184,0.18); padding-left: 0; padding-top: 1rem; }
            .cl-bar-row { grid-template-columns: minmax(90px, 1fr) 1.5fr 3rem; }
          }
          @media (prefers-reduced-motion: reduce) {
            .st-key-first_visit_welcome, [class*="st-key-home_beat_"],
            [class*="st-key-home_beat_"] [data-testid="stMetric"] { animation: none; }
            [data-testid="stProgress"] > div > div > div > div { transition: none; }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def home_hero(paper_count: int) -> None:
    st.markdown(
        f"""
        <section class="cl-home-hero">
          <div class="cl-home-brand"><span class="cl-home-mark">CL</span><span>Concept Life<small>ACADEMIC CONCEPT LIFECYCLES</small></span></div>
          <div class="cl-home-eyebrow">WHY WE BUILT THIS</div>
          <h1>我们不只想看一个概念。<br><em>我们想看它所在的世界。</em></h1>
          <p class="cl-home-lead">做这个项目时，我们一开始就有两个问题。它们不是主问题和副问题，而是同一张学术地图上的两个尺度。</p>
          <div class="cl-home-pill">同一个研究对象 · 宏观与微观</div>
          <div class="cl-home-questions">
            <div class="cl-home-question">
              <div class="qnum">01 / MACRO</div>
              <h3>研究社区怎么发展？</h3>
              <p>概念不是孤岛。它们结成社区，社区会合并、分裂，也会随时间改变边界。</p>
              <span class="tag">500 nodes · 8 communities · 2010→2020</span>
            </div>
            <div class="cl-home-question">
              <div class="qnum">02 / MICRO</div>
              <h3>一个概念怎么发展？</h3>
              <p>一个概念会出生、爆发、达峰、衰退、复活，也可能被另一个概念替代。</p>
              <span class="tag">birth · burst · peak · decline · replacement</span>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def act_progress(current: int, labels: tuple[str, ...]) -> None:
    items = []
    for index, label in enumerate(labels, start=1):
        active = index == current
        color = "#22d3ee" if active else "#7f8ea8"
        weight = "700" if active else "500"
        dot = "●" if active else "○"
        items.append(
            f'<span style="color:{color};font-weight:{weight};white-space:nowrap;">{dot} {index:02d} {label}</span>'
        )
    st.markdown(
        '<div style="display:flex;flex-wrap:wrap;gap:8px 18px;margin:0 0 10px;'
        'font-size:12px;letter-spacing:0.04em;">' + "".join(items) + "</div>",
        unsafe_allow_html=True,
    )


def beat_header(kicker: str, question: str, cue: str | None = None) -> None:
    html = f'<div class="cl-beat-kicker">{kicker}</div><div class="cl-beat-question">{question}</div>'
    if cue:
        html += f'<div class="cl-cue"><b>看这里</b><span>{cue}</span></div>'
    st.markdown(html, unsafe_allow_html=True)


def takeaway(text: str) -> None:
    st.markdown(f'<div class="cl-takeaway"><b>一句话</b><span>{text}</span></div>', unsafe_allow_html=True)


def figure(name: str, alt: str = "") -> None:
    st.markdown(
        f'<figure class="cl-figure"><img src="{asset_uri(name)}" alt="{alt}"></figure>',
        unsafe_allow_html=True,
    )


def stat_grid(items: list[tuple[str, str]]) -> None:
    cells = "".join(f'<div class="cl-stat"><b>{value}</b><span>{label}</span></div>' for value, label in items)
    st.markdown(f'<div class="cl-stat-grid">{cells}</div>', unsafe_allow_html=True)


def bar_rows(items: list[tuple[str, float, str]]) -> None:
    rows = []
    for label, width, count in items:
        rows.append(
            '<div class="cl-bar-row">'
            f'<span class="cl-bar-label">{label}</span>'
            '<span class="cl-bar-track">'
            f'<i class="cl-bar-fill" style="width:{max(1.0, width):.1f}%"></i>'
            '</span>'
            f'<span class="cl-bar-count">{count}</span>'
            '</div>'
        )
    st.markdown(f'<div class="cl-bar-list">{"".join(rows)}</div>', unsafe_allow_html=True)


def pair_cards(items: list[tuple[str, str, str]]) -> None:
    cards = []
    for old, new, detail in items:
        cards.append(
            '<div class="cl-pair">'
            f'<div class="pair"><span class="old">{old}</span><span class="arrow">→</span><span class="new">{new}</span></div>'
            f'<p>{detail}</p>'
            '</div>'
        )
    st.markdown(f'<div class="cl-two-col">{"".join(cards)}</div>', unsafe_allow_html=True)


def event_cards(items: list[tuple[str, str, str, str]]) -> None:
    cards = []
    for label, year, note, color in items:
        cards.append(
            '<div class="cl-event">'
            f'<b style="color:{color}">{label}</b>'
            f'<strong>{year}</strong>'
            f'<span>{note}</span>'
            '</div>'
        )
    st.markdown(f'<div class="cl-event-grid">{"".join(cards)}</div>', unsafe_allow_html=True)
