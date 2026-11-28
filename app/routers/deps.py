from fastapi import Request, HTTPException, status
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="app/templates")


def require_user(request: Request) -> dict:
    user = request.session.get("usuario")
    if not user:
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            headers={"Location": "/login"},
        )
    return user
