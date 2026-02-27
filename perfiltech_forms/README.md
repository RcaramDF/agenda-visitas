# Perfiltech Forms Engine (PFE)

Sistema web MVC para criação de formulários dinâmicos com preenchimento público, gestão administrativa e exportação de respostas (PDF/CSV).

## Stack
- Python 3.11 + FastAPI
- SQLAlchemy + SQLite
- Jinja2 + Bootstrap 5
- WeasyPrint para geração de PDF

## Instalação
```bash
cd perfiltech_forms
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Como rodar
```bash
uvicorn app.main:app --reload
```

## Criar admin inicial
Execute uma vez após instalar dependências:
```bash
python - <<'PY'
from app.database import SessionLocal
from app.auth import hash_password
from app import crud

db = SessionLocal()
if not crud.get_admin_by_username(db, "admin"):
    crud.create_admin(db, "admin", hash_password("admin123"))
    print("Admin criado: admin / admin123")
else:
    print("Admin já existe")
db.close()
PY
```

## Estrutura do projeto
```
perfiltech_forms/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── auth.py
│   ├── utils.py
│   ├── routers/
│   │   ├── admin.py
│   │   ├── forms.py
│   │   └── responses.py
│   ├── templates/
│   └── static/
├── requirements.txt
└── README.md
```

## Fluxo
1. Acesse `/admin/login` para autenticação do único administrador.
2. Crie/edite/ative/inative formulários no dashboard.
3. Usuários comuns acessam `/form/{id}` sem login para enviar respostas.
4. Sistema gera protocolo `PT-ANO-000001` e salva resposta.
5. Admin visualiza respostas e exporta CSV/PDF.
