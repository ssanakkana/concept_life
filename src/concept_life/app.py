"""Concept Life Streamlit demo.

Run:
    uv run streamlit run src/concept_life/app.py

The demo is read-only. It loads the standard artifacts from M0-M3 and never
calls an API, so it works offline during the poster session.
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from concept_life.dashboard import (  # noqa: E402
    DATA_DIR,
    LABELS_DIR,
    RUNS_DIR,
    check_artifacts,
    concept_events,
    concept_options,
    event_counts,
    load_clusters,
    load_communities,
    load_community_summary,
    load_early_metrics,
    load_early_predictions,
    load_events,
    load_evolution_events,
    load_evolution_summary,
    load_link_metrics,
    load_link_predictions,
    load_map_edges,
    load_map_nodes,
    load_predictions,
    load_replacements,
    load_review,
    load_rising,
    load_series,
    load_summaries,
    load_time_aware,
    load_time_map,
    review_precision,
    timeline,
)

from concept_life import ui  # noqa: E402
from concept_life.research_map import render_map_html, render_time_map_html  # noqa: E402
from concept_life.workbench import EVENT_NAMES, TOPIC_HELP, TOPIC_LABELS, Question, neighbor_papers, resolve_question  # noqa: E402

st.set_page_config(
    page_title="Concept Life",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def cached_series() -> pd.DataFrame:
    return load_series()


@st.cache_data(show_spinner=False)
def cached_events() -> pd.DataFrame:
    return load_events()


@st.cache_data(show_spinner=False)
def cached_neighbor_papers(concept_id: str, neighbors: tuple[tuple[str, str], ...]):
    return neighbor_papers(DATA_DIR / "papers.jsonl", concept_id, neighbors)


def require_artifacts() -> None:
    missing = check_artifacts()
    if not missing:
        return
    st.error("缺少数据文件，先按顺序跑一遍下面的命令：")
    st.code(
        "\n".join(
            [
                "uv run python scripts/crawl.py --pages 4 --size 100",
                "uv run python scripts/m0_from_cache.py --config configs/m1.json --runs runs/m1",
                "uv run python scripts/data_report.py --papers data/processed/papers.jsonl --config configs/m1.json",
                "uv run python scripts/m2_events.py --config configs/m2.json",
                "uv run python scripts/m3_replacements.py",
                "uv run python scripts/m3_trend.py",
                "uv run python scripts/m5_clusters.py",
                "uv run python scripts/m7_early.py",
                "uv run python scripts/m8_map.py",
                "uv run python scripts/m9_link.py",
                "uv run python scripts/m9_link.py --core --metrics runs/m9/link_metrics_core.json --predictions data/processed/link_predictions_core.csv",
                "uv run python scripts/m10_evolution.py",
                "uv run python scripts/m11_time_search.py",
                "uv run python scripts/m12_time_map.py",
            ]
        ),
        language="bash",
    )
    st.caption("缺失文件：" + "，".join(str(path) for path in missing))
    st.stop()


def page_overview(summaries: dict, events: pd.DataFrame) -> None:
    m1 = summaries["m1"]
    m2 = summaries["m2"]
    replacement = summaries["replacement"]

    ui.hero(
        "AI3602 · CONCEPT LIFECYCLE",
        "Concept Life",
        "学术概念的生命周期：从兴起到替代，再到下一个焦点。",
        [
            f"<strong>{m1['papers']:,}</strong> 篇论文",
            f"<strong>{m1['concepts_unique']:,}</strong> 个概念",
            f"<strong>{m2['events']:,}</strong> 个事件",
            "Acemap · 离线演示",
        ],
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("论文", f"{m1['papers']:,}")
    col2.metric("概念", f"{m1['concepts_unique']:,}")
    col3.metric("生命周期事件", f"{m2['events']:,}")
    col4.metric("替代候选", f"{replacement['pairs']}")

    st.divider()
    left, right = st.columns([2, 1])
    with left:
        st.subheader("逐年论文数")
        histogram = pd.read_csv(
            RUNS_DIR / "m1" / "report" / "year_histogram.csv",
            encoding="utf-8-sig",
        )
        st.bar_chart(histogram.set_index("year"), height=300)
        st.caption("2024 和 2025 索引不完整，分析区间只用到 2023。")
    with right:
        st.subheader("事件分布")
        counts = event_counts(events)
        st.bar_chart(counts.set_index("type"), height=300)

    st.subheader("数据质量")
    coverage = (m1["papers"] - m1["missing_fields"]) / max(1, m1["papers"])
    st.write(f"CS 覆盖率：{coverage:.1%}，{m1['missing_fields']} 篇没有 topics。")
    st.write(f"缺失 DOI：{m1['missing_doi']:,} 篇。")
    st.write(
        f"前窗口 2015-2017：{sum(m1['papers_by_window']['prev'].values()):,} 篇；"
        f"后窗口 2018-2020：{sum(m1['papers_by_window']['curr'].values()):,} 篇。"
    )


def render_concept_timeline(
    frame: pd.DataFrame,
    event_rows: pd.DataFrame,
    event_question: Question | None = None,
    *,
    show_title: bool = True,
) -> None:
    if show_title:
        st.subheader("时间轨迹")
    milestones = event_rows[event_rows["type"].isin(("birth", "burst", "peak"))]
    if not milestones.empty:
        st.markdown("  ·  ".join(f"**{row.year}** {EVENT_NAMES[row.type]}" for row in milestones.itertuples()))
    first_years = frame.loc[frame["count"] > 0, "year"]
    birth_year = int(first_years.min()) if not first_years.empty else None
    view = frame.loc[frame["year"] >= birth_year - 2] if birth_year else frame
    base = alt.Chart(view).encode(
        x=alt.X(
            "year:Q",
            title="年份",
            axis=alt.Axis(format="d", tickCount=8, labelAngle=0),
        )
    )
    area = base.mark_area(color="#8b5cf6", opacity=0.13).encode(
        y=alt.Y(
            "share:Q",
            title="占当年论文比例",
            axis=alt.Axis(format="%"),
        )
    )
    line = base.mark_line(point=True, color="#67e8f9", strokeWidth=2.4).encode(
        y=alt.Y("share:Q"),
        tooltip=[
            alt.Tooltip("year:Q", title="年份"),
            alt.Tooltip("share:Q", title="占比", format=".4%"),
            alt.Tooltip("count:Q", title="论文数"),
        ],
    )
    chart = area + line
    if not event_rows.empty:
        chart_events = event_rows[event_rows["year"].isin(view["year"])].copy()
        chart_events["事件"] = chart_events["type"].map(EVENT_NAMES)
        rules = alt.Chart(chart_events).mark_rule(
            strokeDash=[4, 4], color="#fbbf24", opacity=0.7
        ).encode(
            x=alt.X("year:Q"),
            tooltip=[
                alt.Tooltip("事件:N"),
                alt.Tooltip("year:Q", title="年份"),
                alt.Tooltip("score:Q", title="分数"),
            ],
        )
        chart = chart + rules
        if event_question:
            focus = chart_events
            if event_question.event:
                focus = focus[focus["type"] == event_question.event]
            if event_question.year is not None:
                focus = focus[focus["year"] == event_question.year]
            points = view.merge(focus[["year"]], on="year").drop_duplicates("year")
            if not points.empty:
                chart = chart + alt.Chart(points).mark_point(
                    color="#fbbf24", size=145, filled=True, stroke="#0b1220", strokeWidth=2,
                ).encode(x="year:Q", y="share:Q")
    chart = (
        chart.properties(height=265).configure(background="transparent")
        .configure_axis(
            labelColor="#9aa9c2",
            titleColor="#c7d2e5",
            gridColor="rgba(148,163,184,0.14)",
            domainColor="rgba(148,163,184,0.25)",
        )
        .configure_view(strokeOpacity=0)
    )
    st.altair_chart(chart, width="stretch", theme=None)
    st.caption("占比表示每 100 篇当年论文中，有多少篇标注了这个概念。虚线标记关键年份。")


def explain_workbench_event(
    frame: pd.DataFrame,
    events: pd.DataFrame,
    config: dict,
    question: Question | None,
    *,
    title: str = "解释这张图",
) -> None:
    if events.empty:
        st.info("这份语料暂无该概念的生命周期事件。")
        return

    selected = events
    if question and question.event:
        selected = selected[selected["type"] == question.event]
    if question and question.year is not None:
        selected = selected[selected["year"] == question.year]
    if selected.empty:
        available = "、".join(f"{row.year} 年{EVENT_NAMES[row.type]}" for row in events.itertuples())
        st.info(f"这份语料未检出你问的事件。已检出的事件有 {available}。")
        return

    burst = selected[selected["type"] == "burst"]
    event = (burst.iloc[0] if not burst.empty else selected.iloc[0])
    year, event_type = int(event["year"]), str(event["type"])
    event_name = EVENT_NAMES[event_type]
    annual = frame.set_index("year")
    current = annual.loc[year]
    query_version = st.session_state.get("workbench_query_version", 0)
    with st.expander(title, expanded=bool(question), key=f"workbench_explanation_{query_version}"):
        st.markdown(f"**{year} 年{event_name}**")
        if event_type == "burst" and year - 1 in annual.index:
            previous = annual.loc[year - 1]
            st.write(
                f"{year - 1} 年有 {int(previous['count']):,} 篇论文归到这个概念，"
                f"{year} 年有 {int(current['count']):,} 篇。"
                f"它在当年论文里的占比也从 {previous['share']:.2%} 升到 {current['share']:.2%}，"
                "研究热度明显上升。"
            )
        else:
            st.write(f"这一年有 {int(current['count']):,} 篇论文归到这个概念，占当年论文的 {current['share']:.2%}。")
        if st.toggle("查看判断规则", key="workbench_event_rule"):
            if event_type == "burst":
                evidence = event["evidence"]
                if "z" in evidence:
                    st.write(
                        f"占比比此前 {config['burst_window']} 年均值高出 {evidence['z']:.2f} 个标准差。"
                        f"规则要求至少 {config['burst_z']:g} 个标准差、{config['burst_min_count']} 篇论文，"
                        f"占比较上一年增加至少 {config['burst_min_delta'] * 100:g} 个百分点且相对增长至少 {config['burst_min_rel']:.0%}。"
                    )
                    st.caption("标准差表示过去几年的占比平常波动有多大。")
                else:
                    st.write("事件记录没有保存标准差分数。")
            elif event_type == "birth":
                st.write("首次出现按语料中达到最少标注篇数的最早年份记录。")
            elif event_type == "peak":
                st.write("达峰年份根据分析区间内的论文占比确定。")
            st.json(event["evidence"], expanded=False)
        st.caption("依据为 Acemap 学术索引的年度论文统计，以及项目的事件判断规则。")


GUIDE_LABELS = ("动机", "社区地图", "放大到概念", "概念的一生", "替代与预测", "自由探索")
BEAT_LABELS = (
    "为什么做这个项目",
    "地图怎么读",
    "十年里怎么变",
    "地图的边界",
    "先挑一个社区",
    "Transformer 和谁相连",
    "一条曲线",
    "三个关键年份",
    "同一个社区，两种命运",
    "谁可能替代谁",
    "预测怎么验证",
    "换你来看",
)


def set_guide_step(step: int) -> None:
    st.session_state["guide_step"] = step


def guide_next(label: str, step: int) -> None:
    st.button(label, type="primary", on_click=set_guide_step, args=(step,))


def open_workbench(concept: tuple[str, str] | None, topic: str | None = None) -> None:
    st.session_state["workspace"] = "概念工作台"
    set_guide_step(0)
    st.session_state["workbench_concept"] = concept
    for key in ("workbench_question", "workbench_event_rule", "workbench_pending_topic", "workbench_quick_topic"):
        st.session_state.pop(key, None)
    st.session_state["workbench_query_text"] = ""
    if topic:
        st.session_state["workbench_pending_topic"] = topic


def open_time_map() -> None:
    st.session_state["workspace"] = "研究版图"
    set_guide_step(0)
    st.session_state["landscape_time_map_visit"] = 1 + st.session_state.get("landscape_time_map_visit", 0)


def guide_macro_map() -> None:
    st.title("先看整张地图：研究是怎么聚成社区的")
    st.write("点代表研究主题，线表示两个主题常出现在同一篇论文里，颜色用来区分研究群组。")
    st.write("**切换年份**，看看图上多了多少主题和连线。")
    map_html = render_time_map_html(DATA_DIR / "time_map_snapshots.json", inline_d3=True, preview=True)
    st.iframe(map_html, height=386, tab_index=0, alt="全局研究版图的两个年份对照")
    st.caption(
        "时间地图展示 2010–2020 的累计快照，颜色固定为最后一年的分组，方便对照。"
        "完整 M8 地图的节点宇宙是 500 个高频概念。"
    )
    summary = load_community_summary()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("高频概念", f"{summary['n_nodes_full']:,}")
    c2.metric("共现边", f"{summary['n_edges_full']:,}")
    c3.metric("社区", summary["n_communities"])
    c4.metric("modularity", f"{summary['modularity']:.3f}")
    st.caption("社区是共现图上的群，不是正式学科划分。社区数下降常是图变密、社区合并。")
    with st.container(horizontal=True):
        st.button("打开完整时间地图", on_click=open_time_map)
        guide_next("下一步 · 十年里怎么变", 2)


def guide_map_change() -> None:
    st.title("十年里，社区是变多了，还是合并了？")
    st.write("只看三个年份。社区数在下降，但边数在爆炸。说明地图在变密，而不是研究在消失。")
    snapshots = load_evolution_summary()["snapshots"]
    years = ("2010", "2015", "2020")
    columns = st.columns(3)
    for year, column in zip(years, columns):
        snapshot = snapshots[year]
        column.metric(
            f"{year} 社区",
            snapshot["communities"],
            f"{snapshot['edges']:,} 条边",
            delta_color="off",
        )
        column.caption(f"{snapshot['nodes']} 节点 · modularity {snapshot['modularity']:.3f}")
    st.write("2010→2015：延续 30、分裂 1、死亡 13、合并 5；2015→2020：延续 14、分裂 2、死亡 5、合并 4。主信号是合并，不是出生。")
    st.caption("固定 top 500 节点宇宙，避免新节点出生把社区数抬高。modularity 下降同时受图变密影响。")
    guide_next("下一步 · 这张图不能告诉你什么", 3)


def guide_map_limits() -> None:
    st.title("这张图不能告诉你什么？")
    st.write("一张好看的地图最容易被过度解读。先记住三个边界，再进入概念。")
    columns = st.columns(3)
    cards = (
        ("01 / 裁剪", "地图只画了 top 300", "完整图有 500 个节点、17,661 条边；画面只保留 top 300 节点和每节点最强 6 条边。"),
        ("02 / 枢纽", "betweenness 高 ≠ 跨领域桥梁", "Set、Process、Benchmark 这类泛概念连接很多，但更像“交通枢纽”，不一定是真正的跨领域概念。"),
        ("03 / 描述", "社区不是正式学科", "Louvain 社区是算法在共现图上切出来的群，不是学院、会议或研究领域的官方划分。"),
    )
    for column, (label, title, body) in zip(columns, cards):
        with column:
            st.caption(label)
            st.subheader(title)
            st.write(body)
    st.info("地图适合提出假设，不适合直接下结论。它告诉你“谁和谁常在一起”，不告诉你“为什么”。")
    guide_next("下一步 · 先挑一个社区", 4)


def guide_community() -> None:
    st.title("八个社区里，先挑哪一个？")
    st.write("社区 1 有 128 个概念，头部是 Pattern recognition、Artificial neural network、Deep learning、Image、CNN。Transformer 也在这个社区里。")
    communities = load_communities()
    top = communities[communities["community"] == 1].nlargest(5, "total_count")
    chart = (
        alt.Chart(top)
        .mark_bar(color="#22d3ee", cornerRadiusEnd=4)
        .encode(
            x=alt.X("total_count:Q", title="累计论文数"),
            y=alt.Y("name:N", sort="-x", title=None),
            tooltip=[
                alt.Tooltip("name:N", title="概念"),
                alt.Tooltip("total_count:Q", title="累计论文数"),
            ],
        )
        .properties(height=230)
        .configure(background="transparent")
        .configure_axis(labelColor="#9aa9c2", titleColor="#c7d2e5", gridColor="rgba(148,163,184,0.14)")
        .configure_view(strokeOpacity=0)
    )
    st.altair_chart(chart, width="stretch", theme=None)
    st.caption("按累计论文数排序。社区是共现图上的群，不是正式学科划分。")
    guide_next("下一步 · 看它和谁相连", 5)


def guide_event_rules(config: dict) -> None:
    st.title("为什么是 2015、2019、2022？")
    st.write("三个年份不是人工挑的，而是三条规则跑出来的。理解规则，比记住年份重要。")
    columns = st.columns(3)
    with columns[0]:
        st.caption("BIRTH")
        st.subheader("第一次达到最少篇数")
        st.write("语料中首次达到最少标注篇数的年份，不是现实世界的发明年。")
    with columns[1]:
        st.caption("BURST")
        st.subheader("份额相对前三年异常上升")
        st.write(f"看的是份额的 z-score，不是绝对篇数。规则要求至少 {config['burst_z']:g} 个标准差。")
    with columns[2]:
        st.caption("PEAK")
        st.subheader("分析区间内占比最高")
        st.write("2022 年份额 4.93%。2023 之后数据不完整，所以峰值只到 2023。")
    st.warning("常见误读：birth 不是“Transformer 在 2015 年被发明”。它只是说，在这批 Acemap 语料里，2015 年第一次达到最少标注篇数。")
    st.caption("事件是语料里的检测结果，不是现实世界的编年史。所有年份都要带上“在这批数据中”这个前缀。")
    guide_next("下一步 · 看同一个社区的两种命运", 8)


def guide_fates() -> None:
    st.title("同一个社区，为什么命运不同？")
    st.write("Transformer 和 CNN 同属社区 1，但生命周期类型不同：一个是新兴型，一个是爆发后衰退。")
    clusters = load_clusters()
    names = ("Transformer", "Convolutional neural network")
    columns = st.columns(2)
    for column, name in zip(columns, names):
        rows = clusters[clusters["name"] == name]
        if rows.empty:
            column.info(f"没有找到 {name} 的生命周期记录。")
            continue
        row = rows.iloc[0]
        with column:
            st.subheader(name)
            st.metric("累计论文", f"{int(row['total_count']):,}")
            st.metric("峰值年份", int(row["peak_year"]))
            st.metric("峰值占比", f"{row['peak_share']:.2%}")
            st.caption(f"生命周期类型：{row['label']}")
    st.caption("同一个社区只能解释“它和谁在一起”，不能解释“它为什么涨”。命运要看它自己的曲线，以及它和谁发生了替代。")
    guide_next("下一步 · 谁可能替代谁", 9)


def guide_replacements(concept_id: str, name: str) -> None:
    st.title("谁可能替代谁？")
    st.write("我们不是用文本判断“替代”，而是看两个概念的份额是否此消彼长，再给出候选。候选不是因果。")
    replacements = load_replacements()
    matches = replacements[(replacements["old_name"] == name) | (replacements["new_name"] == name)]
    examples = matches.head(1)
    if len(examples) < 2:
        extra = replacements[~replacements["rank"].isin(examples["rank"])].head(2 - len(examples))
        examples = pd.concat([examples, extra])
    for row in examples.itertuples():
        peak = int(row.old_peak_year) if pd.notna(row.old_peak_year) else "—"
        st.markdown(f"**{row.old_name} → {row.new_name}**")
        st.caption(
            f"{peak} 峰值 → {int(row.new_year)} 新概念 · 共现相关 {row.correlation:.2f} · "
            f"支持边 {int(row.support)} 篇 · 焦点转移候选"
        )
    st.caption("共现支持、Jaccard、负相关和末期反超共同生成候选。相关为负只说明“此消彼长”，不能说明“谁导致谁”。")
    guide_next("下一步 · 看预测怎么验证", 10)


def guide_backtest(concept_id: str, name: str) -> None:
    st.caption("先看随机基线，再看模型比它高多少。单看 0.200 没有意义。")
    guide_link_prediction(concept_id, name)
    guide_next("下一步 · 自由探索", 11)


def guide_explore(selected: tuple[str, str]) -> None:
    st.title("现在，换你来看。")
    st.write("从整张地图开始，或者直接跟一个概念走。两个尺度都保留在完整 demo 里，不是二选一。")
    map_col, concept_col = st.columns(2)
    with map_col:
        st.button("打开研究版图", width="stretch", on_click=open_time_map)
    with concept_col:
        st.button(
            "进入概念工作台", type="primary", width="stretch", on_click=open_workbench, args=(selected, "community"),
            help="从刚才的概念继续探索，还能自由提问。",
        )
    st.caption("5 个工作区 · 100% 离线 · 42,460 篇论文")


def map_neighbors(nodes: pd.DataFrame, edges: pd.DataFrame, concept_id: str) -> pd.DataFrame:
    rows = []
    left = edges[edges["source"] == concept_id]
    right = edges[edges["target"] == concept_id]
    by_id = nodes.set_index("concept_id")
    for edge in pd.concat([left, right]).itertuples():
        other = edge.target if edge.source == concept_id else edge.source
        if other in by_id.index:
            node = by_id.loc[other]
            rows.append((other, node["name"], int(edge.support), int(node["community"])))
    result = pd.DataFrame(rows, columns=["concept_id", "name", "support", "community"])
    return result.sort_values("support", ascending=False).drop_duplicates("name")


def guide_map_snapshots(concept_id: str, topics: dict[str, str]) -> tuple[dict[int, dict[str, int]], int]:
    payload = load_time_map()
    years = sorted(payload["years"])
    snapshots = payload["snapshots"]
    topic_ids = {
        node["id"]: topics[node["name"]]
        for node in snapshots[str(years[-1])]["nodes"]
        if node["name"] in topics
    }
    counts_by_year = {}
    for year in years:
        counts = {}
        for link in snapshots[str(year)]["links"]:
            source, target = link["source"], link["target"]
            if source == concept_id and target in topic_ids:
                counts[topic_ids[target]] = link["support"]
            elif target == concept_id and source in topic_ids:
                counts[topic_ids[source]] = link["support"]
        if counts:
            counts_by_year[year] = counts
    return counts_by_year, payload["config"]["min_support"]


def render_guide_map(name: str, examples: list[tuple[str, int | None]], max_support: int) -> None:
    center_y = (len(examples) - 1) / 2
    edges = pd.DataFrame(examples, columns=["name", "support"]).assign(
        x=0, end_x=1, y=center_y, end_y=range(len(examples)),
    )
    edges = edges.dropna(subset=["support"]).copy()
    edges["label"] = [f"{row.name} · {int(row.support):,} 篇" for row in edges.itertuples()]
    base = alt.Chart(edges)
    x = alt.Scale(domain=[-0.26, 2.48])
    y = alt.Scale(domain=[-0.6, len(examples) - 0.4], reverse=True)
    lines = base.mark_rule(color="#67e8f9", opacity=0.8).encode(
        x=alt.X("x:Q", axis=None, scale=x), x2="end_x:Q", y=alt.Y("y:Q", axis=None, scale=y), y2="end_y:Q",
        strokeWidth=alt.StrokeWidth("support:Q", scale=alt.Scale(domain=[0, max_support], range=[1.5, 5]), legend=None),
    )
    endpoints = base.mark_circle(color="#b3e2f5", size=130, opacity=1).encode(
        x="end_x:Q", y="end_y:Q", tooltip=[alt.Tooltip("name:N", title="研究主题"), alt.Tooltip("support:Q", title="共标篇数")],
    )
    labels = base.mark_text(align="left", dx=12, fontSize=14, color="#e8eefb").encode(
        x="end_x:Q", y="end_y:Q", text="label:N",
    )
    center = alt.Chart(pd.DataFrame([{"x": 0, "y": center_y, "name": name}]))
    main_node = center.mark_circle(color="#fbbf24", size=225, opacity=1).encode(x="x:Q", y="y:Q")
    main_label = center.mark_text(align="left", dx=-13, dy=-23, fontSize=14, fontWeight="bold", color="#e8eefb").encode(
        x="x:Q", y="y:Q", text="name:N",
    )
    description = f"{name} 的连线。" + "，".join(edges["label"])
    chart = (lines + endpoints + labels + main_node + main_label).properties(height=156, description=description)
    st.altair_chart(chart.configure(background="transparent").configure_view(strokeOpacity=0), width="stretch", theme=None)


def guide_research_map(concept_id: str, name: str) -> None:
    st.title(f"{name} 和谁一起出现？")
    if name == "Transformer":
        st.caption("Transformer 是一种常用于处理文字和图像的 AI 模型结构。")
    st.write("每个点是一个研究主题。如果足够多篇论文同时标了两个主题，我们就用一条线把它们连起来。")
    topics = {"Machine translation": "机器翻译", "Encoder": "编码器", "Language model": "语言模型"}
    if name == "Transformer":
        snapshots, min_support = guide_map_snapshots(concept_id, topics)
        if len(snapshots) > 1:
            first, last = next(iter(snapshots)), next(reversed(snapshots))
            max_support = max(max(counts.values()) for counts in snapshots.values())
            with st.container(key="guide_map_panel", border=True):
                year = st.segmented_control(
                    "切换年份", [first, last], default=first, required=True,
                    format_func=lambda year: f"{year} 年", key="guide_map_year",
                )
                counts = snapshots[year]
                render_guide_map(name, [(topic, counts.get(topic)) for topic in topics.values()], max_support)
                if year == first:
                    st.write(f"试试点「{last} 年」，看看哪些连线发生了变化。")
                else:
                    added = [
                        f"**{topic}**（{count:,} 篇）"
                        for topic, count in counts.items()
                        if topic not in snapshots[first]
                    ]
                    if added:
                        st.write(f"到 **{last} 年**，{name} 又和{'、'.join(added)}连在一起。")
                    else:
                        st.write(f"看看截至 **{last} 年**，每条线上的篇数有什么变化。")
                st.caption("这里只看三个与文字处理相关的主题。篇数是截至所选年份的累计值，篇数越多，线越粗。")
                with st.expander("这些线是怎么算出来的？"):
                    st.write(f"我们数的是同时带有两个主题标签的论文。累计至少有 **{min_support} 篇**，版图才画这条线。")
                    st.caption("论文标签来自 Acemap 学术索引。连线表示两个主题在这批论文中一起出现。")
            return

    examples = map_neighbors(load_map_nodes(), load_map_edges(), concept_id).head(3)
    if examples.empty:
        st.info("这份研究版图暂无此概念的局部连线。")
        return
    labels = [(topics.get(row.name, row.name), row.support) for row in examples.itertuples()]
    render_guide_map(name, labels, int(examples["support"].max()))
    st.caption("图中挑了几个邻居做示例。线越粗，同时标了这两个主题的论文越多。")
    if (DATA_DIR / "papers.jsonl").exists():
        with st.expander("共现篇数是怎么来的？"):
            first = examples.iloc[0]
            st.write(f"研究版图记录了 {int(first['support']):,} 篇同时带有 {name} 和 {first['name']} 标签的论文。")
            titles = cached_neighbor_papers(concept_id, ((first["concept_id"], first["name"]),))
            for year, title in titles[first["concept_id"]]:
                st.text(f"{year} · {title}")


def guide_link_prediction(concept_id: str, name: str) -> None:
    st.title("能预测哪些概念会一起出现？")
    metrics = load_link_metrics(core=True)
    predictions = load_link_predictions(core=True).sort_values("rank")
    cutoff = int(metrics["latest_window"])
    config = metrics["config"]
    first, last = cutoff + 1, cutoff + int(config["horizon_years"])
    st.write(f"把时间拨回 {cutoff} 年底。模型根据当时的论文共现图，给 {first}–{last} 年可能新增的概念组合排个序。")
    if predictions.empty:
        st.info("当前数据暂无可展示的预测候选。")
        return
    matches = predictions[(predictions["source_id"] == concept_id) | (predictions["target_id"] == concept_id)]
    if matches.empty:
        st.caption(f"{name} 暂无入榜记录。这里换一对有预测记录的概念看看。")
    example = predictions.iloc[0] if matches.empty else matches.iloc[0]
    pair = (str(example["source_name"]), str(example["target_name"]))
    st.subheader(" × ".join("知识图谱" if item == "Knowledge graph" else item for item in pair))
    if "Knowledge graph" in pair:
        st.caption("知识图谱把事物和它们之间的关系组织成网络。")
    st.caption(f"在一组计算机科学核心概念中，这一对排第 {int(example['rank'])}。")
    st.caption("回测就是只用过去的数据做预测，再用后来已经发生的记录检验。")
    with st.expander("揭晓后来发生了什么", key="guide_link_reveal"):
        support = int(example["future_support"])
        threshold = int(config["min_support_future"])
        flags = predictions["is_new_edge"].astype(str).str.lower().eq("true")
        passed = str(example["is_new_edge"]).lower() == "true"
        st.write(f"到了 {first}–{last} 年，样本里有 **{support} 篇**论文同时带有这两个标签。")
        st.caption(f"回测要求形成一条达到 {threshold} 篇门槛的新连接。这一对{'命中' if passed else '未命中'}。")
        st.caption(f"同一窗口中，排名靠前的 {len(predictions)} 对里有 {int(flags.sum())} 对命中。")


def page_welcome(series: pd.DataFrame, events: pd.DataFrame, event_config: dict, paper_count: int) -> None:
    ui.first_visit_theme()
    step = st.session_state.get("guide_step", 0)
    if step == 0:
        with st.container(key="first_visit_welcome"):
            st.markdown('<div class="cl-eyebrow">WHY WE BUILT THIS</div>', unsafe_allow_html=True)
            st.markdown(
                "<h1>我们不只想看一个概念。<br>我们想看它所在的世界。</h1>",
                unsafe_allow_html=True,
            )
            st.write("做这个项目时，我们一开始就有两个问题。它们不是主问题和副问题，而是同一张学术地图上的两个尺度。")
            st.caption("同一个研究对象 · 宏观与微观")
            macro, micro = st.columns(2)
            with macro:
                st.markdown("**01 / MACRO**")
                st.subheader("研究社区怎么发展？")
                st.write("概念不是孤岛。它们结成社区，社区会合并、分裂，也会随时间改变边界。")
                st.caption("500 nodes · 8 communities · 2010→2020")
            with micro:
                st.markdown("**02 / MICRO**")
                st.subheader("一个概念怎么发展？")
                st.write("一个概念会出生、爆发、达峰、衰退、复活，也可能被另一个概念替代。")
                st.caption("birth · burst · peak · decline · replacement")
            st.divider()
            st.button("从整张地图开始", type="primary", on_click=set_guide_step, args=(1,))
            st.button("直接进入概念工作台", on_click=open_workbench, args=(None,))
            st.caption(f"12 拍导览 · 基于 {paper_count:,} 篇论文")
        return

    options = concept_options(series, limit=300)
    with st.container(key=f"first_visit_step_{step}"):
        act = 1 if step <= 3 else 2 if step <= 5 else 3 if step <= 8 else 4 if step <= 10 else 5
        ui.guide_progress(act + 1, GUIDE_LABELS)
        st.progress((step + 1) / 12, text=f"第 {step + 1} / 12 拍 · {BEAT_LABELS[step]}")
        st.button("返回首页" if step == 1 else "上一步", on_click=set_guide_step, args=(step - 1,))
        if step >= 5 and not options:
            st.info("当前数据还没有可展示的概念。")
            return
        selected = next((option for option in options if option[1] == "Transformer"), options[0]) if options else None
        if step == 1:
            guide_macro_map()
            return
        if step == 2:
            guide_map_change()
            return
        if step == 3:
            guide_map_limits()
            return
        if step == 4:
            guide_community()
            return
        if selected is None:
            st.info("当前数据还没有可展示的概念。")
            return
        concept_id, name = selected
        if step == 5:
            st.caption("地图很大，但故事可以从一个点开始。Transformer 落在 AI/ML 社区里。")
            guide_research_map(concept_id, name)
            guide_next("下一步 · 看它的一生", 6)
            return
        if step == 6:
            guide_timeline(series, events, event_config, selected)
            return
        if step == 7:
            guide_event_rules(event_config)
            return
        if step == 8:
            guide_fates()
            return
        if step == 9:
            guide_replacements(concept_id, name)
            return
        if step == 10:
            guide_backtest(concept_id, name)
            return
        guide_explore(selected)


def guide_timeline(series: pd.DataFrame, events: pd.DataFrame, config: dict, selected: tuple[str, str]) -> None:
    concept_id, name = selected
    frame = timeline(series, concept_id)
    event_rows = concept_events(events, concept_id)
    burst = event_rows[event_rows["type"] == "burst"]
    highlight = Question(selected, "event", "burst") if not burst.empty else None
    st.title(f"{name} 是什么时候受到关注的？")
    if name == "Transformer":
        st.caption("Transformer 是一种常用于处理文字和图像的 AI 模型结构。图里的数据按论文标签统计。")
    if not burst.empty:
        year = int(burst.iloc[0]["year"])
        counts = frame.set_index("year")["count"]
        if year - 1 in counts.index:
            st.write(
                f"在这批数据中，归到 {name} 的论文从 {year - 1} 年的 "
                f"**{int(counts.loc[year - 1]):,} 篇**增至 {year} 年的 **{int(counts.loc[year]):,} 篇**。"
                f"{year} 年的论文占比也明显上升，所以图上标了「爆发」。"
            )
    render_concept_timeline(frame, event_rows, highlight, show_title=False)
    st.caption("首次出现是我们在数据里最早检测到这个概念的年份。爆发是占比突然升高。达峰是占比达到最高点。")
    with st.container(key="guide_timeline_actions"):
        explanation, next_step = st.columns([3, 2], vertical_alignment="top")
        with explanation:
            if not event_rows.empty:
                title = "为什么判成爆发？" if highlight else "怎么看关键年份？"
                explain_workbench_event(frame, event_rows, config, None, title=title)
        with next_step:
            with st.container(horizontal=True, horizontal_alignment="right"):
                st.button("下一步 · 看关键年份怎么来", type="primary", on_click=set_guide_step, args=(7,))


def queue_workbench_topic() -> None:
    topic = st.session_state["workbench_quick_topic"]
    if topic:
        st.session_state["workbench_pending_topic"] = topic
        st.session_state["workbench_query_text"] = ""
        st.session_state["workbench_quick_topic"] = None


def page_workbench(series: pd.DataFrame, events: pd.DataFrame, event_config: dict) -> None:
    """One concept, all lenses: timeline, type, community, replacement, forecast."""
    st.title("概念工作台")

    options = concept_options(series, limit=300)
    if not options:
        st.warning("没有概念数据。")
        return
    names = [name for _, name in options]
    default_index = names.index("Transformer") if "Transformer" in names else 0
    current = st.session_state.get("workbench_concept") or options[default_index]
    concept_field = st.container()
    quick_field = st.container()
    with st.form("workbench_question_form", border=False):
        query_field, submit_field = st.columns([4, 1], vertical_alignment="bottom")
        with query_field:
            query = st.text_input(
                "也可以输入问题",
                placeholder="例如 Transformer 什么时候达峰？",
                key="workbench_query_text",
                max_chars=200,
            )
        with submit_field:
            submitted = st.form_submit_button("查看证据", type="primary", width="stretch")
    st.caption("一次查一个概念。可以写「概念名 + 想看的内容 + 年份」，也可以直接点击上方的选项。")
    topic = st.session_state.pop("workbench_pending_topic", None)
    new_question = Question(current, topic) if topic else None
    if submitted and new_question is None:
        try:
            if not query.strip():
                raise ValueError("请输入一个问题，或点上方的「时间线」「关键事件」等选项。")
            new_question = resolve_question(query, options, current)
        except ValueError as exc:
            st.warning(str(exc))
            st.caption(f"可以点「关键事件」，或试问「{current[1]} 什么时候达峰？」。")
    if new_question:
        st.session_state.pop("workbench_event_rule", None)
        st.session_state["workbench_concept"] = new_question.concept
        st.session_state["workbench_question"] = new_question
        st.session_state["workbench_query_version"] = 1 + st.session_state.get("workbench_query_version", 0)
    if "workbench_concept" not in st.session_state:
        st.session_state["workbench_concept"] = options[default_index]
    with concept_field:
        selected = st.selectbox(
            "先选一个概念",
            options,
            index=None,
            format_func=lambda item: item[1],
            key="workbench_concept",
        )
    if selected is None:
        st.info("选一个概念就可以查看时间线和相关证据。")
        return
    concept_id, name = selected
    with quick_field:
        st.pills(
            f"关于 {name}，你想看什么？",
            list(TOPIC_LABELS),
            format_func=TOPIC_LABELS.__getitem__,
            key="workbench_quick_topic",
            on_change=queue_workbench_topic,
        )
        with st.expander("术语说明"):
            for topic, description in TOPIC_HELP.items():
                st.markdown(f"**{TOPIC_LABELS[topic]}** · {description}")
    request = st.session_state.get("workbench_question")
    if request and request.concept != selected:
        st.session_state.pop("workbench_question", None)
        st.session_state.pop("workbench_event_rule", None)
        request = None
    if request:
        st.caption(f"当前结果 · {name} · {TOPIC_LABELS[request.topic]}")
        st.caption(TOPIC_HELP[request.topic])
    frame = timeline(series, concept_id)
    event_rows = concept_events(events, concept_id)

    clusters = load_clusters()
    cluster_rows = clusters[clusters["concept_id"] == concept_id]
    cluster = cluster_rows.iloc[0] if not cluster_rows.empty else None

    early = load_early_predictions()
    early_rows = early[early["concept_id"] == concept_id]
    early_row = early_rows.iloc[0] if not early_rows.empty else None

    rising = load_rising()
    rising_rows = rising[rising["concept_id"] == concept_id]
    rising_row = rising_rows.iloc[0] if not rising_rows.empty else None

    replacements = load_replacements()
    replacement_rows = replacements[
        (replacements["old_id"] == concept_id)
        | (replacements["new_id"] == concept_id)
    ]

    communities = load_communities()
    community_rows = communities[communities["concept_id"] == concept_id]
    community_row = community_rows.iloc[0] if not community_rows.empty else None

    map_nodes = load_map_nodes()
    map_rows = map_nodes[map_nodes["concept_id"] == concept_id]
    map_row = map_rows.iloc[0] if not map_rows.empty else None

    map_edges = load_map_edges()
    neighbors = map_neighbors(map_nodes, map_edges, concept_id)

    community_summary = load_community_summary()
    community_info = None
    if community_row is not None:
        community_id = int(community_row["community"])
        community_info = next(
            (
                item
                for item in community_summary["communities"]
                if int(item["community"]) == community_id
            ),
            None,
        )

    time_aware = load_time_aware()
    time_entry = time_aware["queries"].get(name.lower())

    link_predictions = load_link_predictions(core=False)
    link_rows = link_predictions[
        (link_predictions["source_id"] == concept_id)
        | (link_predictions["target_id"] == concept_id)
    ]

    total = int(frame["count"].sum())
    peak = frame.loc[frame["share"].idxmax()]
    label = str(cluster["label"]) if cluster is not None else "未聚类"
    community_id = int(community_row["community"]) if community_row is not None else None

    peak_year = int(peak["year"])
    peak_share = float(peak["share"])

    event_question = request if request and request.topic == "event" else None
    requested_tab = {
        "replacement": "替代与上升",
        "community": "社区与邻居",
        "time": "时间感知扩展",
        "link": "链路预测",
    }.get(request.topic if request else "")

    left, right = st.columns([2.25, 1])
    with left:
        render_concept_timeline(frame, event_rows, event_question)

    with right:
        st.subheader(name)
        st.caption(f"累计 {total:,} 篇 · {label} · {peak_year} 年最高占比 {peak_share:.2%}")
        if requested_tab:
            st.markdown(f"**{requested_tab}**")
            if request.topic == "community":
                if neighbors.empty:
                    st.info("研究地图暂无直接邻居记录。")
                else:
                    top_neighbors = list(neighbors.head(3).itertuples())
                    st.write("研究地图中的原始标签共现")
                    for row in top_neighbors:
                        st.markdown(f"- {row.name} · {row.support:,} 篇")
                    st.caption("共现按 Acemap 标签统计，词义可用论文标题核对。")
                    if name.casefold() == "transformer" and any(row.name == "Voltage" for row in top_neighbors):
                        st.caption("Transformer 与 Voltage 共标的部分论文讨论的是视觉模型。Voltage 标签需结合论文核对。")
                    if (DATA_DIR / "papers.jsonl").exists():
                        with st.expander("查看共现论文示例"):
                            targets = tuple((row.concept_id, row.name) for row in top_neighbors)
                            examples = cached_neighbor_papers(concept_id, targets)
                            for row in top_neighbors:
                                st.markdown(f"**{row.name}**")
                                for year, title in examples[row.concept_id]:
                                    st.text(f"{year} · {title}")
                                if not examples[row.concept_id]:
                                    st.caption("暂无可展示的标题。")
            elif request.topic == "replacement":
                if replacement_rows.empty:
                    st.info("前 20 条替代候选中暂无相关记录。")
                else:
                    for row in replacement_rows.head(3).itertuples():
                        st.markdown(f"- {row.old_name} → {row.new_name}")
                    st.caption("依据为候选替代排序。下方提供相似度及年份。")
            elif request.topic == "time":
                if time_entry is None:
                    st.info("该概念暂无预计算的时间检索结果。")
                else:
                    st.caption("下方已打开时间感知扩展，可对比不同年代的检索词。")
            elif link_rows.empty:
                st.info("2020 窗口的前列链路预测暂无该概念。")
            else:
                st.caption("下方已打开链路预测，包含候选关系、预测分数和未来支持度。")
        explain_workbench_event(frame, event_rows, event_config, event_question)
        if event_rows.empty:
            st.caption("生命周期记录待补充。")
        else:
            with st.expander("全部事件证据"):
                st.json(event_rows.to_dict(orient="records"))
        if early_row is not None:
            with st.expander("早期预测"):
                st.write(f"模型使用概念首次出现后的前三年数据，预测为「{early_row['predicted_label']}」。")
                st.caption(f"模型输出分数 {float(early_row['confidence']):.2f}。")

    st.divider()
    tab_repl, tab_community, tab_time, tab_link = st.tabs(
        ["替代与上升", "社区与邻居", "时间感知扩展", "链路预测"],
        default=requested_tab,
        key=f"workbench_views_{st.session_state.get('workbench_query_version', 0)}",
    )

    with tab_repl:
        if replacement_rows.empty:
            st.info("没有进入 top 20 的候选替代关系。")
        else:
            display = replacement_rows[
                [
                    "rank",
                    "old_name",
                    "new_name",
                    "old_peak_year",
                    "new_year",
                    "jaccard",
                    "correlation",
                    "score",
                ]
            ].copy()
            display["角色"] = display.apply(
                lambda row: "旧概念" if row["old_name"] == name else "新概念", axis=1
            )
            st.dataframe(
                display,
                hide_index=True,
                width="stretch",
                column_config={
                    "jaccard": st.column_config.NumberColumn(format="%.3f"),
                    "correlation": st.column_config.NumberColumn(format="%.3f"),
                    "score": st.column_config.NumberColumn(format="%.3f"),
                },
            )
            st.caption("候选替代对来自共现、相关性和 overtake 规则，需要人工复核。")
        if rising_row is not None:
            st.subheader("上升榜位置")
            a, b, c = st.columns(3)
            a.metric("上升榜排名", int(rising_row["rank"]))
            b.metric("share 增量", f"{float(rising_row['delta_share']):+.4f}")
            growth = rising_row["growth"]
            growth_text = (
                "new"
                if pd.isna(growth) or str(growth).lower() == "new"
                else f"{float(growth):.2f}"
            )
            c.metric("增长率", growth_text)
        else:
            st.caption("这个概念不在当前 top 上升榜里。")

    with tab_community:
        if community_row is None:
            st.info("这个概念不在 top 500 研究地图里。")
        else:
            st.subheader("地图位置")
            map_points = map_nodes.copy()
            map_points["selected"] = map_points["concept_id"] == concept_id
            mini_map = (
                alt.Chart(map_points)
                .mark_circle(stroke="#e8eefb", strokeWidth=0.35)
                .encode(
                    x=alt.X("x:Q", axis=None),
                    y=alt.Y("y:Q", axis=None),
                    color=alt.Color(
                        "community:N", scale=alt.Scale(scheme="tableau10"), legend=None
                    ),
                    size=alt.condition(
                        alt.datum.selected, alt.value(260), alt.value(20)
                    ),
                    opacity=alt.condition(
                        alt.datum.selected, alt.value(1.0), alt.value(0.35)
                    ),
                    tooltip=["name", "community"],
                )
                .configure(background="transparent")
                .configure_view(strokeOpacity=0)
            )
            st.altair_chart(mini_map, width="stretch", theme=None)
            a, b, c = st.columns(3)
            a.metric("社区", int(community_row["community"]))
            b.metric("地图度数", int(community_row["degree"]))
            c.metric("betweenness", f"{float(community_row['betweenness']):.4f}")
            if community_info:
                st.subheader("同社区代表概念")
                st.write("、".join(community_info["top_concepts"]))
            if not neighbors.empty:
                st.subheader("地图内直接邻居")
                st.dataframe(neighbors.drop(columns="concept_id").head(12), hide_index=True, width="stretch")
            else:
                st.info("地图内没有保留它的直接边，可能被 top-6 剪枝掉了。")

    with tab_time:
        if time_entry is None:
            st.info("这个概念不在 16 个时间感知检索 demo 查询里。")
        else:
            years = [int(year) for year in time_aware["years"]]
            requested_years = request.years if request and request.topic == "time" else ()
            display_years = [year for year in (requested_years or (years[0], years[-1])) if year in years]
            missing = [str(year) for year in requested_years if year not in years]
            if missing:
                st.info(f"暂无 {'、'.join(missing)} 年的预计算结果。可查询 {'、'.join(map(str, years))} 年。")
            if display_years:
                for year, column in zip(display_years, st.columns(len(display_years))):
                    with column:
                        st.subheader(f"{year} 扩展")
                        terms = time_entry["years"].get(str(year), {}).get("neighbors", [])
                        if terms:
                            st.dataframe(pd.DataFrame(terms)[["name", "support", "pmi"]], hide_index=True, width="stretch")
                        else:
                            st.info("该年没有达到支持度阈值的邻居。")

    with tab_link:
        if link_rows.empty:
            st.info("这个概念不在 2020 窗口的 top 链路预测里。")
        else:
            display = link_rows[
                ["rank", "source_name", "target_name", "score", "future_support"]
            ].copy()
            st.dataframe(
                display,
                hide_index=True,
                width="stretch",
                column_config={
                    "score": st.column_config.NumberColumn(format="%.3f"),
                    "future_support": st.column_config.NumberColumn(format="%d"),
                },
            )
            st.caption("链路预测是 T+1 到 T+2 的新共现边候选，分数来自 2020 图。")


def page_timeline(series: pd.DataFrame, events: pd.DataFrame) -> None:
    st.title("概念时间线")
    st.caption("折线是概念在当年论文中的占比，虚线是生命周期事件。")

    options = concept_options(series, limit=300)
    if not options:
        st.warning("没有概念数据。")
        return
    names = [name for _, name in options]
    default_index = names.index("Transformer") if "Transformer" in names else 0
    selected = st.selectbox(
        "选择一个概念",
        options,
        index=default_index,
        format_func=lambda item: item[1],
    )
    concept_id, _name = selected
    frame = timeline(series, concept_id)
    concept_event_rows = concept_events(events, concept_id)

    total = int(frame["count"].sum())
    if total == 0:
        st.info("这个概念在 1995-2023 没有论文。")
        return
    peak = frame.loc[frame["share"].idxmax()]
    col1, col2, col3 = st.columns(3)
    col1.metric("累计论文", f"{total:,}")
    col2.metric("峰值年份", int(peak["year"]))
    col3.metric("峰值占比", f"{peak['share']:.2%}")

    base = alt.Chart(frame).encode(x=alt.X("year:Q", title="年份"))
    line = base.mark_line(point=True, color="#2c5a86").encode(
        y=alt.Y("share:Q", title="占当年论文比例", axis=alt.Axis(format="%")),
        tooltip=[
            alt.Tooltip("year:Q", title="年份"),
            alt.Tooltip("share:Q", title="占比", format=".4%"),
            alt.Tooltip("count:Q", title="论文数"),
        ],
    )
    chart = line
    if not concept_event_rows.empty:
        rules = alt.Chart(concept_event_rows).mark_rule(
            strokeDash=[4, 4], color="#b58a45", opacity=0.65
        ).encode(
            x=alt.X("year:Q"),
            tooltip=[
                alt.Tooltip("type:N", title="事件"),
                alt.Tooltip("year:Q", title="年份"),
                alt.Tooltip("score:Q", title="分数"),
            ],
        )
        chart = line + rules
    st.altair_chart(chart, width="stretch")

    if concept_event_rows.empty:
        st.info("没有生命周期事件。可能总论文数少于 20，或峰值论文数少于 5。")
        return
    st.subheader("事件表")
    st.dataframe(
        concept_event_rows[["type", "year", "score"]],
        hide_index=True,
        width="stretch",
    )
    with st.expander("事件证据"):
        st.json(concept_event_rows.to_dict(orient="records"))


def page_lifecycle(*, show_header: bool = True) -> None:
    if show_header:
        st.title("生命周期类型")
        st.caption(
            "按曲线形状聚类，不是按论文数或年份。K-means + silhouette，k=5。"
        )
    clusters = load_clusters()

    counts = (
        clusters["label"]
        .value_counts()
        .rename_axis("label")
        .reset_index(name="concepts")
    )
    left, right = st.columns([1, 2])
    with left:
        st.subheader("五类概念")
        st.bar_chart(counts.set_index("label"), height=280)
    with right:
        st.subheader("形状分布")
        scatter = alt.Chart(clusters).mark_circle(opacity=0.55).encode(
            x=alt.X(
                "peak_position:Q",
                title="峰值位置（0=早期，1=晚期）",
                scale=alt.Scale(domain=[0, 1]),
            ),
            y=alt.Y(
                "decline_speed:Q",
                title="峰值到末期的下降幅度",
                scale=alt.Scale(domain=[0, 1]),
            ),
            color=alt.Color("label:N", title="类型"),
            size=alt.Size(
                "total_count:Q",
                title="累计论文",
                scale=alt.Scale(type="sqrt", range=[10, 350]),
            ),
            tooltip=[
                "name",
                "label",
                "total_count",
                "peak_year",
                "span",
                "decline_speed",
            ],
        )
        st.altair_chart(scatter, width="stretch")

    st.divider()
    labels = sorted(clusters["label"].unique())
    selected = st.selectbox("看一个类型", labels)
    subset = clusters[clusters["label"] == selected].sort_values(
        "total_count", ascending=False
    )
    st.write(f"{selected}：{len(subset)} 个概念")
    st.dataframe(
        subset[
            [
                "name",
                "total_count",
                "first_year",
                "peak_year",
                "span",
                "decline_speed",
                "recent_to_peak",
            ]
        ].head(30),
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "类型名是描述性的，不是金标。复活型样本只有 37 个，且复活事件本身有噪声。"
    )


def page_map(*, show_header: bool = True) -> None:
    if show_header:
        st.title("研究地图")
        st.caption(
            "节点是概念，颜色是 Louvain 社区，边是共现。悬停查看主要连线，点击聚焦。"
        )
    summary = load_community_summary()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("图节点", f"{summary['n_nodes_full']:,}")
    col2.metric("图边", f"{summary['n_edges_full']:,}")
    col3.metric("社区", summary["n_communities"])
    col4.metric("modularity", f"{summary['modularity']:.3f}")

    map_html = render_map_html(
        DATA_DIR / "research_map_nodes.csv",
        DATA_DIR / "research_map_edges.csv",
        summary,
        inline_d3=True,
    )
    st.iframe(map_html, height=660, tab_index=0, alt="交互式研究地图")
    st.caption(
        f"地图包含 {summary['map']['nodes']} 个节点和 {summary['map']['edges']} 条共现关系。"
        "betweenness 高的概念很多是“Set”“Process”“Benchmark”这类泛概念，"
        "这是概念标签噪声，不是真正的跨领域桥梁。"
    )

    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("社区")
        community_frame = pd.DataFrame(summary["communities"])
        community_frame["top_concepts"] = community_frame["top_concepts"].apply(
            lambda values: "、".join(values)
        )
        st.dataframe(community_frame, hide_index=True, width="stretch")
    with right:
        st.subheader("桥接概念")
        bridge_frame = pd.DataFrame(summary["top_bridges"])[
            ["name", "community", "betweenness", "total_count"]
        ]
        st.dataframe(
            bridge_frame,
            hide_index=True,
            width="stretch",
            column_config={
                "betweenness": st.column_config.NumberColumn(format="%.4f"),
            },
        )
        st.caption("按 betweenness 排序。泛概念占比较高，见 P-052。")


def page_time_map(*, show_header: bool = True) -> None:
    if show_header:
        st.title("时间地图")
        st.caption(
            "把 2010 到 2020 的逐年累计快照放在同一张固定布局的地图上。"
            "颜色按 2020 社区固定，拖动年份可以看到早期的小社区怎样逐步并进最终社区。"
        )
    payload = load_time_map()
    years = payload["years"]
    snapshots = payload["snapshots"]
    anchor_years = [years[0], years[len(years) // 2], years[-1]]
    st.caption("拖动地图上的年份滑块，看研究概念和连线怎样逐年增加。")
    columns = st.columns(len(anchor_years))
    for column, year in zip(columns, anchor_years):
        stats = snapshots[str(year)]["stats"]
        column.metric(str(year), f"{stats['nodes']} 节点")
        column.caption(
            f"{stats['edges']:,} 条边 · {stats['communities']} 个社区 · "
            f"模块度 {stats['modularity']:.3f}"
        )
    st.caption(f"时间地图内共 {len(years)} 个累计快照：{years[0]} 到 {years[-1]} 每年一档。")

    map_html = render_time_map_html(
        DATA_DIR / "time_map_snapshots.json",
        inline_d3=True,
    )
    st.iframe(map_html, height=680, tab_index=0, alt="带时间滑块的研究地图")
    st.caption(
        "三个快照都是累计窗口（≤2010、≤2015、≤2020），布局固定为 M8 的 2020 地图坐标。"
        "节点大小是截至该年的论文数，边是截至该年的共现。"
        "每年的社区数由该年子图重新跑 Louvain 得到，不能用编号跨年追踪；"
        "颜色只是 2020 社区的固定标签，方便看成员合并，不代表当年社区编号。"
    )


def page_early(*, show_header: bool = True) -> None:
    if show_header:
        st.title("早期预测")
        st.caption(
            "只用出生后前三年的信号，预测 M5 的五类生命周期。"
            "特征是早期的，标签是全生命周期的；这是一个预测任务，不是聚类描述。"
        )
    metrics = load_early_metrics()
    labels = metrics["labels"]
    random_cv = metrics["random_cv"]
    temporal = metrics["temporal"]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("同分布 accuracy", f"{random_cv['accuracy_mean']:.3f}")
    col2.metric("同分布 macro-F1", f"{random_cv['macro_f1_mean']:.3f}")
    col3.metric("按出生年份 accuracy", f"{temporal['accuracy']:.3f}")
    col4.metric("按出生年份 macro-F1", f"{temporal['macro_f1']:.3f}")

    comparison = pd.DataFrame(
        [
            {
                "评估": "同分布 5 折",
                "模型 accuracy": random_cv["accuracy_mean"],
                "多数类 accuracy": random_cv["majority_accuracy_mean"],
                "模型 macro-F1": random_cv["macro_f1_mean"],
            },
            {
                "评估": "按出生年份",
                "模型 accuracy": temporal["accuracy"],
                "多数类 accuracy": temporal["majority_accuracy"],
                "模型 macro-F1": temporal["macro_f1"],
            },
        ]
    )
    st.dataframe(comparison, hide_index=True, width="stretch")
    st.caption(
        f"时间切分：训练出生 ≤2012，{temporal['train_n']} 个概念；"
        f"测试 2013-2018，{temporal['test_n']} 个概念。"
    )

    split = st.radio(
        "混淆矩阵", ["按出生年份", "同分布 5 折"], horizontal=True
    )
    matrix = (
        temporal["confusion"] if split == "按出生年份" else random_cv["confusion"]
    )
    frame = pd.DataFrame(matrix, index=labels, columns=labels)
    frame = frame.reset_index().melt(id_vars="index")
    frame.columns = ["true", "predicted", "count"]
    cells = alt.Chart(frame).mark_rect().encode(
        x=alt.X("predicted:N", sort=labels, title="预测"),
        y=alt.Y("true:N", sort=labels, title="真实"),
        color=alt.Color(
            "count:Q", scale=alt.Scale(scheme="blues"), title="数量"
        ),
        tooltip=["true", "predicted", "count"],
    )
    text = alt.Chart(frame).mark_text(baseline="middle").encode(
        x=alt.X("predicted:N", sort=labels),
        y=alt.Y("true:N", sort=labels),
        text="count:Q",
        color=alt.value("black"),
    )
    st.altair_chart(cells + text, width="stretch")

    st.subheader("按类指标（按出生年份）")
    per_class = pd.DataFrame(
        [{"label": label, **values} for label, values in temporal["per_class"].items()]
    )
    st.dataframe(per_class, hide_index=True, width="stretch")

    st.subheader("测试集里的例子")
    predictions = load_early_predictions()
    wrong_only = st.checkbox("只看预测错的")
    if wrong_only:
        predictions = predictions[
            predictions["correct"].astype(str).str.lower() == "false"
        ]
    st.dataframe(
        predictions[
            [
                "name",
                "birth_year",
                "true_label",
                "predicted_label",
                "confidence",
                "correct",
            ]
        ].head(30),
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "测试集类别分布严重偏向昙花一现和新兴型，macro-F1 比 accuracy 更能反映真实情况；"
        "复活型测试样本只有 4 个，按类指标不稳定。类型标签来自 M5 聚类，是描述性的，不是现实命运。"
    )


def page_review(series: pd.DataFrame, *, show_header: bool = True) -> None:
    if show_header:
        st.title("替代复核")
        st.caption(
            "算法只生成候选，是否真的替代由人判断。标注结果写回 "
            "data/labels/replacement_review.csv。"
        )
    review = load_review()
    if review.empty:
        st.info("没有候选。先跑 scripts/m3_replacements.py。")
        return

    ranks = [int(value) for value in review["rank"]]
    if "review_rank" not in st.session_state or st.session_state.review_rank not in ranks:
        st.session_state.review_rank = ranks[0]

    def previous_pair() -> None:
        index = ranks.index(int(st.session_state.review_rank))
        st.session_state.review_rank = ranks[max(0, index - 1)]

    def next_pair() -> None:
        index = ranks.index(int(st.session_state.review_rank))
        st.session_state.review_rank = ranks[min(len(ranks) - 1, index + 1)]

    col1, col2, _ = st.columns([1, 1, 4])
    col1.button("上一对", on_click=previous_pair)
    col2.button("下一对", on_click=next_pair)

    rank = st.selectbox("选择候选", ranks, key="review_rank")
    row = review[review["rank"] == rank].iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("旧概念峰值", int(row["old_peak_year"]))
    col2.metric("新概念上升年", int(row["new_year"]))
    col3.metric("Jaccard", f"{row['jaccard']:.3f}")
    col4.metric("相关系数", f"{row['correlation']:.3f}")
    st.markdown(f"**{row['old_name']} → {row['new_name']}**")

    old = timeline(series, row["old_id"])
    old["concept"] = row["old_name"]
    new = timeline(series, row["new_id"])
    new["concept"] = row["new_name"]
    combined = pd.concat(
        [old[["year", "share", "concept"]], new[["year", "share", "concept"]]]
    )
    chart = alt.Chart(combined).mark_line(point=True).encode(
        x=alt.X("year:Q", title="年份"),
        y=alt.Y("share:Q", title="占当年论文比例", axis=alt.Axis(format="%")),
        color=alt.Color("concept:N", title="概念"),
        tooltip=[
            alt.Tooltip("concept:N", title="概念"),
            alt.Tooltip("year:Q", title="年份"),
            alt.Tooltip("share:Q", title="占比", format=".4%"),
        ],
    )
    st.altair_chart(chart, width="stretch")

    label_key = f"review_label_{rank}"
    notes_key = f"review_notes_{rank}"
    if label_key not in st.session_state:
        current = row["valid_1_0"]
        st.session_state[label_key] = (
            -1 if current is None or pd.isna(current) else int(current)
        )
    if notes_key not in st.session_state:
        st.session_state[notes_key] = str(row["notes"])

    choice = st.radio(
        "这是替代吗？",
        options=[1, 0, -1],
        format_func=lambda value: {1: "是", 0: "否", -1: "不确定"}[value],
        key=label_key,
        horizontal=True,
    )
    st.text_area("备注", key=notes_key)

    if st.button("保存这一对", type="primary"):
        value = st.session_state[label_key]
        review.loc[review["rank"] == rank, "valid_1_0"] = (
            "" if value == -1 else value
        )
        review.loc[review["rank"] == rank, "notes"] = st.session_state[notes_key]
        labels_path = LABELS_DIR / "replacement_review.csv"
        labels_path.parent.mkdir(parents=True, exist_ok=True)
        review.to_csv(labels_path, index=False, encoding="utf-8-sig")
        st.success("已保存")
        st.rerun()

    st.divider()
    labeled = int(review["valid_1_0"].notna().sum())
    st.subheader("标注进度与指标")
    st.write(f"已标注 {labeled}/{len(review)}")
    for k in (10, 20):
        metrics = review_precision(review, k)
        if metrics["precision"] is None:
            st.write(f"precision@{k}：还没有标注")
        else:
            st.write(
                f"precision@{k}：{metrics['precision']:.2f}，"
                f"已标注 {metrics['labeled']}/{metrics['total']}"
            )
    st.caption("未标注或“不确定”不计入 precision 分母。建议把 top-10 全部标完再看指标。")

    st.subheader("全部候选")
    st.dataframe(
        review[
            [
                "rank",
                "old_name",
                "new_name",
                "jaccard",
                "correlation",
                "valid_1_0",
                "notes",
            ]
        ],
        hide_index=True,
        width="stretch",
    )


def page_rising(*, show_header: bool = True) -> None:
    if show_header:
        st.title("上升与替代")
    st.subheader("上升概念")
    st.caption("按前后窗口的 share 差值排序，见 configs/m1.json 的窗口。")
    rising = load_rising().head(30)
    st.dataframe(
        rising[["rank", "name", "delta_share", "growth", "curr_count"]],
        hide_index=True,
        width="stretch",
        column_config={
            "delta_share": st.column_config.NumberColumn(format="%.4f"),
            "growth": st.column_config.NumberColumn(format="%.2f"),
        },
    )

    st.divider()
    st.subheader("候选替代")
    st.warning(
        "这些是候选对，不是自动替代结论。共现相似度偏向互补概念，"
        "RNN→Transformer 这种真替代会被漏掉，需要人工复核。"
    )
    replacements = load_replacements().head(20)
    st.dataframe(
        replacements[
            [
                "rank",
                "old_name",
                "new_name",
                "old_peak_year",
                "new_year",
                "jaccard",
                "correlation",
                "score",
            ]
        ],
        hide_index=True,
        width="stretch",
    )
    review_path = RUNS_DIR / "m3" / "replacement_review.csv"
    if review_path.exists():
        st.subheader("人工复核表")
        st.dataframe(
            pd.read_csv(review_path, encoding="utf-8-sig"),
            hide_index=True,
            width="stretch",
        )


def page_trend(summaries: dict, *, show_header: bool = True) -> None:
    if show_header:
        st.title("趋势回测")
        st.caption(
            "给定 T 年特征，预测 T+1 到 T+2 的相对份额增长 top-k。"
            "每个窗口只用 T 年以前的共现图，避免未来泄漏。"
        )
    metrics = summaries["m3"]
    rows = []
    for method in ["model", "frequency", "growth", "random"]:
        row = {"method": method}
        row.update(metrics["mean"][method])
        rows.append(row)
    st.subheader("三窗口平均指标")
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption("窗口 2016、2018、2020；leave-one-window-out；标签是相对增长，未来份额至少 0.5%。")

    st.divider()
    st.subheader("2020 窗口的预测")
    predictions = load_predictions()
    st.dataframe(
        predictions,
        hide_index=True,
        width="stretch",
        column_config={
            "score": st.column_config.NumberColumn(format="%.3f"),
            "actual_future_growth": st.column_config.NumberColumn(format="%.3f"),
        },
    )
    st.caption("actual_future_growth 为 -1 表示未来份额低于 0.5%，不在标签里。")


def page_time_search(*, show_header: bool = True) -> None:
    if show_header:
        st.title("时间感知检索")
        st.caption(
            "同一个查询，在不同年代的 10 年窗口里用共现图做查询扩展。"
            "空列表表示这个概念当年还没有达到支持度阈值的邻居。"
        )
    data = load_time_aware()
    queries = data["queries"]
    query = st.selectbox("查询概念", list(queries))
    entry = queries[query]
    if entry["concept_id"] is None:
        st.warning("这个概念不在 level ≥2 的图谱里，无法扩展。")
        return

    years = [str(year) for year in data["years"]]
    left, right = st.columns(2)
    with left:
        year_a = st.selectbox("基准年", years, index=0)
    with right:
        year_b = st.selectbox("对比年", years, index=len(years) - 1)

    neighbors_a = entry["years"].get(year_a, {}).get("neighbors", [])
    neighbors_b = entry["years"].get(year_b, {}).get("neighbors", [])

    left, right = st.columns(2)
    with left:
        st.subheader(f"{year_a} 扩展")
        if neighbors_a:
            st.dataframe(
                pd.DataFrame(neighbors_a)[["name", "support", "pmi"]],
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("这一年没有达到支持度阈值的邻居。")
    with right:
        st.subheader(f"{year_b} 扩展")
        if neighbors_b:
            st.dataframe(
                pd.DataFrame(neighbors_b)[["name", "support", "pmi"]],
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("这一年没有达到支持度阈值的邻居。")

    ids_a = {row["id"] for row in neighbors_a}
    ids_b = {row["id"] for row in neighbors_b}
    changes = []
    for row in neighbors_a:
        changes.append(
            {
                "name": row["name"],
                "status": "共同" if row["id"] in ids_b else "消失",
                "pmi_基准": row["pmi"],
                "pmi_对比": next(
                    (item["pmi"] for item in neighbors_b if item["id"] == row["id"]),
                    None,
                ),
            }
        )
    for row in neighbors_b:
        if row["id"] not in ids_a:
            changes.append(
                {
                    "name": row["name"],
                    "status": "新增",
                    "pmi_基准": None,
                    "pmi_对比": row["pmi"],
                }
            )
    st.subheader("变化")
    st.dataframe(pd.DataFrame(changes), hide_index=True, width="stretch")
    st.caption(
        f"窗口 {data['window_years']} 年；PMI 排序。"
        "这是检索前的查询扩展，不是最终论文排序；没有调用 Acemap。"
        "level 0/1 的泛概念（如 Machine learning、Database）不在图谱里，所以查询用具体概念。"
    )


def page_evolution(*, show_header: bool = True) -> None:
    if show_header:
        st.title("社区演化")
        st.caption(
            "2010、2015、2020 三个累计快照，Louvain 社区按成员 Jaccard 匹配。"
            "节点宇宙固定为全语料 top 500，所以出生会低估；主信号是社区合并。"
        )
    summary = load_evolution_summary()
    events = load_evolution_events()
    snapshots = summary["snapshots"]

    columns = st.columns(3)
    for column, year in zip(columns, ["2010", "2015", "2020"]):
        data = snapshots[year]
        column.metric(
            f"{year} 社区", data["communities"],
            f"modularity {data['modularity']:.2f}",
        )

    frame = pd.DataFrame(
        [
            {
                "year": int(year),
                "communities": data["communities"],
                "modularity": data["modularity"],
            }
            for year, data in snapshots.items()
        ]
    )
    left, right = st.columns(2)
    with left:
        st.subheader("社区数量")
        st.bar_chart(frame.set_index("year")["communities"], height=240)
    with right:
        st.subheader("modularity")
        st.line_chart(frame.set_index("year")["modularity"], height=240)

    st.divider()
    transition = st.selectbox("看一个过渡", list(summary["transitions"]))
    transition_data = summary["transitions"][transition]
    st.write(
        f"前一快照 {transition_data['previous_communities']} 个社区，"
        f"后一快照 {transition_data['current_communities']} 个；"
        f"重叠对 {transition_data['overlapping_pairs']} 个。"
    )
    transition_events = events[events["transition"] == transition]
    counts = (
        transition_events.groupby(["side", "event"])
        .size()
        .reset_index(name="count")
    )
    st.bar_chart(
        counts.pivot(index="event", columns="side", values="count").fillna(0),
        height=240,
    )

    selected = st.multiselect(
        "事件类型",
        sorted(transition_events["event"].unique()),
        default=[value for value in ["merge", "split"] if value in set(transition_events["event"])],
    )
    table = transition_events[transition_events["event"].isin(selected)]
    st.dataframe(
        table[
            [
                "side",
                "community",
                "event",
                "matched",
                "max_jaccard",
                "size",
                "top_concepts",
            ]
        ],
        hide_index=True,
        width="stretch",
    )

    st.subheader("每个快照的 top 社区")
    for year, data in snapshots.items():
        with st.expander(f"{year} · {data['communities']} 个社区"):
            table_frame = pd.DataFrame(data["top_communities"])
            table_frame["top_concepts"] = table_frame["top_concepts"].apply(
                lambda values: "、".join(values)
            )
            st.dataframe(table_frame, hide_index=True, width="stretch")
    st.caption(
        "“合并”表示两个早期社区的成员大部分进入同一个后期社区，"
        "不是研究领域正式合并。社区编号每个快照独立，匹配靠 Jaccard。"
    )


def page_link(*, show_header: bool = True) -> None:
    if show_header:
        st.title("链路预测")
        st.caption(
            "用 T 年以前的共现图，预测 T+1 到 T+2 年新出现的概念连接。"
            "负样本按 1:10 采样，指标是 2016、2018、2020 三个窗口的平均。"
        )
    scope = st.radio(
        "候选范围", ["全部 500 概念", "核心 CS 概念"], horizontal=True
    )
    core = scope == "核心 CS 概念"
    metrics = load_link_metrics(core)
    predictions = load_link_predictions(core)
    mean = metrics["mean"]
    best = metrics["best_predictor"]

    col1, col2, col3 = st.columns(3)
    col1.metric("最佳预测器", best)
    col2.metric("平均 AUC", f"{mean[best]['auc']:.3f}")
    col3.metric("平均 precision@20", f"{mean[best]['precision@20']:.3f}")

    rows = []
    for name, values in sorted(mean.items(), key=lambda item: -item[1]["auc"]):
        rows.append({"predictor": name, **values})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption(
        "AUC 越接近 0.5 越接近随机；AP 对 1:10 的不平衡更敏感。"
    )

    st.divider()
    st.subheader(f"{metrics['latest_window']} 窗口的 top 预测")
    st.dataframe(
        predictions[
            [
                "rank",
                "source_name",
                "target_name",
                "score",
                "is_new_edge",
                "future_support",
            ]
        ],
        hide_index=True,
        width="stretch",
        column_config={
            "score": st.column_config.NumberColumn(format="%.4f"),
        },
    )
    st.caption(
        "is_new_edge 表示这对概念在 2021-2022 真的成为共现边。"
        "全部 500 概念的指标更高，但 top 边常被泛概念标签占据；核心 CS 子集更可读，指标更低。"
    )

    with st.expander("每个窗口的 AUC / AP"):
        window_rows = []
        for year, row in metrics["windows"].items():
            for name, values in row["predictors"].items():
                window_rows.append(
                    {
                        "window": year,
                        "predictor": name,
                        "auc": values["auc"],
                        "ap": values["ap"],
                        "precision@20": values["precision@20"],
                    }
                )
        st.dataframe(
            pd.DataFrame(window_rows), hide_index=True, width="stretch"
        )


def page_data() -> None:
    st.title("数据与方法")
    st.markdown(
        """
