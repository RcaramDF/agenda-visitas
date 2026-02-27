from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..utils import parse_options

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.get("/form/{form_id}")
def fill_form_page(form_id: int, request: Request, db: Session = Depends(get_db)):
    form = crud.get_form(db, form_id)
    if not form or not form.status:
        return templates.TemplateResponse("confirmation.html", {"request": request, "message": "Formulário indisponível"}, status_code=404)
    ordered_fields = sorted(form.campos, key=lambda c: c.ordem)
    return templates.TemplateResponse(
        "fill_form.html",
        {"request": request, "formulario": form, "campos": ordered_fields, "parse_options": parse_options},
    )


@router.post("/form/{form_id}")
async def submit_form(
    form_id: int,
    request: Request,
    solicitante: str = Form(...),
    db: Session = Depends(get_db),
):
    form = crud.get_form(db, form_id)
    if not form or not form.status:
        return templates.TemplateResponse("confirmation.html", {"request": request, "message": "Formulário indisponível"}, status_code=404)

    form_data = await request.form()
    answers = {}
    errors = []

    for campo in sorted(form.campos, key=lambda c: c.ordem):
        value = form_data.get(f"campo_{campo.id}")
        if isinstance(value, UploadFile):
            if value.filename:
                destination = UPLOAD_DIR / value.filename
                destination.write_bytes(await value.read())
                value = str(destination)
            else:
                value = ""

        value = (value or "") if not isinstance(value, list) else ",".join(value)
        if campo.obrigatorio and not value:
            errors.append(f"O campo '{campo.label}' é obrigatório")
        answers[campo.id] = value

    if not solicitante.strip():
        errors.append("Solicitante é obrigatório")

    if errors:
        return templates.TemplateResponse(
            "fill_form.html",
            {
                "request": request,
                "formulario": form,
                "campos": sorted(form.campos, key=lambda c: c.ordem),
                "errors": errors,
                "parse_options": parse_options,
            },
            status_code=400,
        )

    resposta = crud.create_response(db, form, solicitante, answers)
    return RedirectResponse(url=f"/confirmation/{resposta.id}", status_code=303)


@router.get("/confirmation/{response_id}")
def confirmation(response_id: int, request: Request, db: Session = Depends(get_db)):
    resposta = crud.get_response(db, response_id)
    if not resposta:
        return templates.TemplateResponse("confirmation.html", {"request": request, "message": "Resposta não encontrada"}, status_code=404)
    return templates.TemplateResponse(
        "confirmation.html",
        {"request": request, "resposta": resposta},
    )
