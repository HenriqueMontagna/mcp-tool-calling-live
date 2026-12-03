"""Camada de dados local (SQLite) para a demo de Tool Calling e MCP."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "pedidos.db"

SEED_PEDIDOS = [
    ("PED-1001", "ana@email.com", "Ana Silva", "Notebook Pro 14", 5499.90, "em_transporte", "BR987654321SP"),
    ("PED-1002", "ana@email.com", "Ana Silva", "Mouse Ergonômico", 249.90, "entregue", "BR112233445SP"),
    ("PED-1003", "carlos@email.com", "Carlos Lima", "Teclado Mecânico", 489.00, "processando", None),
    ("PED-1004", "mariana@email.com", "Mariana Souza", "Monitor 27 4K", 2199.00, "cancelado", None),
]


def _conectar() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_banco() -> None:
    """Cria a tabela de pedidos e popula dados iniciais se estiver vazia."""
    with _conectar() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pedidos (
                codigo TEXT PRIMARY KEY,
                email_cliente TEXT NOT NULL,
                nome_cliente TEXT NOT NULL,
                item TEXT NOT NULL,
                valor REAL NOT NULL,
                status TEXT NOT NULL,
                rastreio TEXT
            )
            """
        )
        total = conn.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
        if total == 0:
            conn.executemany(
                """
                INSERT INTO pedidos (codigo, email_cliente, nome_cliente, item, valor, status, rastreio)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                SEED_PEDIDOS,
            )


def buscar_pedido(codigo: str) -> dict:
    """Retorna os detalhes de um pedido pelo código (ex.: PED-1001)."""
    inicializar_banco()
    with _conectar() as conn:
        row = conn.execute(
            "SELECT * FROM pedidos WHERE UPPER(codigo) = UPPER(?)",
            (codigo.strip(),),
        ).fetchone()
    if not row:
        return {"erro": f"Pedido '{codigo}' não encontrado."}
    return dict(row)


def listar_pedidos_cliente(email: str) -> list[dict]:
    """Lista todos os pedidos associados ao e-mail de um cliente."""
    inicializar_banco()
    with _conectar() as conn:
        rows = conn.execute(
            "SELECT * FROM pedidos WHERE LOWER(email_cliente) = LOWER(?)",
            (email.strip(),),
        ).fetchall()
    return [dict(r) for r in rows]


def cancelar_pedido(codigo: str, motivo: str) -> dict:
    """Cancela um pedido caso ainda esteja com status 'processando'."""
    inicializar_banco()
    pedido = buscar_pedido(codigo)
    if "erro" in pedido:
        return pedido

    if pedido["status"] != "processando":
        return {
            "sucesso": False,
            "codigo": pedido["codigo"],
            "status_atual": pedido["status"],
            "mensagem": "Somente pedidos com status 'processando' podem ser cancelados automaticamente.",
        }

    with _conectar() as conn:
        conn.execute(
            "UPDATE pedidos SET status = 'cancelado' WHERE UPPER(codigo) = UPPER(?)",
            (codigo.strip(),),
        )
    return {
        "sucesso": True,
        "codigo": pedido["codigo"],
        "status_atual": "cancelado",
        "motivo": motivo,
    }


if __name__ == "__main__":
    inicializar_banco()
    print(f"Banco inicializado em: {DB_PATH}")
    for p in listar_pedidos_cliente("ana@email.com"):
        print(" -", p)
