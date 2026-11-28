from datetime import datetime
from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.routers.deps import require_user, templates
from app.services import excel_service

router = APIRouter(prefix="/excel", tags=["Excel"])


@router.get("", response_class=HTMLResponse)
def excel_index(request: Request, user: dict = Depends(require_user)):
    hoy = datetime.now().strftime("%Y-%m-%d")
    return templates.TemplateResponse(
        request,
        "excel/index.html",
        {"user": user, "active_menu": "excel", "hoy": hoy},
    )


@router.post("/previsualizar", response_class=HTMLResponse)
async def excel_previsualizar(
    request: Request,
    archivo: UploadFile = File(...),
    user: dict = Depends(require_user),
):
    try:
        contenido = await archivo.read()
        filas = excel_service.leer_excel_en_memoria(contenido, archivo.filename or "")
        return templates.TemplateResponse(
            request,
            "excel/preview.html",
            {
                "filas": filas[:200],
                "total": len(filas),
                "nombre_archivo": archivo.filename,
                "error": None,
            },
        )
    except Exception as e:
        return templates.TemplateResponse(
            request,
            "excel/preview.html",
            {"filas": [], "total": 0, "error": str(e)},
        )


@router.post("/procesar", response_class=HTMLResponse)
async def excel_procesar(
    request: Request,
    fecha_pago: str = Form(...),
    archivo: UploadFile = File(...),
    user: dict = Depends(require_user),
    db: Session = Depends(get_db),
):
    try:
        contenido = await archivo.read()
        filas = excel_service.leer_excel_en_memoria(contenido, archivo.filename or "")
        fecha_fmt = datetime.strptime(fecha_pago, "%Y-%m-%d").strftime("%d/%m/%Y")
        resultado = excel_service.procesar_pagos_excel(db, filas, fecha_fmt)
        return templates.TemplateResponse(
            request,
            "excel/resultado.html",
            {
                "total_procesados": resultado["total_procesados"],
                "diferencias": resultado["diferencias"],
                "fecha_fmt": fecha_fmt,
                "error": None,
            },
        )
    except Exception as e:
        return templates.TemplateResponse(
            request,
            "excel/resultado.html",
            {"error": str(e), "diferencias": [], "total_procesados": 0},
        )
