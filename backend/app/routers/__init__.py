from .cafes import router as cafes_router
from .keywords import router as keywords_router
from .contents import router as contents_router
from .templates import router as templates_router
from .schedules import router as schedules_router

__all__ = [
    "cafes_router",
    "keywords_router",
    "contents_router",
    "templates_router",
    "schedules_router",
]
