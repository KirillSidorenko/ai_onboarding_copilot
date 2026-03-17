"""
Генерирует историю качества по архивным eval-run'ам:
- CSV со сводными метриками
- SVG-графики по ключевым метрикам
"""

from __future__ import annotations

import csv
import json
import os
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from src.source_registry import summarize_source_config


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RUNS_DIR = PROJECT_ROOT / "eval" / "runs"
OUTPUT_CSV = PROJECT_ROOT / "eval" / "metrics_history.csv"
PLOTS_DIR = PROJECT_ROOT / "eval" / "plots"


METRIC_PATTERNS = {
    "total_questions": r"\*\*Тестовых вопросов:\*\*\s*(\d+)",
    "test_file": r"\*\*Test file:\*\*\s*(.+)",
    "embedding_model": r"\*\*Embedding:\*\*\s*(.+)",
    "llm_model": r"\*\*Модель:\*\*\s*(.+)",
    "escalation_accuracy": r"\| Escalation accuracy \| \*\*(.+?)\*\* \|",
    "escalation_precision": r"\| Escalation precision \| \*\*(.+?)\*\* \|",
    "escalation_recall": r"\| Escalation recall \| \*\*(.+?)\*\* \|",
    "avg_keyword_score": r"\| Avg keyword match \| \*\*(.+?)\*\* \|",
    "avg_retrieval_score": r"\| Avg retrieval score \| \*\*(.+?)\*\* \|",
    "avg_citation_score": r"\| Avg citation score \| \*\*(.+?)\*\* \|",
    "answer_quality_rate": r"\| Answer quality rate \| \*\*(.+?)\*\* \|",
    "retrieval_match_rate": r"\| Retrieval match rate \| \*\*(.+?)\*\* \|",
    "citation_match_rate": r"\| Citation match rate \| \*\*(.+?)\*\* \|",
    "strict_pass_rate": r"\| Strict pass rate \| \*\*(.+?)\*\* \|",
    "avg_processing_time_ms": r"\| Avg processing time \| \*\*(.+?)\*\* \|",
}


@dataclass
class RunSummary:
    run_id: str
    timestamp: datetime
    total_questions: int
    test_file: str
    embedding_model: str
    llm_model: str
    sources_summary: str
    escalation_accuracy: float
    escalation_precision: float
    escalation_recall: float
    avg_keyword_score: float
    avg_retrieval_score: float
    avg_citation_score: float
    answer_quality_rate: float
    retrieval_match_rate: float
    citation_match_rate: float
    strict_pass_rate: float
    avg_processing_time_ms: float
    report_path: str


def percent_to_float(value: str) -> float:
    return float(value.strip().replace("%", "")) / 100


def ms_to_float(value: str) -> float:
    return float(value.strip().replace("ms", "").replace(",", ""))


def read_source_summary(run_id: str, embedding_slug: str) -> str:
    metadata_path = RUNS_DIR / f"run_metadata_{run_id}_{embedding_slug}.json"
    if not metadata_path.exists():
        return "n/a"

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    source_config_path = Path(metadata["archived_files"]["source_config"])
    if not source_config_path.exists():
        return "n/a"

    source_config = json.loads(source_config_path.read_text(encoding="utf-8"))
    return summarize_source_config(source_config)