### 数据

- 来源：Acemap work search API，170 个查询，每个查询 4 页，每页 100 条。
- 规模：67,896 条原始记录，去重和 CS 过滤后 42,460 篇论文、10,957 个概念。
- 年份：1990 到 2025。2024 和 2025 索引不完整，生命周期分析只用 1995 到 2023。
- 概念：Acemap concept id 为主键，display name 只做展示。

### 方法

1. 逐年统计每个概念的论文数和占当年论文总数的比例。
2. 用 share 的 z-score、峰值、衰退和 gap 规则检测生命周期事件。
3. 用共现 Jaccard、负相关和末期反超生成候选替代对。
4. 用相对增长标签、时间感知共现图和逻辑回归做趋势回测。

### 已知限制

- 概念标签有噪声，`Pattern recognition (psychology)`、`Image (mathematics)` 这类标签会进入结果。
- 死亡只表示在语料中连续两年没有活跃论文，本次只有 3 个死亡事件。
- 替代检测是候选生成，不是自动替代，需要 citation 或文本信号。
- 趋势预测的 precision@10 是 0.200，高于基线但远不到可靠预测。
- 2024 和 2025 不能用来判断死亡或趋势。
        """
    )
    st.caption("详细文档见 README.md、docs/PLAN.md、docs/PITFALLS.md 和 docs/DECISIONS.md。")


def page_landscape() -> None:
    ui.hero(
        "RESEARCH ATLAS",
        "研究版图",
        "先看整张地图，再沿时间看社区怎么长出来；单页保留地图、时间地图、生命周期类型和社区演化四个视角。",
        ["Louvain 社区", "2010–2020 快照", "逐年时间地图", "桥接概念"],
    )
    time_map_visit = st.session_state.get("landscape_time_map_visit", 0)
    tabs = st.tabs(
        ["研究地图", "时间地图", "生命周期类型", "社区演化", "时间感知检索"],
        default="时间地图" if time_map_visit else "研究地图",
        key=f"landscape_views_{time_map_visit}",
    )
    with tabs[0]:
        page_map(show_header=False)
    with tabs[1]:
        page_time_map(show_header=False)
    with tabs[2]:
        page_lifecycle(show_header=False)
    with tabs[3]:
        page_evolution(show_header=False)
    with tabs[4]:
        page_time_search(show_header=False)


def page_forecast(series: pd.DataFrame, summaries: dict) -> None:
    ui.hero(
        "FORECAST & VALIDATION",
        "预测与验证",
        "把上升榜、替代候选、早期分类、趋势回测和链路预测放在同一条验证链里；先看信号，再看指标，最后回到人工复核。",
        ["上升概念", "替代候选", "早期预测", "趋势回测", "链路预测"],
    )
    tabs = st.tabs(["上升与替代", "早期预测", "替代复核", "趋势回测", "链路预测"])
    with tabs[0]:
        page_rising(show_header=False)
    with tabs[1]:
        page_early(show_header=False)
    with tabs[2]:
        page_review(series, show_header=False)
    with tabs[3]:
        page_trend(summaries, show_header=False)
    with tabs[4]:
        page_link(show_header=False)


def main() -> None:
    ui.inject_theme()
    require_artifacts()
    summaries = load_summaries()
    series = cached_series()
    events = cached_events()

    ui.sidebar_brand()
    page = st.sidebar.radio(
        "工作区",
        [
            "首页",
            "总览",
            "概念工作台",
            "研究版图",
            "预测与验证",
            "数据与方法",
        ],
        key="workspace",
    )
    st.sidebar.divider()
    st.sidebar.caption(f"论文 {summaries['m1']['papers']:,} 篇")
    st.sidebar.caption(f"概念 {summaries['m1']['concepts_unique']:,} 个")
    st.sidebar.caption("分析区间 1995-2023")
    st.sidebar.caption("数据只读，不调用 API")

    if page == "首页":
        page_welcome(series, events, summaries["m2"]["config"], summaries["m1"]["papers"])
    elif page == "总览":
        page_overview(summaries, events)
    elif page == "概念工作台":
        page_workbench(series, events, summaries["m2"]["config"])
    elif page == "研究版图":
        page_landscape()
    elif page == "预测与验证":
        page_forecast(series, summaries)
    else:
        page_data()


if __name__ == "__main__":
    main()
