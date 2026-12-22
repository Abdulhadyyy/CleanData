from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.routes import router
from app.config import ROOT

app = FastAPI(title="CleanData", version="1.0.0")
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)
app.include_router(router, prefix="/api")
app.mount("/static", StaticFiles(directory=ROOT / "app/static"), name="static")
templates = Jinja2Templates(directory=ROOT / "app/templates")


@app.middleware("http")
async def local_only(request: Request, call_next):
    if request.method == "POST" and request.headers.get("x-workspace") != "local":
        return JSONResponse(
            {"detail": "Use the local workspace to make changes."}, status_code=403
        )
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")