def parse_report(report_path: Path) -> RunSummary:
    text = report_path.read_text(encoding="utf-8")
    match = re.match(r"eval_report_(\d{8}_\d{6})_(.+)\.md", report_path.name)
    if not match:
        raise ValueError(f"Unexpected report filename: {report_path.name}")

    run_id = match.group(1)
    embedding_slug = match.group(2)
    values = {}
    for key, pattern in METRIC_PATTERNS.items():
        metric_match = re.search(pattern, text)
        values[key] = metric_match.group(1).strip() if metric_match else ""

    test_file = values["test_file"] or "eval/test_questions.csv"
    timestamp = datetime.strptime(run_id, "%Y%m%d_%H%M%S")

    return RunSummary(
        run_id=run_id,
        timestamp=timestamp,
        total_questions=int(values["total_questions"]),
        test_file=test_file,
        embedding_model=values["embedding_model"],
        llm_model=values["llm_model"],
        sources_summary=read_source_summary(run_id, embedding_slug),
        escalation_accuracy=percent_to_float(values["escalation_accuracy"]),
        escalation_precision=percent_to_float(values["escalation_precision"]),
        escalation_recall=percent_to_float(values["escalation_recall"]),
        avg_keyword_score=percent_to_float(values["avg_keyword_score"]),
        avg_retrieval_score=percent_to_float(values["avg_retrieval_score"]),
        avg_citation_score=percent_to_float(values["avg_citation_score"]),
        answer_quality_rate=percent_to_float(values["answer_quality_rate"]),
        retrieval_match_rate=percent_to_float(values["retrieval_match_rate"]),
        citation_match_rate=percent_to_float(values["citation_match_rate"]),
        strict_pass_rate=percent_to_float(values["strict_pass_rate"]),
        avg_processing_time_ms=ms_to_float(values["avg_processing_time_ms"]),
        report_path=str(report_path),
    )


def load_history() -> list[RunSummary]:
    runs = []
    for report_path in sorted(RUNS_DIR.glob("eval_report_*.md")):
        summary = parse_report(report_path)
        if summary.total_questions < 50:
            continue
        if summary.test_file and not summary.test_file.endswith("eval/test_questions.csv"):
            continue
        runs.append(summary)
    runs.sort(key=lambda item: item.timestamp)
    return runs


def milestone_label(index: int, run: RunSummary) -> str:
    short_date = run.timestamp.strftime("%m-%d %H:%M")
    return f"M{index + 1}\\n{short_date}"


def write_csv(history: Iterable[RunSummary]) -> None:
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "run_id",
        "timestamp",
        "total_questions",
        "test_file",
        "embedding_model",
        "llm_model",
        "sources_summary",
        "escalation_accuracy",
        "escalation_precision",
        "escalation_recall",
        "avg_keyword_score",
        "avg_retrieval_score",
        "avg_citation_score",
        "answer_quality_rate",
        "retrieval_match_rate",
        "citation_match_rate",
        "strict_pass_rate",
        "avg_processing_time_ms",
        "report_path",
    ]
    with OUTPUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for run in history:
            writer.writerow({
                field: getattr(run, field)
                if field != "timestamp" else run.timestamp.isoformat(timespec="minutes")
                for field in fieldnames
            })


