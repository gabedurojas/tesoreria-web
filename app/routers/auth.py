from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.routers.deps import templates
from app.services.auth_service import autenticar_usuario

router = APIRouter(tags=["Auth"])


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    if request.session.get("usuario"):
        return RedirectResponse(url="/posnet", status_code=303)
    return templates.TemplateResponse(request, "login.html", {"error": None})


@router.post("/login", response_class=HTMLResponse)
def login_submit(
    request: Request,
    codusu: int = Form(...),
    clave: str = Form(...),
    db: Session = Depends(get_db),
):
    resultado = autenticar_usuario(db, codusu, clave)
    if not resultado["ok"]:
        return templates.TemplateResponse(
            request,
            "login.html",
            {"error": resultado["mensaje"], "codusu": codusu},
            status_code=401,
        )

    request.session["usuario"] = {
        "codusu": resultado["codusu"],
        "nombre": resultado["nombre"],
    }
    return RedirectResponse(url="/posnet", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)
