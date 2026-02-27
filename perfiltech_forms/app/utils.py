import html
import io
import json
import re
from datetime import datetime

import pandas as pd
from sqlalchemy import func
from weasyprint import HTML

from .models import Resposta


ALLOWED_FIELD_TYPES = {
    "texto_curto",
    "texto_longo",
    "numero",
    "data",
    "dropdown",
    "checkbox",
    "upload",
}


def sanitize_text(value: str | None) -> str:
    if value is None:
        return ""
    cleaned = re.sub(r"\s+", " ", value).strip()
    return html.escape(cleaned)


def parse_options(opcoes_json: str | None) -> list[str]:
    if not opcoes_json:
        return []
    try:
        parsed = json.loads(opcoes_json)
        if isinstance(parsed, list):
            return [str(item) for item in parsed]
    except json.JSONDecodeError:
        pass
    return []


def generate_protocol(last_id: int | None) -> str:
    year = datetime.utcnow().year
    sequence = (last_id or 0) + 1
    return f"PT-{year}-{sequence:06d}"


def dashboard_stats(db):
    total_formularios = db.query(func.count()).select_from(__import__("app.models", fromlist=["Formulario"]).Formulario).scalar()
    total_respostas = db.query(func.count()).select_from(Resposta).scalar()
    seven_days_ago = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    seven_days_ago = seven_days_ago.fromtimestamp(seven_days_ago.timestamp() - 7 * 24 * 60 * 60)
    respostas_ultimos_7_dias = (
        db.query(func.count())
        .select_from(Resposta)
        .filter(Resposta.data_resposta >= seven_days_ago)
        .scalar()
    )
    return {
        "total_formularios": total_formularios or 0,
        "total_respostas": total_respostas or 0,
        "respostas_ultimos_7_dias": respostas_ultimos_7_dias or 0,
    }


def respostas_to_csv_bytes(respostas: list[dict]) -> bytes:
    df = pd.DataFrame(respostas)
    out = io.StringIO()
    df.to_csv(out, index=False)
    return out.getvalue().encode("utf-8")


def html_to_pdf_bytes(html_content: str) -> bytes:
    return HTML(string=html_content).write_pdf()
