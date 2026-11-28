from sqlalchemy import text
from sqlalchemy.orm import Session


def buscar_liquidaciones(db: Session, criterio: str, valor: str):
    valor = valor.strip()
    if criterio == "nombre":
        sql = """
            SELECT TOP 100 idregistro, cuim, partida, nro_doc, nomraz, monto1v, primerv,
                monto2v, segundv, codbar43, puntov, idrubro, codigoobjeto, SubRubro
            FROM [dbo].[FN_BuscarLiquidacionPorNombre](:valor)
            ORDER BY primerv DESC
        """
        #sql = """
        #    SELECT TOP 100 idregistro, cuim, partida, nro_doc, nomraz, monto1v, primerv,
        #           monto2v, segundv, codbar43, puntov, idrubro, codigoobjeto, SubRubro
        #    FROM tasaanualLiquidacion
        #    WHERE nomraz LIKE :valor
        #    ORDER BY primerv DESC
        #"""
        params = {"valor": f"{valor}%"}
    else:
        sql = """
            SELECT TOP 100 idregistro, cuim, partida, nro_doc, nomraz, monto1v, primerv,
                monto2v, segundv, codbar43, puntov, idrubro, codigoobjeto, SubRubro
            FROM [dbo].[FN_BuscarLiquidacionPorCodbar](:valor)
            ORDER BY primerv DESC
        """

        #sql = """
        #    SELECT idregistro, cuim, partida, nro_doc, nomraz, monto1v, primerv,
        #           monto2v, segundv, codbar43, puntov, idrubro, codigoobjeto, SubRubro
        #    FROM tasaanualLiquidacion
        #    WHERE codbar43 = :valor
        #"""
        params = {"valor": valor}

    return db.execute(text(sql), params).mappings().all()


def actualizar_vencimiento(db: Session, idregistro: int, fecha_ddmmyyyy: str):
    db.execute(
    text("""
        SET NOCOUNT ON;
        EXEC [dbo].[SP_TasaanualLiquidacionModifVencimientos]
            @Idregistro = :idregistro,
            @fecha = :fecha
    """),
    {"idregistro": idregistro, "fecha": fecha_ddmmyyyy},
    )
    db.commit()

    #db.execute(
    #    text("""
    #        UPDATE [dbo].[tasaanualLiquidacion]
    #        SET primerv = :fecha, segundv = :fecha
    #        WHERE idregistro = :idregistro
    #    """),
    #    {"fecha": fecha_ddmmyyyy, "idregistro": idregistro},
    #)
    #db.commit()
