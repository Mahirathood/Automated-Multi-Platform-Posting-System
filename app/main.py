from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.schemas import (
    PostRequest, PostResponse, PlatformResult,
    ProspectDiscoveryRequest, ProspectDiscoveryResponse
)
from app.services.posting_service import PostingService
from app.services.prospect_service import ProspectService
from app.config import get_settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()
posting_service = PostingService()
prospect_service = ProspectService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting AI-Powered Multi-Platform Prospect Discovery API")
    logger.info(f"Configured posting platforms: {posting_service.get_configured_platforms()}")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title=settings.app_name,
    description="AI-Powered Multi-Platform Prospect Discovery API - Discovers prospects across multiple platforms using LLM-powered query understanding",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

cors_origins = settings.cors_origins if hasattr(settings, 'cors_origins') and settings.cors_origins else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "AI-Powered Multi-Platform Prospect Discovery API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "prospect_discovery": "POST /prospect-discovery",
            "posting": "POST /posting",
            "health": "GET /health"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.app_name}


@app.post("/prospect-discovery", response_model=ProspectDiscoveryResponse, status_code=status.HTTP_200_OK)
async def discover_prospects(request: ProspectDiscoveryRequest):
    try:
        logger.info(f"Received prospect discovery request: {request.query[:100]}...")

        response = await prospect_service.discover_prospects(request)

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing prospect discovery request: {str(e)}", exc_info=settings.debug)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error" if not settings.debug else f"Internal server error: {str(e)}"
        )


@app.post("/posting", response_model=PostResponse, status_code=status.HTTP_200_OK)
async def post_message(request: PostRequest):
    try:
        logger.info(f"Received posting request: {request.message[:50]}...")

        results = await posting_service.post_to_all_platforms(request.message)

        any_success = any(r.status == "success" for r in results)

        return PostResponse(
            success=any_success,
            results=results
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing posting request: {str(e)}", exc_info=settings.debug)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error" if not settings.debug else f"Internal server error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )