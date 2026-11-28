from sqlalchemy import text
from sqlalchemy.orm import Session


def autenticar_usuario(db: Session, codusu: int, clave: str) -> dict:
    user = db.execute(
        text("SELECT codusu, nombre, intentos FROM [dbo].[FN_LosUsuarios](:codusu)"),
        {"codusu": codusu},
    ).mappings().first()

    #user = db.execute(
    #    text("SELECT codusu, nombre, intentos FROM Usuarios2 WHERE codusu = :codusu"),
    #    {"codusu": codusu},
    #).mappings().first()

    if not user:
        return {"ok": False, "mensaje": "No existe el N° de Operador ingresado."}

    intentos = user["intentos"] or 0
    if intentos >= 4:
        return {
            "ok": False,
            "mensaje": "Cuenta bloqueada por exceso de intentos. Consulte al Administrador.",
        }

    res = db.execute(
        text("SET NOCOUNT ON; EXEC todos_loguinSinmod :codusu, :clave"),
        {"codusu": codusu, "clave": clave},
    ).scalar()

    if res != "OK":
        db.execute(
            text("SET NOCOUNT ON; EXEC [dbo].[SP_Usuarios2ModificarIntentos] :codusu, :intentos"),
            {"codusu": codusu, "intentos": intentos + 1},
        )
        db.commit()
        return {"ok": False, "mensaje": f"{res or 'Acceso denegado'}."}


        #db.execute(
        #    text("UPDATE Usuarios2 SET intentos = :intentos WHERE codusu = :codusu"),
        #    {"intentos": intentos + 1, "codusu": codusu,},
        #)
        #db.commit()
        #return {"ok": False, "mensaje": f"{res or 'Acceso denegado'}."}

    return {"ok": True, "codusu": user["codusu"], "nombre": (user["nombre"] or "").strip()}