def svg_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def render_line_chart(
    path: Path,
    title: str,
    history: list[RunSummary],
    series: list[tuple[str, str, str]],
    *,
    percent_mode: bool = True,
    width: int = 1120,
    height: int = 520,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    margin_left = 72
    margin_right = 32
    margin_top = 56
    margin_bottom = 96
    chart_width = width - margin_left - margin_right
    chart_height = height - margin_top - margin_bottom

    if percent_mode:
        min_value = 0.0
        max_value = 1.0
        ticks = [0.0, 0.25, 0.5, 0.75, 1.0]
        format_tick = lambda value: f"{int(value * 100)}%"
    else:
        values = [getattr(run, attr) for run in history for attr, _, _ in series]
        min_value = 0.0
        max_value = max(values) * 1.1 if values else 1.0
        ticks = [max_value * step / 4 for step in range(5)]
        format_tick = lambda value: f"{int(value):,}".replace(",", " ")

    def x_pos(index: int) -> float:
        if len(history) == 1:
            return margin_left + chart_width / 2
        return margin_left + chart_width * index / (len(history) - 1)

    def y_pos(value: float) -> float:
        normalized = 0 if max_value == min_value else (value - min_value) / (max_value - min_value)
        return margin_top + chart_height * (1 - normalized)

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<style>',
        'text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #1f2937; }',
        '.title { font-size: 22px; font-weight: 700; }',
        '.axis { font-size: 12px; fill: #4b5563; }',
        '.legend { font-size: 13px; fill: #111827; }',
        '.grid { stroke: #e5e7eb; stroke-width: 1; }',
        '.axis-line { stroke: #9ca3af; stroke-width: 1.2; }',
        '</style>',
        f'<text x="{margin_left}" y="32" class="title">{svg_escape(title)}</text>',
    ]

    for tick in ticks:
        y = y_pos(tick)
        elements.append(f'<line x1="{margin_left}" y1="{y:.1f}" x2="{width - margin_right}" y2="{y:.1f}" class="grid" />')
        elements.append(f'<text x="{margin_left - 10}" y="{y + 4:.1f}" text-anchor="end" class="axis">{format_tick(tick)}</text>')

    elements.append(
        f'<line x1="{margin_left}" y1="{margin_top + chart_height}" x2="{width - margin_right}" y2="{margin_top + chart_height}" class="axis-line" />'
    )
    elements.append(
        f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + chart_height}" class="axis-line" />'
    )

    for index, run in enumerate(history):
        x = x_pos(index)
        label = milestone_label(index, run)
        parts = label.split("\\n")
        elements.append(
            f'<line x1="{x:.1f}" y1="{margin_top + chart_height}" x2="{x:.1f}" y2="{margin_top + chart_height + 6}" class="axis-line" />'
        )
        elements.append(
            f'<text x="{x:.1f}" y="{height - 44}" text-anchor="middle" class="axis">{svg_escape(parts[0])}</text>'
        )
        elements.append(
            f'<text x="{x:.1f}" y="{height - 26}" text-anchor="middle" class="axis">{svg_escape(parts[1])}</text>'
        )

    legend_x = margin_left
    legend_y = height - 10
    for attr, label, color in series:
        elements.append(f'<line x1="{legend_x}" y1="{legend_y - 4}" x2="{legend_x + 22}" y2="{legend_y - 4}" stroke="{color}" stroke-width="3" />')
        elements.append(f'<text x="{legend_x + 30}" y="{legend_y}" class="legend">{svg_escape(label)}</text>')
        legend_x += 220

    for attr, _, color in series:
        points = " ".join(
            f"{x_pos(index):.1f},{y_pos(getattr(run, attr)):.1f}"
            for index, run in enumerate(history)
        )
        elements.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="3" points="{points}" />'
        )
        for index, run in enumerate(history):
            x = x_pos(index)
            y = y_pos(getattr(run, attr))
            elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}" />')

    elements.append("</svg>")
    path.write_text("\n".join(elements), encoding="utf-8")


def main() -> None:
    history = load_history()
    if not history:
        raise SystemExit("No full eval runs found in eval/runs.")

    write_csv(history)

    render_line_chart(
        PLOTS_DIR / "quality_trend.svg",
        "Quality Metrics Over Time",
        history,
        [
            ("strict_pass_rate", "Strict pass", "#0f766e"),
            ("answer_quality_rate", "Answer quality", "#2563eb"),
            ("avg_keyword_score", "Avg keyword", "#d97706"),
        ],
    )
    render_line_chart(
        PLOTS_DIR / "retrieval_trend.svg",
        "Retrieval and Citation Over Time",
        history,
        [
            ("retrieval_match_rate", "Retrieval match", "#1d4ed8"),
            ("citation_match_rate", "Citation match", "#7c3aed"),
            ("avg_retrieval_score", "Avg retrieval", "#059669"),
        ],
    )
    render_line_chart(
        PLOTS_DIR / "ops_trend.svg",
        "Guardrails and Escalation Over Time",
        history,
        [
            ("escalation_accuracy", "Escalation accuracy", "#be185d"),
            ("escalation_precision", "Escalation precision", "#dc2626"),
            ("escalation_recall", "Escalation recall", "#16a34a"),
        ],
    )
    render_line_chart(
        PLOTS_DIR / "latency_trend.svg",
        "Processing Time Over Time",
        history,
        [("avg_processing_time_ms", "Avg processing time (ms)", "#374151")],
        percent_mode=False,
    )

    print(f"Saved {OUTPUT_CSV}")
    print(f"Saved plots to {PLOTS_DIR}")


if __name__ == "__main__":
    main()
