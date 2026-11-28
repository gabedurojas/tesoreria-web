import io
import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

COLUMNAS_ESPERADAS = [
    "nroorden", "rubro", "pv", "liquidacion",
    "importe", "pvrecibo", "recibo", "observ",
]

def leer_excel_en_memoria(file_bytes: bytes, filename: str) -> list[dict]:
    ext = filename.lower()
    if ext.endswith(".xls"):
        engine = "xlrd"
    elif ext.endswith(".xlsx"):
        engine = "openpyxl"
    else:
        raise ValueError("Formato no soportado. Adjuntá un archivo .xls o .xlsx.")

    df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=0, engine=engine, dtype=str)
    df = df.fillna("")
    if len(df.columns) < 8:
        raise ValueError(f"El archivo tiene {len(df.columns)} columnas y se esperan al menos 8.")

    df = df.iloc[:, :8]
    df.columns = COLUMNAS_ESPERADAS
    return df.to_dict(orient="records")


def procesar_pagos_excel(db: Session, filas: list[dict], fecha_pago_ddmmyyyy: str) -> dict:
    db.execute(text("SP_BorraTablaMaratonPagos"))
    #db.execute(text("TRUNCATE TABLE [dbo].[MaratonPagos]"))
    db.execute(
        text("""
        SET NOCOUNT ON;
        EXEC [dbo].[SP_InsertaMaratonPagos]
            :nroorden, :rubro, :pv, :liquidacion,
            :importe, :pvrecibo, :recibo, :observ
        """),
        
        #text("""
        #    INSERT INTO [dbo].[MaratonPagos]
        #    (nroorden, rubro, pv, liquidacion, importe, pvrecibo, recibo, observ)
        #    VALUES (:nroorden, :rubro, :pv, :liquidacion, :importe, :pvrecibo, :recibo, :observ)
        #"""),
        filas,
    )
    cargados = db.execute(text("SELECT cantidad FROM [dbo].[FN_CantidadMaratonPagos] ()")).scalar()
    #cargados = db.execute(text("SELECT COUNT(*) FROM [dbo].[MaratonPagos]")).scalar()
    if cargados != len(filas):
        db.rollback()
        raise RuntimeError(f"Error de conteo: se esperaban {len(filas)} y se insertaron {cargados}.")

    db.execute(
        text("SET NOCOUNT ON; EXEC PRC_InsertaPagosExternosaRecibos_Insertar :fecha"),
        {"fecha": fecha_pago_ddmmyyyy},
    )
    db.commit()

    diferencias = db.execute(
        text ("""
             SELECT nroorden,rubro,pv,Liquidacion,importe,pvrecibo,recibo,observ FROM [dbo].[FN_ObtenerMaratonPagosSinRecibo] ()
        """)
        #text("""
           
            #SELECT a.nroorden, a.rubro, a.pv, a.liquidacion,
            #       a.importe, a.pvrecibo, a.recibo, a.observ
            #FROM MaratonPagos a
            #LEFT OUTER JOIN recibos r
            #     ON a.recibo = r.nrorecibo
            #    AND a.importe = r.importe
            #     AND a.liquidacion = r.Liquidacion
           # WHERE r.idregtes IS NULL
        #""")
    ).mappings().all()

    return {"total_procesados": cargados, "diferencias": diferencias}
