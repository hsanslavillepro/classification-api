from __future__ import annotations

from pathlib import Path
from typing import Any

from services.classification_service import (
    MODEL_NAME,
    ZERO_SHOT_CLASSIFICATION_TASK,
    ClassificationService,
)


class FakePipelineFactory:
    def __init__(self) -> None:
        self.calls: list[dict[str, str]] = []
        self.classifier_calls: list[dict[str, Any]] = []

    def __call__(self, task: str, model: str, cache_dir: str):
        self.calls.append({"task": task, "model": model, "cache_dir": cache_dir})

        def classify(
            text: str,
            candidate_labels: list[str],
            multi_label: bool,
        ) -> dict[str, Any]:
            self.classifier_calls.append(
                {
                    "text": text,
                    "candidate_labels": candidate_labels,
                    "multi_label": multi_label,
                }
            )
            return {
                "labels": ["Cinema", "Shopping", "Bank"],
                "scores": [0.89, 0.52, 0.12],
            }

        return classify


def test_classifies_text_using_bart_large_mnli_zero_shot_pipeline(
    tmp_path: Path,
) -> None:
    pipeline_factory = FakePipelineFactory()
    cache_dir = tmp_path / "huggingface"
    service = ClassificationService(
        labels=["Shopping", "Cinema", "Bank"],
        model_cache_dir=cache_dir,
        pipeline_factory=pipeline_factory,
    )

    results = service.classify("movie ticket purchase", threshold=50)

    assert pipeline_factory.calls == [{
        "task": ZERO_SHOT_CLASSIFICATION_TASK,
        "model": MODEL_NAME,
        "cache_dir": str(cache_dir),
    }]
    assert pipeline_factory.classifier_calls == [
        {
            "text": "movie ticket purchase",
            "candidate_labels": ["Shopping", "Cinema", "Bank"],
            "multi_label": True,
        }
    ]
    assert [result.model_dump() for result in results] == [
        {"category": "Cinema", "percentage": 89.0},
        {"category": "Shopping", "percentage": 52.0},
    ]


def test_loads_classifier_once_and_reuses_it(tmp_path: Path) -> None:
    pipeline_factory = FakePipelineFactory()
    service = ClassificationService(
        labels=["Shopping", "Cinema", "Bank"],
        model_cache_dir=tmp_path / "huggingface",
        pipeline_factory=pipeline_factory,
    )

    service.load()
    service.classify("first transaction", threshold=0)
    service.classify("second transaction", threshold=0)

    assert len(pipeline_factory.calls) == 1
    assert len(pipeline_factory.classifier_calls) == 2
