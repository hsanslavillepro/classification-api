# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from generated.models.probe_response import ProbeResponse


class BaseProbesApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseProbesApi.subclasses = BaseProbesApi.subclasses + (cls,)
    async def get_health(
        self,
    ) -> ProbeResponse:
        ...


    async def get_ready(
        self,
    ) -> ProbeResponse:
        ...


    async def get_live(
        self,
    ) -> ProbeResponse:
        ...


    async def get_startup(
        self,
    ) -> ProbeResponse:
        ...
