from pydantic import BaseModel, Field


class PosnetPagoCreate(BaseModel):
    terminal: int = Field(..., gt=0)
    lote: int = Field(..., gt=0)
    ticket: int = Field(..., gt=0)
    importe: float = Field(..., gt=0)
    id_tarjeta: int = Field(..., gt=0)


class VencimientoUpdate(BaseModel):
    idregistro: int = Field(..., gt=0)
    nueva_fecha: str = Field(..., min_length=10, max_length=10)
