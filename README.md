<div align="center">

# FinTech Core Banking Platform (Flask + PostgreSQL)

**Layered relational banking web application built with Python 3.12, Flask, PostgreSQL 16 (PL/pgSQL stored procedures, JSONB audit triggers & views), PIX/TED transfers, and Docker Compose.**

[🇺🇸 English](#-english) · [🇧🇷 Português](#-português)

[![CI](https://img.shields.io/github/actions/workflow/status/Elton1466/fintech-core-banking-flask/ci.yml?style=flat-square&label=CI)](https://github.com/Elton1466/fintech-core-banking-flask/actions)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](#running-with-docker-compose-recommended)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

</div>

---

## 🇺🇸 English

### Problem & Solution

- **Problem:** Core banking workflows require strict relational integrity, atomic balance updates protected against race conditions, auditable customer changes, and clear separation between HTTP controllers, domain services, and SQL persistence.
- **Solution:** A full-stack FinTech web platform (`IFSP — Instituição Financeira de São Paulo`) structured into layered Flask Blueprints, domain services, dataclasses, and a normalized **PostgreSQL 16** schema featuring `SELECT ... FOR UPDATE` row-level locking, PL/pgSQL stored procedures (`realizar_saque`, `realizar_transferencia_interna`), a JSONB audit trigger (`tr_auditar_clientes`), and analytical SQL views (`view_extrato_cliente`, `view_clientes_gerencial`).

### Key Features

- **Multi-Step Account Onboarding & Authentication:** 4-step customer registration (personal data, address, financial profile, 6-digit PIN hashed with `werkzeug.security`), transactional atomic persistence across `clientes`, `telefones`, `enderecos`, and `contas`, plus hardened session cookies and generic login error handling.
- **PIX & TED Transfers with Two-Step PIN Authorization:** Instant PIX transfers (internal credit/debit + external transfers, R\$ 5,000 daily limit, automatic PIX key detection), TED transfers (business-hour & R\$ 10,000 daily limit validation), and account withdrawals powered by PostgreSQL stored procedures.
- **PIX Key Management & Statement View:** Register/delete CPF, e-mail, phone, and random UUID PIX keys with ownership checks; view chronological statements with formatted BRL amounts.
- **Relational Database Engineering:** Normalized 8-table schema (`schema.sql`), `CHECK` constraints, `JSONB` audit trail trigger on customer inserts/updates/deletes, and automated CI verification against a live PostgreSQL 16 instance.
- **Containerized Deployment:** Non-root Gunicorn Dockerfile + `docker-compose.yml` with automatic PostgreSQL schema bootstrap and `/health` endpoint.

### System Architecture

```mermaid
flowchart LR
    Browser[Web Client · Bootstrap + Jinja2] -->|HTTP Session| Flask[Flask Blueprints · home / auth / conta]
    Flask --> Services[Domain Services · PIX / TED / Cliente / Conta]
    Services --> Dataclasses[Typed Dataclasses]
    Services -->|psycopg2 · FOR UPDATE| PG[(PostgreSQL 16)]
    PG --> Procs[PL/pgSQL Procedures · Saque / Transferência]
    PG --> Triggers[JSONB Audit Trigger · log_auditoria]
    PG --> Views[SQL Views · Extrato & Gerencial]
```

### Project Structure

```text
fintech-core-banking-flask/
├── .github/workflows/ci.yml          # Ruff lint, Pytest, live PostgreSQL 16 schema test & Docker build
├── docs/
│   └── banking-system-documentation.pdf
├── src/app/
│   ├── __init__.py                   # App factory, BRL currency filter & /health endpoint
│   ├── db.py                         # Request-scoped PostgreSQL connection management
│   ├── data_classes/                 # Typed domain models (Cliente, Conta, PIX, TED, Movimentacao...)
│   ├── routes/                       # Flask Blueprints (home_routes, auth_routes, conta_routes)
│   ├── services/                     # Transactional banking business logic
│   ├── static/                       # Compressed images, CSS, JS & FAQ media
│   └── templates/                    # Public & restricted Jinja2 templates
├── tests/
│   └── test_banking_core.py          # Route, currency, PIX/TED & security unit tests
├── config.py                         # Environment-driven configuration (DATABASE_URL or POSTGRESQL_*)
├── docker-compose.yml                # Flask/Gunicorn + PostgreSQL 16 with auto schema.sql init
├── Dockerfile                        # Non-root Python 3.12-slim + Gunicorn container
├── pyproject.toml                    # Pytest & Ruff configuration
├── requirements.txt                  # Pinned runtime dependencies
├── run.py                            # Application entrypoint
├── schema.sql                        # Normalized PostgreSQL DDL, trigger, views, procedures & seeds
└── .env.example
```

### Getting Started

#### Running with Docker Compose (Recommended)
```bash
git clone https://github.com/Elton1466/fintech-core-banking-flask.git
cd fintech-core-banking-flask
cp .env.example .env
docker compose up --build
```
- **Web App:** `http://localhost:5000`
- **Health Check:** `http://localhost:5000/health`
- **PostgreSQL 16:** `localhost:5432` (auto-initialized with `schema.sql` and seeded professions)

#### Running Locally (Development & Tests)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest ruff

# Run linter and automated tests
ruff check config.py run.py src tests
pytest

# Configure .env pointing to your PostgreSQL database, apply schema.sql, then run:
python run.py
```

#### Deploying to Vercel (Serverless Flask + Neon/Supabase PostgreSQL)
1. Provision a free PostgreSQL 16 database on [Neon](https://neon.tech/) or [Supabase](https://supabase.com/) (or connect **Neon Postgres** directly via Vercel Storage).
2. Apply the schema once: `DATABASE_URL="postgresql://..." python init_db.py` (or run [`schema.sql`](schema.sql) in the Neon/Supabase SQL Editor).
3. Import this repository into Vercel (uses [`vercel.json`](vercel.json) + [`api/index.py`](api/index.py)) and configure `DATABASE_URL` (or `POSTGRES_URL`) and `SECRET_KEY` in Environment Variables.

### Academic Context & Contributors

Developed for the **Database Systems** (*Banco de Dados*) course in the B.Sc. in Information Systems program at **IFSP — Campus São Paulo**, in collaboration with:

- **João Gustavo dos Santos** — [GitHub (@joaogust)](https://github.com/joaogust) · [LinkedIn](https://www.linkedin.com/in/joao-gustavo-dos-santos/)
- **Andrey Gustavo Segantin dos Santos** — [GitHub (@AndreyGustavo267)](https://github.com/AndreyGustavo267) · [LinkedIn](https://linkedin.com/in/andrey-gustavo-s-dos-santos-6691a333a)
- **Elton Lima Araujo** — [GitHub (@Elton1466)](https://github.com/Elton1466) · [LinkedIn](https://www.linkedin.com/in/elton-lima-araujo/)

*Original academic team repository:* [joaogust/Sistema-Bancario](https://github.com/joaogust/Sistema-Bancario). Technical documentation is archived in [docs/banking-system-documentation.pdf](docs/banking-system-documentation.pdf). This portfolio edition preserves full team Git history while resolving SQL constraint/service mismatches (`PIX ENVIADO`/`PIX RECEBIDO`/`TED ENVIADA`/`telefone`), fixing service return contracts, compressing static media (~86% reduction), adding automated unit + live PostgreSQL 16 CI checks, Docker Compose orchestration, and bilingual documentation.

### AI Assistance Note

AI coding tools were used as a development assistant during codebase auditing, SQL/service bug remediation, test scaffolding, containerization, CI/CD setup, and bilingual documentation. All architectural decisions, code reviews, and validations were conducted and verified by the author.

### License & Contact

Licensed under the [MIT License](LICENSE).  
**Portfolio Maintainer:** Elton Lima Araujo · [LinkedIn](https://www.linkedin.com/in/elton-lima-araujo/) · [Email](mailto:eltonlimaaraujo@outlook.com) · [Portfolio](https://portfolio-elton-araujo.vercel.app/)

---

## 🇧🇷 Português

### Problema & Solução

- **Problema:** Operações bancárias exigem integridade relacional rigorosa, atualizações atômicas de saldo protegidas contra condições de corrida, rastreabilidade de alterações cadastrais e separação clara entre rotas HTTP, regras de negócio e persistência SQL.
- **Solução:** Plataforma web bancária em camadas (**IFSP — Instituição Financeira de São Paulo**) desenvolvida com **Python 3.12, Flask e PostgreSQL 16**, utilizando bloqueio de linha (`SELECT ... FOR UPDATE`), stored procedures em PL/pgSQL (`realizar_saque`, `realizar_transferencia_interna`), trigger de auditoria em `JSONB` (`log_auditoria`) e views gerenciais/extrato.

### Principais Funcionalidades

- **Abertura de Conta em 4 Etapas & Autenticação Segura:** Cadastro transacional cobrindo `clientes`, `telefones`, `enderecos` e `contas`, senha de 6 dígitos com hash `werkzeug.security`, cookies `HttpOnly`/`SameSite` e mensagens genéricas contra enumeração de CPF.
- **Transferências PIX, TED e Saques:** PIX interno/externo com validação de limite diário (R\$ 5.000,00), TED com validação de horário comercial e limite diário (R\$ 10.000,00), confirmação por senha em 2 etapas e saques via stored procedure no PostgreSQL.
- **Gestão de Chaves PIX & Extrato:** Cadastro e exclusão de chaves (CPF, e-mail, telefone e aleatória UUID) vinculadas à conta logada e visualização cronológica de movimentações.
- **Banco Relacional Robusto & CI:** Schema normalizado ([schema.sql](schema.sql)) validado automaticamente em CI contra um container **PostgreSQL 16** real (trigger de auditoria, procedures e views).

### Como Executar

```bash
# Via Docker Compose (Flask/Gunicorn + PostgreSQL 16 com schema.sql automático)
git clone https://github.com/Elton1466/fintech-core-banking-flask.git
cd fintech-core-banking-flask
cp .env.example .env
docker compose up --build
```
- **Aplicação Web:** `http://localhost:5000`
- **Health Check:** `http://localhost:5000/health`

```bash
# Testes automatizados e lint local
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest ruff
ruff check config.py run.py src tests
pytest
```

### Contexto Acadêmico & Equipe

Projeto desenvolvido para a disciplina **Banco de Dados** do Bacharelado em Sistemas de Informação no **IFSP — Campus São Paulo**, em conjunto com:

- **João Gustavo dos Santos** — [GitHub (@joaogust)](https://github.com/joaogust) · [LinkedIn](https://www.linkedin.com/in/joao-gustavo-dos-santos/)
- **Andrey Gustavo Segantin dos Santos** — [GitHub (@AndreyGustavo267)](https://github.com/AndreyGustavo267) · [LinkedIn](https://linkedin.com/in/andrey-gustavo-s-dos-santos-6691a333a)
- **Elton Lima Araujo** — [GitHub (@Elton1466)](https://github.com/Elton1466) · [LinkedIn](https://www.linkedin.com/in/elton-lima-araujo/)

*Repositório acadêmico original da equipe:* [joaogust/Sistema-Bancario](https://github.com/joaogust/Sistema-Bancario). Documentação completa disponível em [docs/banking-system-documentation.pdf](docs/banking-system-documentation.pdf).

### Nota sobre Uso de IA

Ferramentas de IA foram utilizadas como apoio na auditoria do código, correção de inconsistências entre serviços Python e constraints SQL, criação de testes automatizados, containerização, CI/CD e documentação bilíngue. Todas as decisões arquiteturais, revisões de código e validações foram conduzidas e verificadas pelo autor.

### Licença & Contato

Distribuído sob a licença [MIT](LICENSE).  
**Responsável pelo portfólio:** Elton Lima Araujo · [LinkedIn](https://www.linkedin.com/in/elton-lima-araujo/) · [E-mail](mailto:eltonlimaaraujo@outlook.com) · [Portfólio](https://portfolio-elton-araujo.vercel.app/)

---

<div align="center">

[↑ Back to Top / Voltar ao topo](#fintech-core-banking-platform-flask--postgresql)

</div>
