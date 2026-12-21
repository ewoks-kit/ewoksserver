from .router import router as _router
from .utils import get_current_user

__all__ = ["routers", "get_current_user"]

routers = {
    (2, 1, 0): _router,
}
