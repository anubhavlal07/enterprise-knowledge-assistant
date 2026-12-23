"""Run the golden-set evaluation through the RAG pipeline and write a report.

Usage:
    python -m eval.run_eval

Produces eval/results/report.md and eval/results/report.json with per-question
and aggregate retrieval + answer-quality metrics.
"""
from __future__ import annotations

import json
import logging
from datetime import date
from pathlib import Path
from statistics import mean

from eval.metrics import (
    AnswerJudge,
    hit_at_k,
    mrr,
    recall_at_k,
    refusal_correct,
)
from src.config import ROOT_DIR, get_settings
from src.ingestion.pipeline import list_indexed_documents
from src.rag_pipeline import get_pipeline

logging.basicConfig(level=logging.WARNING)

GOLDEN = ROOT_DIR / "eval" / "golden_set.jsonl"
RESULTS_DIR = ROOT_DIR / "eval" / "results"


def _load_golden() -> list[dict]:
    items = []
    for line in GOLDEN.read_text(encoding="utf-8").splitlines():
        if line.strip():
            items.append(json.loads(line))
    return items


def main() -> None:
    pipeline = get_pipeline()
    if not pipeline.is_ready():
        print("Index is empty. Run `python -m scripts.ingest` first.")
        return

    judge = AnswerJudge()
    items = _load_golden()
    rows: list[dict] = []

    for item in items:
        # Each eval question is independent -> no conversation memory.
        result = pipeline.answer(item["question"], session_id="eval", use_memory=False)
        retrieved_docs = [c.source for c in result.retrieved]
        context = "\n\n".join(c.text for c in result.retrieved)
        answer = result.answer.answer

        retrieved_pages = [f"{c.source}#p{c.page}" for c in result.retrieved]
        row = {
            "question": item["question"],
            "type": item.get("type", "factual"),
            "answer": answer,
            "confidence": result.answer.confidence,
            "retrieved_pages": retrieved_pages,
        }

        expected_pages = item.get("expected_pages", [])
        if expected_pages:
            row["hit@5"] = hit_at_k(retrieved_pages[:5], expected_pages)
            row["mrr"] = mrr(retrieved_pages[:5], expected_pages)
            row["recall@3"] = recall_at_k(retrieved_pages[:3], expected_pages)
            row["recall@5"] = recall_at_k(retrieved_pages[:5], expected_pages)
            row["doc_recall@5"] = recall_at_k(retrieved_docs[:5], item["expected_sources"])

        refusal = refusal_correct(answer, item.get("type", ""))
        if refusal is not None:
            row["refusal_correct"] = refusal
        else:
            scores = judge.judge(item["question"], context, answer)
            row.update(scores)
            if item.get("expected_answer"):
                row["correctness"] = judge.correctness(
                    item["question"], item["expected_answer"], answer
                )
                row["false_refusal"] = float("could not find" in answer.lower())
        rows.append(row)

    _write_report(rows)


_METRICS = (
    "hit@5",
    "mrr",
    "recall@3",
    "recall@5",
    "doc_recall@5",
    "faithfulness",
    "relevance",
    "correctness",
    "false_refusal",
    "refusal_correct",
)


def _agg(rows: list[dict], key: str) -> float | None:
    vals = [r[key] for r in rows if key in r]
    return round(mean(vals), 3) if vals else None


def _write_report(rows: list[dict]) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    settings = get_settings()
    documents = list_indexed_documents()
    summary = {"n": len(rows), **{key: _agg(rows, key) for key in _METRICS}}
    types_seen = sorted({r["type"] for r in rows})
    report = {
        "date": date.today().isoformat(),
        "models": {
            "generator": settings.llm_model,
            "judge": settings.llm_model,
            "embeddings": f"{settings.embedding_model} ({settings.embedding_dim}-d)",
            "reranker": settings.reranker_model,
        },
        "dataset": {
            "questions": len(rows),
            "documents": len(documents),
            "chunks": sum(d["chunks"] for d in documents),
            "reranked_top_n": settings.rerank_top_n,
        },
        "summary": summary,
        "scored_items": {key: sum(1 for r in rows if key in r) for key in _METRICS},
        "by_type": {
            kind: {
                "n": sum(1 for r in rows if r["type"] == kind),
                **{key: _agg([r for r in rows if r["type"] == kind], key) for key in _METRICS},
            }
            for kind in types_seen
        },
        "rows": rows,
    }
    (RESULTS_DIR / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = ["# Evaluation Report", "", "## Aggregate metrics", ""]
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    for k, v in summary.items():
        lines.append(f"| {k} | {v} |")
    lines += ["", "## Per-question results", ""]
    lines.append("| Type | Question | Recall@5 | MRR | Faith | Correct | Refusal | Conf |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for r in rows:
        lines.append(
            f"| {r['type']} | {r['question'][:40]} | {r.get('recall@5','-')} | "
            f"{r.get('mrr','-')} | {r.get('faithfulness','-')} | "
            f"{r.get('correctness','-')} | {r.get('refusal_correct','-')} | {r['confidence']} |"
        )
    (RESULTS_DIR / "report.md").write_text("\n".join(lines), encoding="utf-8")

    print("Wrote eval/results/report.md and report.json")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
