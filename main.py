import os
import json
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, Request, Depends
from fastapi.responses import PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from src.app_utils import ensure_log_files_exist, load_config_properties
from src.otel_utils import setup_otel, is_app_tracing_enabled
from src.logging_config import get_privacera_logger, get_access_logger
from src.core import SessionContextMiddleware, cleanup_database_singletons, clear_singletons
from src.database.connection import close_database_connection
from src.database.session import get_async_session
from privacera_shield_common import config_utils
from privacera_shield_common.rbac_manager import RBACManager, check_user_role_permission


def load_configs():
    """Load application configurations and setup logging"""
    # Ensure log files exist
    ensure_log_files_exist()

    # Load default properties
    load_config_properties()

    # Setup logger after configuration is loaded
    logger = get_privacera_logger()
    
    # Setup OTEL if enabled
    if is_app_tracing_enabled():
        logger.info("APP Tracing is enabled so setting up OTEL configurations")
        service_name = os.environ.get("APP_NAME", config_utils.get_property_value("otel_service_name", "todo-portal"))
        setup_otel(service_name, logger, app)
    else:
        logger.info("APP Tracing is disabled, skipping OTEL configurations")
    
    return logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events
    """
    # Startup
    logger.info("ToDo Portal application starting up...")
    
    # Database related startup operations can be added here
    try:
        async for session in get_async_session():
            # Database related startup operations can be added here
            break  # Only need one iteration to get the session
    except Exception as e:
        logger.error(f"Error during startup recovery: {e}")
        # Don't prevent startup if recovery fails
    
    yield
    
    # Shutdown
    logger.info("ToDo Portal application shutting down...")
    try:
        # Clean up singletons with database connections
        await cleanup_database_singletons()
        
        # Clear all singletons
        clear_singletons()
        
        # Close database connections
        await close_database_connection()
        
        logger.info("Application shutdown completed successfully")
    except Exception as e:
        logger.error(f"Error during application shutdown: {e}")


# Create FastAPI app with lifespan management
app = FastAPI(
    title="ToDo Portal",
    description="ToDo Portal application server for intelligent data processing",
    version="1.0.0",
    lifespan=lifespan
)

# Load configurations (includes OTEL setup if enabled)
logger = load_configs()
access_logger = get_access_logger()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def log_access_request(request: Request, response, request_process_start_time):
    """Log access requests in the specified format"""
    routes_to_ignore = ["/"]
    if request.url.path in routes_to_ignore:
        return

    headers = request.headers

    # record the access logs
    tenant_id = headers.get('x-tenant-id', 'N/A')
    host = headers.get('Host', 'N/A')
    end_time = time.time()
    elapsed_time_ms = (end_time - request_process_start_time) * 1000

    access_log_message = (f"[{host}] -- [{tenant_id}] \"{request.method} {request.url.path}\" {response.status_code} "
                          f"{elapsed_time_ms:.3f} ms")
    access_logger.info(access_log_message)


# Custom middleware for logging requests
class LogRequestsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_start_time = time.time()
        
        # Process the request
        response = await call_next(request)
        
        # Log the access request
        log_access_request(request, response, request_start_time)
        
        return response


# Add request logging middleware
app.add_middleware(LogRequestsMiddleware)

# Add session context middleware (must be added before RBAC middleware)
app.add_middleware(SessionContextMiddleware)


# This dummy dependency is used to show tenant id field in the FastAPI docs
async def get_tenant_id_header(x_tenant_id: str = Header()):
    pass


def setup_rbac():
    """Setup Role-Based Access Control"""
    role_based_endpoint_permission_mapping_path = config_utils.get_property_value(
        "role_based_endpoint_permission_mapping_path", "")
    default_url_patterns = config_utils.get_property_value_list("default_url_patterns", "/public/api/*,/api/*")
    default_roles = config_utils.get_property_value_list("default_roles", "OWNER")
    rbac_enabled = config_utils.get_property_value_boolean("rbac_enabled", True)
    RBACManager(rbac_enabled=rbac_enabled,
                rbac_permission_mapping_file_path=role_based_endpoint_permission_mapping_path,
                default_url_patterns=default_url_patterns, default_roles=default_roles)


setup_rbac()


# Custom middleware for tenant ID validation (backup for edge cases)
class TenantIDValidationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip CORS preflight requests (OPTIONS method)
        if request.method == "OPTIONS":
            return await call_next(request)
            
        # This middleware serves as a backup - the dependency should handle most cases
        # Only validate for API routes that might bypass the dependency
        if (request.url.path.startswith('/api/') and 
            not request.url.path.startswith('/api/healthcheck') and
            request.url.path not in ["/", "/api/docs", "/api/openapi.json"]):
            
            tenant_id = request.headers.get('x-tenant-id')
            if not tenant_id:
                # This should rarely trigger since dependency handles it
                return PlainTextResponse(
                    json.dumps({
                        "error": "Bad Request", 
                        "message": "Missing 'x-tenant-id' header in the request"
                    }),
                    status_code=400,
                    headers={"Content-Type": "application/json"}
                )
        
        return await call_next(request)


# Define RBAC middleware
class RBACMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith('/api/') and not request.url.path.startswith('/api/healthcheck'):
            try:
                response = check_user_role_permission(str(request.url), request.method, request.headers)
                if response.status_code != 200:
                    if response.status_code == 403:
                        return PlainTextResponse(
                            json.dumps({"error": "Unauthorized", "message": "Access denied"}),
                            status_code=403,
                            headers={"Content-Type": "application/json"}
                        )
                    elif response.status_code == 400:
                        return PlainTextResponse(
                            json.dumps({"error": "Bad Request", "message": response.content}),
                            status_code=400,
                            headers={"Content-Type": "application/json"}
                        )
                    else:
                        return PlainTextResponse(
                            json.dumps({"error": "Internal Server Error", "message": "RBAC check failed"}),
                            status_code=500,
                            headers={"Content-Type": "application/json"}
                        )
            except Exception as e:
                logger.error(f"RBAC middleware error: {e}")
                return PlainTextResponse(
                    json.dumps({"error": "Internal Server Error", "message": "RBAC middleware failed"}),
                    status_code=500,
                    headers={"Content-Type": "application/json"}
                )
        
        return await call_next(request)


# Add middlewares in the correct order
app.add_middleware(RBACMiddleware)
app.add_middleware(TenantIDValidationMiddleware)  # This runs first (added last)


# Custom exception handlers
@app.exception_handler(422)
async def validation_exception_handler(request: Request, exc):
    """Handle validation errors"""
    return PlainTextResponse(
        json.dumps({
            "error_code": 400,
            "success": False,
            "message": "Validation Error",
            "details": str(exc)
        }),
        status_code=400,
        headers={"Content-Type": "application/json"}
    )


@app.exception_handler(404)
async def not_found_exception_handler(request: Request, exc):
    """Handle 404 errors"""
    return PlainTextResponse(
        json.dumps({
            "error_code": 404,
            "success": False,
            "message": "Path Not Found",
            "path": str(request.url.path)
        }),
        status_code=404,
        headers={"Content-Type": "application/json"}
    )


# Health check endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return PlainTextResponse("ToDo Portal Running!", status_code=200)


@app.get("/api/healthcheck/status")
async def health_check():
    """Health check endpoint"""
    return PlainTextResponse("ToDo Portal Running!", status_code=200)


# Import and setup application routes
from src.todo import todo_main_router

# Include routers with tenant ID dependency for documentation
app.include_router(todo_main_router, prefix="/api", dependencies=[Depends(get_tenant_id_header)])