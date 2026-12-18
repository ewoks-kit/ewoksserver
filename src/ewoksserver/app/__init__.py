import logging
from pprint import pformat

from fastapi import Depends
from fastapi import FastAPI

from .config import get_app_settings
from .cors import enable_cors
from .lifespan import fastapi_lifespan
from .routes import auth
from .routes import backend
from .routes import execution
from .routes import frontend
from .routes import icons
from .routes import status
from .routes import tasks
from .routes import workflows
from .routes.auth.utils import get_current_user

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create the main API instance"""
    settings = get_app_settings()

    protected_routes = (
        backend.get_routes("tasks", tasks.routers),
        backend.get_routes("workflows", workflows.routers),
        backend.get_routes("icons", icons.routers),
        backend.get_routes("execution", execution.routers),
        backend.get_routes("execution", execution.app_creators, suffix="socket.io"),
    )
    public_routes = (
        backend.get_routes("auth", auth.routers),
        backend.get_routes("status", status.routers),
    )
    all_routes = (*protected_routes, *public_routes)

    backend.assert_route_versions(
        auth.routers,
        tasks.routers,
        workflows.routers,
        icons.routers,
        execution.routers,
        execution.app_creators,
    )
    version_tags = backend.extract_version_tags(all_routes)
    major, minor, patch = backend.extract_latest_version(all_routes)

    tags_metadata = [
        {"name": "tasks", "description": "Ewoks workflow tasks"},
        {"name": "workflows", "description": "Ewoks workflows"},
        {"name": "icons", "description": "Ewoks workflow icons"},
        {"name": "execution", "description": "Ewoks workflow execution"},
        {"name": "authentication", "description": "Authentication"},
        *(
            {"name": tag, "description": f"Ewoks workflows API {tag}"}
            for tag in version_tags
        ),
    ]

    app = FastAPI(
        title="ewoks",
        summary="Edit and execute ewoks workflows",
        version=f"{major}.{minor}.{patch}",
        contact={
            "name": "ESRF",
            "url": "https://github.com/ewoks-kit/ewoksserver/issues",
        },
        license_info={
            "name": "MIT",
            "identifier": "MIT",
        },
        openapi_tags=tags_metadata,
        lifespan=fastapi_lifespan,
        openapi_url="/openapi.json",
        docs_url="/docs",
        swagger_ui_oauth2_redirect_url="/docs/oauth2-redirect",
        redoc_url="/redoc",
    )

    enable_cors(app)

    backend.add_routes(
        app,
        protected_routes,
        no_older_versions=settings.no_older_versions,
        dependencies=[Depends(get_current_user)],
    )
    backend.add_routes(
        app,
        public_routes,
        no_older_versions=settings.no_older_versions,
    )

    frontend.add_frontend(app)  # Needs to come last for some reason

    logger.debug(f"Routes \n {pformat(app.routes)}")

    return app
