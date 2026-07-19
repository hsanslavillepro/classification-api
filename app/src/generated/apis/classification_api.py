# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from generated.apis.classification_api_base import BaseClassificationApi
import generated.impl

from fastapi import (  # noqa: F401
    APIRouter,
    Body,
    Cookie,
    Depends,
    Form,
    Header,
    HTTPException,
    Path,
    Query,
    Response,
    Security,
    status,
)

from generated.models.extra_models import TokenModel  # noqa: F401
from typing import List
from generated.models.classification_request import ClassificationRequest
from generated.models.classification_result import ClassificationResult
from generated.models.error_response import ErrorResponse


router = APIRouter()

ns_pkg = generated.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/classify",
    responses={
        200: {"model": List[ClassificationResult], "description": "List of matching categories ordered by percentage descending"},
        422: {"model": ErrorResponse, "description": "Invalid request"},
        500: {"model": ErrorResponse, "description": "Classification failure"},
    },
    tags=["classification"],
    summary="Classify a text",
    response_model_by_alias=True,
)
async def classify_text(
    classification_request: ClassificationRequest = Body(None, description="", examples=[{"text": "AWS cloud services monthly payment", "threshold": 60}]),
) -> List[ClassificationResult]:
    """Classifies the provided text and returns all categories whose matching percentage is greater than or equal to the requested threshold. """
    if not BaseClassificationApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseClassificationApi.subclasses[0]().classify_text(classification_request)
