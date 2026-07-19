# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from generated.apis.probes_api_base import BaseProbesApi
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
from generated.models.probe_response import ProbeResponse


router = APIRouter()

ns_pkg = generated.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.get(
    "/health",
    responses={
        200: {"model": ProbeResponse, "description": "Service health status"},
    },
    tags=["probes"],
    summary="Health check",
    response_model_by_alias=True,
)
async def get_health(
) -> ProbeResponse:
    if not BaseProbesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseProbesApi.subclasses[0]().get_health()


@router.get(
    "/ready",
    responses={
        200: {"model": ProbeResponse, "description": "Service readiness status"},
        503: {"model": ProbeResponse, "description": "Service is not ready"},
    },
    tags=["probes"],
    summary="Readiness check",
    response_model_by_alias=True,
)
async def get_ready(
) -> ProbeResponse:
    if not BaseProbesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseProbesApi.subclasses[0]().get_ready()


@router.get(
    "/live",
    responses={
        200: {"model": ProbeResponse, "description": "Service liveness status"},
    },
    tags=["probes"],
    summary="Liveness check",
    response_model_by_alias=True,
)
async def get_live(
) -> ProbeResponse:
    if not BaseProbesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseProbesApi.subclasses[0]().get_live()


@router.get(
    "/startup",
    responses={
        200: {"model": ProbeResponse, "description": "Service startup status"},
        503: {"model": ProbeResponse, "description": "Service has not completed startup"},
    },
    tags=["probes"],
    summary="Startup check",
    response_model_by_alias=True,
)
async def get_startup(
) -> ProbeResponse:
    if not BaseProbesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseProbesApi.subclasses[0]().get_startup()
