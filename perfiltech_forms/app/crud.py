import json
from datetime import datetime, timedelta

from sqlalchemy.orm import Session, joinedload

from .models import Admin, Campo, Formulario, Resposta, RespostaDetalhe
from .utils import generate_protocol, sanitize_text


def create_admin(db: Session, username: str, password_hash: str) -> Admin:
    admin = Admin(username=username, password_hash=password_hash)
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


def get_admin_by_username(db: Session, username: str) -> Admin | None:
    return db.query(Admin).filter(Admin.username == username).first()


def list_forms(db: Session):
    return db.query(Formulario).order_by(Formulario.data_criacao.desc()).all()


def get_form(db: Session, form_id: int):
    return (
        db.query(Formulario)
        .options(joinedload(Formulario.campos))
        .filter(Formulario.id == form_id)
        .first()
    )


def create_form(db: Session, nome: str, descricao: str, versao: str, status: bool, campos_data: list[dict]):
    form = Formulario(nome=sanitize_text(nome), descricao=sanitize_text(descricao), versao=sanitize_text(versao), status=status)
    db.add(form)
    db.flush()

    for idx, campo_data in enumerate(campos_data):
        campo = Campo(
            formulario_id=form.id,
            label=sanitize_text(campo_data.get("label")),
            tipo=campo_data.get("tipo"),
            obrigatorio=bool(campo_data.get("obrigatorio", False)),
            ordem=int(campo_data.get("ordem", idx)),
            opcoes_json=campo_data.get("opcoes_json") or None,
        )
        db.add(campo)

    db.commit()
    db.refresh(form)
    return form


def update_form(db: Session, form: Formulario, nome: str, descricao: str, versao: str, status: bool, campos_data: list[dict]):
    form.nome = sanitize_text(nome)
    form.descricao = sanitize_text(descricao)
    form.versao = sanitize_text(versao)
    form.status = status

    db.query(Campo).filter(Campo.formulario_id == form.id).delete()
    db.flush()

    for idx, campo_data in enumerate(campos_data):
        db.add(
            Campo(
                formulario_id=form.id,
                label=sanitize_text(campo_data.get("label")),
                tipo=campo_data.get("tipo"),
                obrigatorio=bool(campo_data.get("obrigatorio", False)),
                ordem=int(campo_data.get("ordem", idx)),
                opcoes_json=campo_data.get("opcoes_json") or None,
            )
        )

    db.commit()
    db.refresh(form)
    return form


def delete_form(db: Session, form: Formulario):
    db.delete(form)
    db.commit()


def create_response(db: Session, formulario: Formulario, solicitante: str, answers: dict[int, str]):
    last_response = db.query(Resposta).order_by(Resposta.id.desc()).first()
    protocolo = generate_protocol(last_response.id if last_response else None)
    resposta = Resposta(formulario_id=formulario.id, solicitante=sanitize_text(solicitante), protocolo=protocolo)
    db.add(resposta)
    db.flush()

    for campo in formulario.campos:
        valor = sanitize_text(answers.get(campo.id, ""))
        detalhe = RespostaDetalhe(resposta_id=resposta.id, campo_id=campo.id, valor=valor)
        db.add(detalhe)

    db.commit()
    db.refresh(resposta)
    return resposta


def list_responses(db: Session, form_id: int | None = None):
    query = db.query(Resposta).options(joinedload(Resposta.formulario)).order_by(Resposta.data_resposta.desc())
    if form_id:
        query = query.filter(Resposta.formulario_id == form_id)
    return query.all()


def get_response(db: Session, response_id: int):
    return (
        db.query(Resposta)
        .options(joinedload(Resposta.detalhes).joinedload(RespostaDetalhe.campo), joinedload(Resposta.formulario))
        .filter(Resposta.id == response_id)
        .first()
    )


def dashboard_data(db: Session):
    total_formularios = db.query(Formulario).count()
    total_respostas = db.query(Resposta).count()
    cutoff = datetime.utcnow() - timedelta(days=7)
    respostas_ultimos_7_dias = db.query(Resposta).filter(Resposta.data_resposta >= cutoff).count()
    return {
        "total_formularios": total_formularios,
        "total_respostas": total_respostas,
        "respostas_ultimos_7_dias": respostas_ultimos_7_dias,
    }


def responses_for_csv(db: Session):
    items = []
    respostas = (
        db.query(Resposta)
        .options(joinedload(Resposta.formulario), joinedload(Resposta.detalhes).joinedload(RespostaDetalhe.campo))
        .all()
    )
    for resposta in respostas:
        base = {
            "resposta_id": resposta.id,
            "protocolo": resposta.protocolo,
            "formulario": resposta.formulario.nome,
            "solicitante": resposta.solicitante,
            "data_resposta": resposta.data_resposta.isoformat(),
        }
        for detalhe in resposta.detalhes:
            key = detalhe.campo.label if detalhe.campo else f"campo_{detalhe.campo_id}"
            base[key] = detalhe.valor
        items.append(base)
    return items
