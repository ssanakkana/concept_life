"""Native Streamlit guide beats for the B2-inspired homepage."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from concept_life import home_ui
from concept_life.dashboard import (
    concept_events,
    load_clusters,
    load_communities,
    load_community_summary,
    load_evolution_summary,
    load_link_metrics,
    load_link_predictions,
    load_replacements,
)


def _set_step(step: int) -> None:
    st.session_state["guide_step"] = step


def next_button(label: str, step: int) -> None:
    st.button(label, type="primary", on_click=_set_step, args=(step,))


def guide_map() -> None:
    home_ui.beat_header(
        "BEAT 02 · 社区地图",
        "先看整张地图：研究是怎么聚成社区的",
        "先看颜色，不要急着读节点名。同一种颜色，代表这些概念经常出现在同一批论文里。",
    )
    home_ui.figure("map_dark.png", "研究社区地图")
    summary = load_community_summary()
    home_ui.stat_grid(
        [
            (f"{summary['n_nodes_full']:,}", "高频概念"),
            (f"{summary['n_edges_full']:,}", "共现边"),
            (str(summary["n_communities"]), "社区"),
            (f"{summary['modularity']:.3f}", "modularity"),
        ]
    )
    st.caption("地图展示 top 300 节点和每节点最强 6 条边。颜色是 Louvain 社区，不是正式学科分类。")
    home_ui.takeaway("这张图不是“学科树”，而是一张<strong>共现地图</strong>：谁经常和谁一起被研究，谁就离得近。")
    next_button("下一步 · 十年里怎么变", 2)


def guide_change() -> None:
    home_ui.beat_header(
        "BEAT 03 · 十年变化",
        "十年里，社区是变多了，还是合并了？",
        "只看三个年份。社区数在下降，但边数在爆炸。这两件事同时发生，说明地图在变密，而不是研究在消失。",
    )
    snapshots = load_evolution_summary()["snapshots"]
    home_ui.stat_grid(
        [
            (str(snapshots["2010"]["communities"]), f"2010 · {snapshots['2010']['edges']:,} 条边"),
            (str(snapshots["2015"]["communities"]), f"2015 · {snapshots['2015']['edges']:,} 条边"),
            (str(snapshots["2020"]["communities"]), f"2020 · {snapshots['2020']['edges']:,} 条边"),
        ]
    )
    st.write("2010→2015：延续 30、分裂 1、死亡 13、合并 5；2015→2020：延续 14、分裂 2、死亡 5、合并 4。主信号是合并，不是出生。")
    st.caption("固定 top 500 节点宇宙，避免新节点出生把社区数抬高。modularity 从 0.792 降到 0.386。")
    home_ui.takeaway("社区数下降，常常是因为<strong>图变密、社区合并</strong>，不是因为研究变少了。")
    next_button("下一步 · 这张图不能告诉你什么", 3)


def guide_limits() -> None:
    home_ui.beat_header(
        "BEAT 04 · 地图边界",
        "这张图不能告诉你什么？",
        "一张好看的地图最容易被过度解读。先记住三个边界，再进入概念。",
    )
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
    next_button("下一步 · 先挑一个社区", 4)


def guide_community() -> None:
    home_ui.beat_header(
        "BEAT 05 · 选择社区",
        "八个社区里，先挑哪一个？",
        "找到 Pattern recognition 和 Deep learning 所在的一团。它是 Transformer 所在的社区。",
    )
    st.write("社区 1 有 128 个概念，头部是 Pattern recognition、Artificial neural network、Deep learning、Image、CNN。Transformer 也在这个社区里。")
    communities = load_communities()
    top = communities[communities["community"] == 1].nlargest(5, "total_count")
    maximum = float(top["total_count"].max())
    home_ui.bar_rows(
        [
            (row["name"], 100 * row["total_count"] / maximum, f"{int(row['total_count']):,}")
            for _, row in top.iterrows()
        ]
    )
    st.caption("按累计论文数排序。社区是共现图上的群，不是正式学科划分。")
    home_ui.takeaway("社区不是背景。它决定了 Transformer <strong>和谁一起被研究</strong>，也为后面的“替代”提供了上下文。")
    next_button("下一步 · 看它和谁相连", 5)


def guide_neighbors() -> None:
    home_ui.beat_header(
        "BEAT 06 · 局部邻居",
        "Transformer 和谁连在一起？",
        "先看中心节点，再看三条线的粗细。不要比较节点的绝对大小。",
    )
    home_ui.figure("ego_network.svg", "Transformer 2020 年局部共现网络")
    home_ui.stat_grid(
        [
            ("47", "Encoder 共现"),
            ("42", "Language model 共现"),
            ("39", "Machine translation 共现"),
        ]
    )
    st.caption("截至 2020 年的累计共现。图里只保留语义相关的邻居；Voltage 等同名歧义概念没有画进来。")
    home_ui.takeaway("局部邻居回答的是<strong>“它和谁在一起”</strong>；下一拍才回答<strong>“它自己什么时候热”</strong>。")
    next_button("下一步 · 看它的一生", 6)


def guide_timeline(events: pd.DataFrame, name: str = "Transformer") -> None:
    home_ui.beat_header(
        "BEAT 07 · 一条曲线",
        f"{name} 的一生，先看哪三个点？",
        "先找三条竖线：birth、burst、peak。不要从 1995 年开始逐年读。",
    )
    home_ui.figure("transformer_timeline_zoom.svg", "Transformer 2013–2023 年份额曲线")
    rows = load_clusters()
    row = rows[rows["name"] == name]
    peak_share = float(row.iloc[0]["peak_share"]) if not row.empty else 0.04926
    event_rows = concept_events(events, "SkREQTk5R0JF") if name == "Transformer" else pd.DataFrame()
    years = {str(item["type"]): int(item["year"]) for _, item in event_rows.iterrows()} if not event_rows.empty else {}
    home_ui.event_cards(
        [
            ("BIRTH", str(years.get("birth", 2015)), "首次达到最少篇数", "#0ea5e9"),
            ("BURST", str(years.get("burst", 2019)), "份额异常上升", "#f59e0b"),
            ("PEAK", str(years.get("peak", 2022)), f"峰值占比 {peak_share:.2%}", "#ef4444"),
        ]
    )
    home_ui.stat_grid(
        [
            ("969", "论文 · 2015–2023"),
            (f"{peak_share:.2%}", "峰值占比"),
            (str(row.iloc[0]["label"]) if not row.empty else "新兴型", "生命周期类型"),
        ]
    )
    st.caption("折线是占当年论文总数的比例，不是绝对篇数。2015 是语料中的 birth，不是现实世界的发明年。")
    home_ui.takeaway("曲线看的是<strong>份额</strong>，不是绝对篇数。语料每年在变大，只看篇数会把“语料变大”误判成“概念变热”。")
    next_button("下一步 · 看关键年份怎么来", 7)


def guide_rules(config: dict) -> None:
    home_ui.beat_header(
        "BEAT 08 · 关键年份",
        "为什么是 2015、2019、2022？",
        "三个年份不是人工挑的，而是三条规则跑出来的。理解规则，比记住年份重要。",
    )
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
    home_ui.takeaway("事件是<strong>语料里的检测结果</strong>，不是现实世界的编年史。所有年份都要带上“在这批数据中”这个前缀。")
    next_button("下一步 · 看同一个社区的两种命运", 8)


def guide_fates() -> None:
    home_ui.beat_header(
        "BEAT 09 · 两种命运",
        "同一个社区，为什么命运不同？",
        "对比两条曲线的拐点，而不是比总篇数。CNN 的峰值在 2018，Transformer 的峰值在 2022。",
    )
    st.write("Transformer 和 CNN 同属社区 1，但生命周期类型不同：一个是新兴型，一个是爆发后衰退。")
    clusters = load_clusters()
    columns = st.columns(2)
    for column, name in zip(columns, ("Transformer", "Convolutional neural network")):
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
    home_ui.takeaway("同一个社区只能解释“它和谁在一起”，不能解释“它为什么涨”。<strong>命运要看它自己的曲线，以及它和谁发生了替代。</strong>")
    next_button("下一步 · 谁可能替代谁", 9)


def guide_replacements(concept_id: str, name: str) -> None:
    home_ui.beat_header(
        "BEAT 10 · 候选替代",
        "谁可能替代谁？",
        "看箭头两端的份额变化，不要只看相关系数的绝对值。",
    )
    st.write("我们不是用文本判断“替代”，而是看两个概念的份额是否此消彼长，再给出候选。候选不是因果。")
    replacements = load_replacements()
    matches = replacements[(replacements["old_name"] == name) | (replacements["new_name"] == name)]
    examples = matches.head(1)
    if len(examples) < 2:
        extra = replacements[~replacements["rank"].isin(examples["rank"])].head(2 - len(examples))
        examples = pd.concat([examples, extra])
    home_ui.pair_cards(
        [
            (
                row.old_name,
                row.new_name,
                f"{int(row.old_peak_year) if pd.notna(row.old_peak_year) else '—'} 峰值 → {int(row.new_year)} 新概念 · "
                f"共现相关 {row.correlation:.2f} · 支持边 {int(row.support)} 篇 · 焦点转移候选",
            )
            for row in examples.itertuples()
        ]
    )
    st.caption("共现支持、Jaccard、负相关和末期反超共同生成候选。相关为负只说明“此消彼长”，不能说明“谁导致谁”。")
    home_ui.takeaway("“Machine translation → Transformer”是<strong>焦点转移候选</strong>，不是“Transformer 取代了机器翻译”的因果结论。")
    next_button("下一步 · 看预测怎么验证", 10)


def guide_backtest(concept_id: str, name: str) -> None:
    home_ui.beat_header(
        "BEAT 11 · 预测验证",
        "这些预测，怎么证明不是碰运气？",
        "先看随机基线，再看模型比它高多少。单看 0.200 没有意义。",
    )
    st.write("所有预测都按时间切分：只用 T 年以前的数据训练，再用后来已经发生的记录检验。")
    home_ui.stat_grid(
        [
            ("0.200", "trend P@10"),
            ("0.033", "random baseline"),
            ("0.850", "link RA AUC"),
            ("0.60", "replacement P@10"),
        ]
    )
    metrics = load_link_metrics(core=True)
    predictions = load_link_predictions(core=True).sort_values("rank")
    cutoff = int(metrics["latest_window"])
    config = metrics["config"]
    first, last = cutoff + 1, cutoff + int(config["horizon_years"])
    if predictions.empty:
        st.info("当前数据暂无可展示的预测候选。")
        return
    matches = predictions[(predictions["source_id"] == concept_id) | (predictions["target_id"] == concept_id)]
    if matches.empty:
        st.caption(f"{name} 暂无入榜记录。这里换一对有预测记录的概念看看。")
    example = predictions.iloc[0] if matches.empty else matches.iloc[0]
    pair = (str(example["source_name"]), str(example["target_name"]))
    st.subheader(" × ".join("知识图谱" if item == "Knowledge graph" else item for item in pair))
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
    home_ui.takeaway("回测只能说明<strong>“在这批数据、这个窗口里，比随机好”</strong>；它不证明模型理解了学术发展。")
    next_button("下一步 · 自由探索", 11)
