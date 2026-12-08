import uuid
import psycopg2.extras
from src.app.db import get_db
from src.app.data_classes.chave_pix import ChavePix

TIPO_CHAVE_ALIAS = {
    "celular": "telefone",
    "telefone": "telefone",
    "cpf": "cpf",
    "email": "email",
    "aleatoria": "aleatoria",
}


def listar_chaves_por_conta(id_conta: int) -> list[ChavePix]:
    """Busca todas as chaves PIX associadas a uma conta."""
    db = get_db()
    cursor = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    try:
        query = "SELECT * FROM chaves_pix WHERE id_conta = %s"
        cursor.execute(query, (id_conta,))
        resultados = cursor.fetchall()
        return [ChavePix(**row) for row in resultados]
    except Exception as e:
        print(f"Erro ao buscar chaves PIX: {e}", flush=True)
        return []
    finally:
        cursor.close()


def criar_chave_pix(id_conta: int, tipo_chave: str, valor_chave: str | None = None) -> dict:
    """Cria uma nova chave PIX para a conta, respeitando ck_tipo_chave_pix."""
    tipo_normalizado = TIPO_CHAVE_ALIAS.get((tipo_chave or "").strip().lower())
    if not tipo_normalizado:
        return {"sucesso": False, "mensagem": "Tipo de chave PIX inválido."}

    chave_final = str(uuid.uuid4()) if tipo_normalizado == "aleatoria" else valor_chave
    if not chave_final:
        return {"sucesso": False, "mensagem": "O valor da chave não pode ser vazio."}

    db = get_db()
    cursor = db.cursor()
    try:
        query = """
            INSERT INTO chaves_pix (chave, tipo, id_conta)
            VALUES (%s, %s, %s)
        """
        cursor.execute(query, (chave_final, tipo_normalizado, id_conta))
        db.commit()
        return {"sucesso": True, "mensagem": "Chave PIX cadastrada com sucesso!", "chave": chave_final}
    except Exception as e:
        db.rollback()
        print(f"Erro ao criar chave PIX: {e}", flush=True)
        return {"sucesso": False, "mensagem": f"Não foi possível cadastrar a chave PIX: {e}"}
    finally:
        cursor.close()


def excluir_chave_pix(id_chave: int, id_conta: int) -> dict:
    """Exclui uma chave PIX específica garantindo pertencimento à conta."""
    db = get_db()
    cursor = db.cursor()
    try:
        query = "DELETE FROM chaves_pix WHERE id = %s AND id_conta = %s"
        cursor.execute(query, (id_chave, id_conta))

        if cursor.rowcount == 0:
            db.rollback()
            return {"sucesso": False, "mensagem": "Chave não encontrada ou não pertence à sua conta."}

        db.commit()
        return {"sucesso": True, "mensagem": "Chave PIX excluída com sucesso!"}
    except Exception as e:
        db.rollback()
        print(f"Erro ao excluir chave PIX: {e}", flush=True)
        return {"sucesso": False, "mensagem": f"Erro ao excluir chave PIX: {e}"}
    finally:
        cursor.close()
