from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.routers.deps import require_user, templates
from app.schemas import PosnetPagoCreate
from app.services import posnet_service

router = APIRouter(prefix="/posnet", tags=["Posnet"])


@router.get("", response_class=HTMLResponse)
def posnet_index(
    request: Request,
    user: dict = Depends(require_user),
    db: Session = Depends(get_db),
):
    tarjetas, terminales = posnet_service.obtener_combos_posnet(db)
    return templates.TemplateResponse(
        request,
        "posnet/index.html",
        {
            "user": user,
            "active_menu": "posnet",
            "tarjetas": tarjetas,
            "terminales": terminales,
        },
    )


@router.post("/guardar-cupon", response_class=HTMLResponse)
def guardar_cupon(
    request: Request,
    id_tarjeta: int = Form(...),
    terminal: int = Form(...),
    lote: int = Form(...),
    ticket: int = Form(...),
    importe: float = Form(...),
    user: dict = Depends(require_user),
    db: Session = Depends(get_db),
):
    try:
        payload = PosnetPagoCreate(
            terminal=terminal,
            lote=lote,
            ticket=ticket,
            importe=importe,
            id_tarjeta=id_tarjeta,
        )
        id_posnet = posnet_service.insertar_pago_posnet(db, payload)
        return templates.TemplateResponse(
            request,
            "posnet/paso2_buscar.html",
            {"id_posnet": id_posnet, "error": None},
        )
    except Exception as e:
        return HTMLResponse(
            f'<div class="p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">Error al guardar cupón: {e}</div>'
        )


@router.post("/buscar-recibo", response_class=HTMLResponse)
def buscar_recibo(
    request: Request,
    id_posnet: int = Form(...),
    codbar43: str = Form(...),
    user: dict = Depends(require_user),
    db: Session = Depends(get_db),
):
    registros = posnet_service.buscar_tasa_anual(db, codbar43)
    return templates.TemplateResponse(
        request,
        "posnet/tabla_tasaanual.html",
        {"registros": registros, "id_posnet": id_posnet},
    )


@router.get("/recibos-detalle", response_class=HTMLResponse)
def recibos_detalle(
    request: Request,
    id_posnet: int,
    id_tasa_anual: int,
    user: dict = Depends(require_user),
    db: Session = Depends(get_db),
):
    recibos = posnet_service.buscar_tasa_anual_recibos(db, id_tasa_anual)
    return templates.TemplateResponse(
        request,
        "posnet/tabla_recibos.html",
        {
            "recibos": recibos,
            "id_posnet": id_posnet,
            "id_tasa_anual": id_tasa_anual,
        },
    )


@router.post("/vincular", response_class=HTMLResponse)
def vincular_recibos(
    request: Request,
    id_posnet: int = Form(...),
    ids_recibos: list[str] = Form(...),
    user: dict = Depends(require_user),
    db: Session = Depends(get_db),
):
    try:
        posnet_service.vincular_posnet_recibos(db, id_posnet, ids_recibos)
        return HTMLResponse(
            f'<div class="p-4 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-lg text-sm font-medium">'
            f'PosnetPagoRecibo guardado correctamente (ID Posnet: {id_posnet} — {len(ids_recibos)} recibo(s) vinculado(s)).</div>'
        )
    except Exception as e:
        return HTMLResponse(
            f'<div class="p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">Error al vincular: {e}</div>'
        )
