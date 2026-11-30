from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.core.config import settings
from app.routers import auth, excel, liquidaciones, posnet, reimpresion_liquidaciones

app = FastAPI(title="Módulo Tesorería - Municipalidad")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    max_age=60 * 60 * 8,
)

app.include_router(auth.router)
app.include_router(posnet.router)
app.include_router(excel.router)
app.include_router(liquidaciones.router)
app.include_router(reimpresion_liquidaciones.router)
app.include_router(reimpresion_liquidaciones.view_router)


@app.get("/")
def root(request: Request):
    if not request.session.get("usuario"):
        return RedirectResponse(url="/login", status_code=303)
    return RedirectResponse(url="/posnet", status_code=303)