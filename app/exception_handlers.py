from fastapi import Request
from fastapi.responses import JSONResponse
from app.exceptions import AppException
import logging

logger = logging.getLogger(__name__)

async def app_exception_handler(request:Request,exc:AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error":exc.message}
    )

async def generic_exception_handler(request:Request,exc:Exception):
    logger.exception("Unhandled exception for %s %s",request.method,request.url.path,exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"error":"Internal Server Error"}
    )