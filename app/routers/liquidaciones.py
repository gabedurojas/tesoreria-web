from datetime import datetime
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.routers.deps import require_user, templates
from app.services import liquidaciones_service

router = APIRouter(prefix="/liquidaciones", tags=["Liquidaciones"])


@router.get("", response_class=HTMLResponse)
def liquidaciones_index(request: Request, user: dict = Depends(require_user)):
    hoy = datetime.now().strftime("%Y-%m-%d")
    return templates.TemplateResponse(
        request,
        "liquidaciones/index.html",
        {"user": user, "active_menu": "liquidaciones", "hoy": hoy},
    )


@router.post("/buscar", response_class=HTMLResponse)
def liquidaciones_buscar(
    request: Request,
    criterio: str = Form("codbar43"),
    valor: str = Form(...),
    user: dict = Depends(require_user),
    db: Session = Depends(get_db),
):
    hoy = datetime.now().strftime("%Y-%m-%d")
    registros = liquidaciones_service.buscar_liquidaciones(db, criterio, valor)
    return templates.TemplateResponse(
        request,
        "liquidaciones/tabla.html",
        {"registros": registros, "hoy": hoy},
    )


@router.post("/actualizar", response_class=HTMLResponse)
def liquidaciones_actualizar(
    request: Request,
    idregistro: int = Form(...),
    nueva_fecha: str = Form(...),
    user: dict = Depends(require_user),
    db: Session = Depends(get_db),
):
    try:
        fecha_fmt = datetime.strptime(nueva_fecha, "%Y-%m-%d").strftime("%d/%m/%Y")
        liquidaciones_service.actualizar_vencimiento(db, idregistro, fecha_fmt)
        return HTMLResponse(
            f'<div class="p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-lg text-sm">'
            f'Liquidación #{idregistro} actualizada al vencimiento <strong>{fecha_fmt}</strong>.</div>'
        )
    except Exception as e:
        return HTMLResponse(
            f'<div class="p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">Error al actualizar: {e}</div>'
        )
