import json

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .. import crud
from ..auth import generate_csrf_token, get_current_admin, validate_csrf, verify_password
from ..database import get_db
from ..models import Formulario
from ..utils import ALLOWED_FIELD_TYPES

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/login")
def login_page(request: Request):
    csrf_token = generate_csrf_token(request)
    return templates.TemplateResponse("login.html", {"request": request, "csrf_token": csrf_token})


@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), csrf_token: str = Form(...), db: Session = Depends(get_db)):
    validate_csrf(request, csrf_token)
    admin = crud.get_admin_by_username(db, username)
    if not admin or not verify_password(password, admin.password_hash):
        new_token = generate_csrf_token(request)
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Credenciais inválidas", "csrf_token": new_token},
            status_code=400,
        )

    request.session["admin_id"] = admin.id
    return RedirectResponse(url="/admin/dashboard", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/admin/login", status_code=303)


@router.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    stats = crud.dashboard_data(db)
    forms = crud.list_forms(db)
    csrf_token = generate_csrf_token(request)
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "stats": stats, "forms": forms, "csrf_token": csrf_token},
    )


@router.get("/forms/create")
def create_form_page(request: Request, _=Depends(get_current_admin)):
    csrf_token = generate_csrf_token(request)
    return templates.TemplateResponse(
        "create_form.html",
        {"request": request, "tipos": sorted(ALLOWED_FIELD_TYPES), "csrf_token": csrf_token},
    )


@router.post("/forms/create")
def create_form(
    request: Request,
    nome: str = Form(...),
    descricao: str = Form(""),
    versao: str = Form("1.0"),
    status: bool = Form(False),
    campos_json: str = Form("[]"),
    csrf_token: str = Form(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    validate_csrf(request, csrf_token)
    campos_data = json.loads(campos_json)
    for campo in campos_data:
        if campo.get("tipo") not in ALLOWED_FIELD_TYPES:
            return RedirectResponse(url="/admin/forms/create", status_code=303)
    crud.create_form(db, nome, descricao, versao, status, campos_data)
    return RedirectResponse(url="/admin/dashboard", status_code=303)


@router.get("/forms/{form_id}/edit")
def edit_form_page(form_id: int, request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    form = crud.get_form(db, form_id)
    if not form:
        return RedirectResponse(url="/admin/dashboard", status_code=303)
    csrf_token = generate_csrf_token(request)
    return templates.TemplateResponse(
        "edit_form.html",
        {
            "request": request,
            "formulario": form,
            "tipos": sorted(ALLOWED_FIELD_TYPES),
            "csrf_token": csrf_token,
        },
    )


@router.post("/forms/{form_id}/edit")
def edit_form(
    form_id: int,
    request: Request,
    nome: str = Form(...),
    descricao: str = Form(""),
    versao: str = Form("1.0"),
    status: bool = Form(False),
    campos_json: str = Form("[]"),
    csrf_token: str = Form(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    validate_csrf(request, csrf_token)
    form = crud.get_form(db, form_id)
    if not form:
        return RedirectResponse(url="/admin/dashboard", status_code=303)
    campos_data = json.loads(campos_json)
    for campo in campos_data:
        if campo.get("tipo") not in ALLOWED_FIELD_TYPES:
            return RedirectResponse(url=f"/admin/forms/{form_id}/edit", status_code=303)
    crud.update_form(db, form, nome, descricao, versao, status, campos_data)
    return RedirectResponse(url="/admin/dashboard", status_code=303)


@router.post("/forms/{form_id}/delete")
def delete_form(form_id: int, request: Request, csrf_token: str = Form(...), db: Session = Depends(get_db), _=Depends(get_current_admin)):
    validate_csrf(request, csrf_token)
    form = db.query(Formulario).filter(Formulario.id == form_id).first()
    if form:
        crud.delete_form(db, form)
    return RedirectResponse(url="/admin/dashboard", status_code=303)


@router.post("/forms/{form_id}/toggle")
def toggle_form(form_id: int, request: Request, csrf_token: str = Form(...), db: Session = Depends(get_db), _=Depends(get_current_admin)):
    validate_csrf(request, csrf_token)
    form = db.query(Formulario).filter(Formulario.id == form_id).first()
    if form:
        form.status = not form.status
        db.commit()
    return RedirectResponse(url="/admin/dashboard", status_code=303)
