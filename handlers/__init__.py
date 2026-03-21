from .user import router as user_router
from .chat import router as chat_router
from .admin import router as admin_router

__all__ = [
    "user_router",
    "chat_router",
    "admin_router",
]
