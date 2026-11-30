from sqlalchemy import text
from sqlalchemy.orm import Session
from app.schemas import PosnetPagoCreate


def obtener_combos_posnet(db: Session):
    tarjetas = db.execute(
        text("SELECT IdTarjeta, Descripcion FROM [dbo].[FN_Posnet_TarjetasActivas]() ORDER BY IdTarjeta")
    ).mappings().all()
    terminales = db.execute(
        text("SELECT IdTerminal FROM [dbo].[FN_Posnet_TerminalesActivas]() ORDER BY 1 ASC")
    ).scalars().all()
    return tarjetas, terminales


def insertar_pago_posnet(db: Session, data: PosnetPagoCreate) -> int:
    id_posnet = db.execute(
        text("SET NOCOUNT ON; EXEC PRC_PosnetPagos_Insertar :terminal, :lote, :ticket, :importe, :id_tarjeta"),
        data.model_dump(),
    ).scalar()
    db.commit()
    return id_posnet


def buscar_tasa_anual(db: Session, codbar43: str):
    return db.execute(
        text("""
            SELECT idregistro, cuim, partida, nro_doc, nomraz, monto1v, primerv,
                   codbar43, puntov, idrubro, codigoobjeto, SubRubro
            FROM [dbo].[FN_TasaAnualPorCodBar](:codbar43)
        """),
        {"codbar43": codbar43.strip()},
    ).mappings().all()

    #return db.execute(
    #    text("""
    #        SELECT idregistro, cuim, partida, nro_doc, nomraz, monto1v, primerv,
    #               codbar43, puntov, idrubro, codigoobjeto, SubRubro
    #        FROM tasaanual
    #        WHERE codbar43 = :codbar43
    #    """),
    #    {"codbar43": codbar43.strip()},
    #).mappings().all()


def buscar_tasa_anual_recibos(db: Session, id_tasa_anual: int):
    return db.execute(
        text("""
            SELECT idrecibo, IdLiquidacion, IdTasaAnual, fechaemision,
                   IdCaja, IdCajero, importe, anio, puntov
            FROM [dbo].[FN_TasaAnualRecibosPorIdTasa](:id_tasa)
        """),
        {"id_tasa": id_tasa_anual},
    ).mappings().all()

    #return db.execute(
    #    text("""
    #        SELECT idrecibo, IdLiquidacion, IdTasaAnual, fechaemision,
    #                IdCaja, IdCajero, importe, anio, puntov
    #        FROM TasaAnualRecibos
    #        WHERE IdTasaAnual = :id_tasa
    #    """),
    #    {"id_tasa": id_tasa_anual},
    #).mappings().all()


def vincular_posnet_recibos(db: Session, id_posnet_pago: int, ids_recibos: list[str]):
    for id_recibo in ids_recibos:
        db.execute(
            text("SET NOCOUNT ON; EXEC PRC_PosnetPagosRecibos_Insertar :id_posnet, :id_recibo"),
            {"id_posnet": id_posnet_pago, "id_recibo": id_recibo.strip()},
        )
    db.commit()
