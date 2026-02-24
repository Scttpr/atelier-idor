from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.database import seed_database
from app.routers import auth, level1, level2, level3, level4, level5


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_database()
    yield


app = FastAPI(
    title="RWaaS - RansomWare as a Service",
    description="Plateforme de distribution de ransomware.",
    version="1.0.0",
    lifespan=lifespan,
)

templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

app.include_router(auth.router)
app.include_router(level1.router)
app.include_router(level2.router)
app.include_router(level3.router)
app.include_router(level4.router)
app.include_router(level5.router)


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request, "index.html")
