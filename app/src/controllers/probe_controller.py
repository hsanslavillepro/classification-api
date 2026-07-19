from config import get_logger
from generated.apis.probes_api_base import BaseProbesApi
from generated.models.probe_response import ProbeResponse

logger = get_logger(__name__)


class ProbeController(BaseProbesApi):
    
    async def get_health(self) -> ProbeResponse:
        logger.debug("Handling get_health")
        return ProbeResponse(status="ok")

    async def get_ready(self) -> ProbeResponse:
        logger.debug("Handling get_ready")
        return ProbeResponse(status="ready")

    async def get_live(self) -> ProbeResponse:
        logger.debug("Handling get_live")
        return ProbeResponse(status="alive")

    async def get_startup(self) -> ProbeResponse:
        logger.debug("Handling get_startup")
        return ProbeResponse(status="started")
