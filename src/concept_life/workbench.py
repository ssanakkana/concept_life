"""Resolve workbench questions against the locally available concept views."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path


EVENT_NAMES = {
    "birth": "首次出现",
    "burst": "爆发",
    "peak": "达峰",
    "decline": "衰退",
    "dormancy": "休眠",
    "revival": "复活",
    "death": "消失",
}

EVENT_TERMS = {
    "birth": ("首次出现", "什么时候出现", "何时出现", "起点", "first appeared", "birth"),
    "burst": ("爆发", "暴涨", "火起来", "burst"),
    "peak": ("高峰", "峰值", "顶峰", "达峰", "peak"),
    "decline": ("下降", "衰退", "decline"),
    "dormancy": ("休眠", "dormancy"),
    "revival": ("复活", "复兴", "revival"),
    "death": ("消失", "death"),
}

TOPICS = {
    "time": ("扩展词", "检索", "跨年代", "不同年代", "query expansion"),
    "replacement": ("替代", "取代", "replacement", "replace"),
    "link": ("链路预测", "共现预测", "未来共现", "可能共现", "未来一起", "link prediction"),
    "community": ("邻居", "社区", "一起出现", "一起研究", "常共现", "相关概念", "neighbor", "community"),
    "event": ("关键事件", "事件解释"),
    "timeline": ("时间线", "时间轨迹", "生命周期", "趋势", "怎么变化", "timeline"),
}

TOPIC_LABELS = {
    "timeline": "时间线",
    "event": "关键事件",
    "community": "共现邻居",
    "replacement": "替代候选",
    "time": "年代检索词",
    "link": "共现预测",
}

TOPIC_HELP = {
    "timeline": "看每一年有多少论文提到这个研究主题，以及它占当年论文的比例。",
    "event": "看它最早什么时候出现、什么时候突然受到关注，以及哪年达到最高占比。",
    "community": "共现就是两个概念被标在同一篇论文上。共现较多的概念叫邻居。",
    "replacement": "看研究重点可能从哪个概念转向了哪个概念。候选关系需要进一步核对。",
    "time": "看同一个主题在不同年代可以搭配哪些词来搜论文。",
    "link": "根据过去的论文，估计哪些概念以后可能首次一起出现。",
}

Concept = tuple[str, str]


@dataclass(frozen=True)
class Question:
    concept: Concept
    topic: str
    event: str | None = None
    years: tuple[int, ...] = ()

    @property
    def year(self) -> int | None:
        return self.years[0] if self.years else None


def resolve_question(text: str, options: list[Concept], current: Concept) -> Question:
    """Recognize one explicit concept, or a supported question about the current one."""
    question = text.strip().casefold()
    matches = []
    for option in options:
        name = option[1].casefold()
        match = re.search(rf"(?<![a-z0-9]){re.escape(name)}(?![a-z0-9])", question)
        if match:
            matches.append((match.start(), match.end(), option))
    matches.sort(key=lambda item: (item[0], -item[1]))
    selected = []
    end = -1
    for start, stop, option in matches:
        if start >= end:
            selected.append(option)
            end = stop
    if len(selected) > 1:
        raise ValueError("一次可以查询一个概念。请保留你想先看的概念名。")

    event = next((key for key, terms in EVENT_TERMS.items() if any(term in question for term in terms)), None)
    topic = next((key for key, terms in TOPICS.items() if any(term in question for term in terms)), None)
    if event is not None and topic in (None, "timeline"):
        topic = "event"
    if not selected:
        reference = re.sub(r"(?<![a-z])(?:timeline|burst|peak|birth|neighbor|community|decline|revival|death)(?![a-z])", "", question)
        if topic is None or re.search(r"[a-z]", reference):
            raise ValueError("没有找到可查的概念。试试输入工作台里的完整概念名，例如 Transformer。")
        targeted = re.sub(r"\b(?:19|20)\d{2}\b", "", reference)
        targeted = re.sub(r"[\s\d？?。,.，！!、]", "", targeted)
        for term in ("当前概念", "这个概念", "它", "请问", "为什么", "为何", "哪一年", "什么时候",
                     "何时", "有哪些", "怎么看", "有没有", "一下", "怎么", "什么", "突然", "哪年", "是", "年", "了",
                     "被判为", "被", "用", "的"):
            targeted = targeted.replace(term, "")
        for terms in (*EVENT_TERMS.values(), *TOPICS.values()):
            for term in terms:
                targeted = targeted.replace(term, "")
        if targeted:
            raise ValueError("请在问题里写出工作台中的概念名，或直接问「为什么爆发？」来查看当前概念。")

    if topic is None and selected and question.strip(" ?？。") != selected[0][1].casefold():
        raise ValueError("工作台可以查询时间线、生命周期事件、邻居、替代候选、时间检索和链路预测。")

    years = tuple(dict.fromkeys(map(int, re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", question))))
    if topic == "event" and len(years) > 1:
        raise ValueError("一次可以解释一个年份的事件。请保留你想查看的年份。")
    return Question(selected[0] if selected else current, topic or "timeline", event, years)


def neighbor_papers(
    path: Path, concept_id: str, neighbors: tuple[Concept, ...],
) -> dict[str, list[tuple[int, str]]]:
    """Return recent co-tagged titles, including a literal mention when available."""
    terms = {
        identifier: re.compile(rf"\b{re.escape(name.split(' (', 1)[0])}\b", re.IGNORECASE)
        for identifier, name in neighbors
    }
    results: dict[str, list[tuple[int, str]]] = {identifier: [] for identifier in terms}
    explicit: dict[str, tuple[int, str]] = {}
    with path.open(encoding="utf-8-sig") as source:
        for line in source:
            if not line.strip():
                continue
            paper = json.loads(line)
            tags = {concept["id"] for concept in paper["concepts"]}
            if concept_id not in tags:
                continue
            for identifier in tags.intersection(results):
                result = results[identifier]
                example = (paper["year"], paper["title"])
                if terms[identifier].search(example[1]) and (identifier not in explicit or example > explicit[identifier]):
                    explicit[identifier] = example
                if example not in result:
                    result.append(example)
                    result.sort(reverse=True)
                    del result[2:]
    for identifier, example in explicit.items():
        results[identifier] = [example, *(item for item in results[identifier] if item != example)][:2]
    return results
