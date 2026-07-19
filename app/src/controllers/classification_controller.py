from anyio import to_thread
from fastapi import HTTPException

from config import get_logger, get_settings
from generated.apis.classification_api_base import BaseClassificationApi
from generated.models.classification_result import ClassificationResult
from generated.models.classification_request import ClassificationRequest
from services import ClassificationService
from typing import List


logger = get_logger(__name__)
settings = get_settings()
classification_service = ClassificationService(
    labels=settings.classification_labels,
    model_name=settings.classification_model_name,
    model_cache_dir=settings.classification_model_cache_dir,
)


class ClassificationController(BaseClassificationApi):
    
    async def classify_text(
        self,
        classification_request: ClassificationRequest,
    ) -> List[ClassificationResult]:
        """Classifies the provided text and returns all categories whose matching percentage is greater than or equal to the requested threshold. """
        logger.debug("Handling classify_text")

        try:
            return await to_thread.run_sync(
                classification_service.classify,
                classification_request.text,
                classification_request.threshold,
            )
        except Exception as error:
            logger.exception("Classification failed")
            raise HTTPException(status_code=500, detail="Classification failure") from error
