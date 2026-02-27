from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .. import crud
from ..auth import get_current_admin
from ..database import get_db
from ..utils import html_to_pdf_bytes, respostas_to_csv_bytes

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/admin/responses")
def list_responses(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    respostas = crud.list_responses(db)
    return templates.TemplateResponse("response_view.html", {"request": request, "respostas": respostas})


@router.get("/admin/responses/{response_id}")
def response_detail(response_id: int, request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    resposta = crud.get_response(db, response_id)
    if not resposta:
        return HTMLResponse("Resposta não encontrada", status_code=404)
    return templates.TemplateResponse("response_view.html", {"request": request, "resposta": resposta, "respostas": []})


@router.get("/admin/responses/{response_id}/pdf")
def response_pdf(response_id: int, request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    resposta = crud.get_response(db, response_id)
    if not resposta:
        return HTMLResponse("Resposta não encontrada", status_code=404)
    html = templates.get_template("confirmation.html").render({"request": request, "resposta": resposta})
    pdf = html_to_pdf_bytes(html)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=resposta-{resposta.protocolo}.pdf"},
    )


@router.get("/admin/responses/csv/export")
def responses_csv(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    rows = crud.responses_for_csv(db)
    csv_bytes = respostas_to_csv_bytes(rows)
    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=respostas.csv"},
    )
