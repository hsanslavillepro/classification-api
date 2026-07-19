from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from generated.models.classification_result import ClassificationResult


MODEL_NAME = "facebook/bart-large-mnli"
ZERO_SHOT_CLASSIFICATION_TASK = "zero-shot-classification"

PipelineFactory = Callable[..., Callable[..., dict[str, Any]]]


class ClassificationService:
    def __init__(
        self,
        labels: Sequence[str],
        model_name: str = MODEL_NAME,
        model_cache_dir: Path | str = Path(".cache/huggingface"),
        pipeline_factory: PipelineFactory | None = None,
    ) -> None:
        if not labels:
            raise ValueError("At least one classification label is required")

        self._labels = list(labels)
        self._model_name = model_name
        self._model_cache_dir = Path(model_cache_dir)
        self._pipeline_factory = pipeline_factory
        self._classifier: Callable[..., dict[str, Any]] | None = None

    def load(self) -> None:
        self._get_classifier()

    def classify(self, text: str, threshold: float) -> list[ClassificationResult]:
        classifier = self._get_classifier()
        prediction = classifier(text, candidate_labels=self._labels, multi_label=True)

        labels = prediction.get("labels", [])
        scores = prediction.get("scores", [])

        results = [
            ClassificationResult(category=label, percentage=score * 100)
            for label, score in zip(labels, scores, strict=False)
            if score * 100 >= threshold
        ]

        return sorted(results, key=lambda result: result.percentage, reverse=True)

    def _get_classifier(self) -> Callable[..., dict[str, Any]]:
        if self._classifier is None:
            self._classifier = self._create_classifier()

        return self._classifier

    def _create_classifier(self) -> Callable[..., dict[str, Any]]:
        self._model_cache_dir.mkdir(parents=True, exist_ok=True)

        if self._pipeline_factory is not None:
            return self._pipeline_factory(
                ZERO_SHOT_CLASSIFICATION_TASK,
                model=self._model_name,
                cache_dir=str(self._model_cache_dir),
            )

        transformers = self._load_transformers()
        tokenizer = transformers["tokenizer"].from_pretrained(
            self._model_name,
            cache_dir=self._model_cache_dir,
        )
        model = transformers["model"].from_pretrained(
            self._model_name,
            cache_dir=self._model_cache_dir,
        )

        return transformers["pipeline"](
            ZERO_SHOT_CLASSIFICATION_TASK,
            model=model,
            tokenizer=tokenizer,
        )

    @staticmethod
    def _load_transformers() -> dict[str, Any]:
        try:
            from transformers import (
                AutoModelForSequenceClassification,
                AutoTokenizer,
                pipeline,
            )
        except ImportError as error:
            raise RuntimeError(
                "The transformers package is required for text classification"
            ) from error

        return {
            "model": AutoModelForSequenceClassification,
            "pipeline": pipeline,
            "tokenizer": AutoTokenizer,
        }
