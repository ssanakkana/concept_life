#!/usr/bin/env python3
"""Build a scale-up query set by adding CS subfield terms to the base queries.

The output keeps the three existing categories and adds an ``expansion``
category. Terms are matched case-insensitively so the same query is not sent
twice under different spellings.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPANSION = [
    # AI / ML
    "quantum computing", "edge computing", "digital twin", "autonomous driving",
    "multi-agent reinforcement learning", "vision transformer",
    "retrieval-augmented generation", "quantization",
    "explainable artificial intelligence", "fairness", "time series analysis",
    "anomaly detection", "domain adaptation", "continual learning",
    "multi-modal learning", "vision-language model", "generative model",
    "variational autoencoder", "representation learning", "long-tail learning",
    "adversarial robustness", "uncertainty estimation", "interpretability",
    "meta learning", "few-shot learning", "zero-shot learning", "transfer learning",
    "multi-task learning", "active learning", "semi-supervised learning",
    "imitation learning", "offline reinforcement learning", "multi-armed bandit",
    "bayesian optimization", "gaussian process", "causal inference",
    "causal discovery", "counterfactual reasoning", "neural architecture search",
    "knowledge distillation", "model compression", "pruning", "neural network quantization",
    "distributed training", "model serving", "inference optimization",
    "large language model", "prompt engineering", "retrieval augmented generation",
    "chain of thought", "instruction tuning", "reinforcement learning from human feedback",
    # Vision / graphics
    "computer graphics", "virtual reality", "augmented reality", "image segmentation",
    "face recognition", "pose estimation", "point cloud", "SLAM", "LiDAR",
    "medical image analysis", "image captioning", "visual question answering",
    "text-to-image", "video generation", "neural rendering", "NeRF",
    "gaussian splatting", "3D reconstruction", "computational photography",
    "object tracking", "action recognition", "optical flow", "depth estimation",
    "scene understanding", "video understanding", "graphics rendering",
    # NLP / IR
    "question answering", "dialogue system", "sentiment analysis", "topic model",
    "word embedding", "summarization", "named entity recognition",
    "relation extraction", "event extraction", "coreference resolution",
    "speech recognition", "speech synthesis", "information extraction",
    "information retrieval", "search engine", "recommender system",
    "web mining", "text classification", "language generation",
    # Software / PL
    "software testing", "program synthesis", "formal verification",
    "formal methods", "static analysis", "fuzzing", "debugging",
    "code generation", "code summarization", "refactoring", "repository mining",
    "continuous integration", "devops", "program analysis", "model checking",
    "type system", "compiler optimization", "garbage collection",
    "programming language theory", "software architecture",
    # Systems / architecture
    "kubernetes", "serverless computing", "RDMA", "persistent memory", "CXL",
    "storage system", "file system", "high performance computing", "FPGA",
    "RISC-V", "hardware accelerator", "virtualization", "trusted execution environment",
    "cloud storage", "cloud native", "container", "microservice", "hypervisor",
    "operating system", "scheduling", "memory management", "concurrency",
    "distributed system", "fault tolerance", "load balancing", "resource allocation",
    "energy efficiency", "data center network", "performance modeling",
    "computer architecture", "GPU computing", "ASIC", "cache", "memory hierarchy",
    "interconnection network", "chip design", "electronic design automation",
    "low power design", "fault injection",
    # Security / privacy
    "side channel attack", "intrusion detection", "malware detection",
    "post-quantum cryptography", "homomorphic encryption", "secure multi-party computation",
    "differential privacy", "zero-knowledge proof", "blockchain security",
    "IoT security", "smart contract", "blockchain", "distributed ledger",
    "privacy preserving", "adversarial attack", "software vulnerability",
    # Data / DB
    "query optimization", "distributed database", "NoSQL", "key-value store",
    "transaction processing", "OLAP", "data warehouse", "data lake",
    "data cleaning", "data integration", "graph mining", "community detection",
    "link prediction", "knowledge graph embedding", "graph database",
    "stream processing", "approximate query processing", "data provenance",
    # Networks / mobile
    "internet of things", "cyber-physical system", "software-defined networking",
    "wireless network", "sensor network", "mobile computing", "edge intelligence",
    "network function virtualization", "content delivery network", "5G",
    "6G", "network measurement", "peer-to-peer network", "smart grid", "UAV",
    # HCI / society
    "human-computer interaction", "human-robot interaction", "accessibility",
    "crowdsourcing", "social computing", "computer-supported cooperative work",
    "user interface", "gamification",
    # Theory / algorithms
    "SAT solver", "SMT solver", "approximation algorithm", "randomized algorithm",
    "online algorithm", "streaming algorithm", "quantum algorithm",
    "quantum error correction", "quantum machine learning", "graph algorithm",
    "integer programming", "convex optimization", "stochastic optimization",
    "distributed optimization", "computational geometry", "complexity theory",
    # Robotics / planning
    "robot planning", "multi-agent system", "knowledge representation",
    "ontology", "semantic web", "automated planning", "reinforcement learning",
]


def flatten(groups: dict[str, list[str]]) -> list[str]:
    return [term for terms in groups.values() for term in terms]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base", type=Path, default=ROOT / "configs" / "queries.json"
    )
    parser.add_argument(
        "--out", type=Path, default=ROOT / "configs" / "queries_scale.json"
    )
    args = parser.parse_args()

    base = json.loads(args.base.read_text(encoding="utf-8"))
    seen = {term.casefold() for term in flatten(base)}
    expansion: list[str] = []
    for term in EXPANSION:
        key = term.casefold()
        if key in seen:
            continue
        seen.add(key)
        expansion.append(term)

    output = {**base, "expansion": expansion}
    args.out.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"base: {sum(len(v) for v in base.values())}")
    print(f"expansion: {len(expansion)}")
    print(f"total: {sum(len(v) for v in output.values())}")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
