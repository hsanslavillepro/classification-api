# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from typing import List
from generated.models.classification_request import ClassificationRequest
from generated.models.classification_result import ClassificationResult
from generated.models.error_response import ErrorResponse


class BaseClassificationApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseClassificationApi.subclasses = BaseClassificationApi.subclasses + (cls,)
    async def classify_text(
        self,
        classification_request: ClassificationRequest,
    ) -> List[ClassificationResult]:
        """Classifies the provided text and returns all categories whose matching percentage is greater than or equal to the requested threshold. """
        ...
