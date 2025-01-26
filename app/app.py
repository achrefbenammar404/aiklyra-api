import os
import uvicorn
import redis.asyncio as aioredis
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from src.logger.logger import get_logger
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.depends import RateLimiter
from src.routers import  router_conversation_flow_analysis , router_api_key
from src.config.settings import get_settings
settings = get_settings()
logger = get_logger(__file__)


ascii_art ="""

 █████╗ ███████╗████████╗██╗  ██╗██████╗  █████╗       ██████╗  █████╗ ████████╗ █████╗ 
██╔══██╗██╔════╝╚══██╔══╝██║  ██║██╔══██╗██╔══██╗      ██╔══██╗██╔══██╗╚══██╔══╝██╔══██╗
███████║█████╗     ██║   ███████║██████╔╝███████║█████╗██║  ██║███████║   ██║   ███████║
██╔══██║██╔══╝     ██║   ██╔══██║██╔══██╗██╔══██║╚════╝██║  ██║██╔══██║   ██║   ██╔══██║
██║  ██║███████╗   ██║   ██║  ██║██║  ██║██║  ██║      ██████╔╝██║  ██║   ██║   ██║  ██║
╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝      ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝
                                                                                        
"""
app = FastAPI()

logger.info(f"Starting App : \n {ascii_art}")
app.include_router(router_api_key.router, prefix="/api-keys", tags=["API Key Management"])
app.include_router(router_conversation_flow_analysis.router, prefix="/conversation-flow-analysis", tags=["Conversation Flow Analysis"])
logger.info("App Ready")

@app.get("/", response_class=PlainTextResponse)
async def root():
    return ascii_art


@app.on_event("startup")
async def startup():
    redis_client = aioredis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
    await FastAPILimiter.init(redis_client)
    
    
if __name__ == "__main__":
    try : 
        uvicorn.run(
            app,
            port=8002,
            host="localhost",

        )
    except KeyboardInterrupt as ki : 
        logger.info("Turning Server Off ...")
        logger.info("server Off")
    except Exception as e : 
        logger.error(f"Error occured in app : {e}")
        
    
