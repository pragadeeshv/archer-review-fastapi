import asyncio
import logging
import platform
from contextlib import asynccontextmanager
from importlib.metadata import version as pkg_version

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app.routers.agent import router as agent_router
from app.routers.order import router as order_router
from app.routers.telegram import poll_telegram
from app.routers.user import router as user_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    telegram_task = asyncio.create_task(poll_telegram())
    yield
    telegram_task.cancel()
    await engine.dispose()


app = FastAPI(
    title="Archer Review - User Profile Service",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router)
app.include_router(order_router)
app.include_router(agent_router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}


async def _get_nodejs_version() -> str | None:
    try:
        proc = await asyncio.create_subprocess_exec(
            "node",
            "--version",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await proc.communicate()
        if proc.returncode == 0:
            return stdout.decode().strip()
    except FileNotFoundError:
        pass
    return None


@app.get("/version", tags=["Health"])
async def version_info():
    return {
        "app": app.version,
        "python": platform.python_version(),
        "nodejs": await _get_nodejs_version(),
        "dependencies": {
            "fastapi": pkg_version("fastapi"),
            "sqlalchemy": pkg_version("sqlalchemy"),
            "pydantic": pkg_version("pydantic"),
            "uvicorn": pkg_version("uvicorn"),
        },
    }
