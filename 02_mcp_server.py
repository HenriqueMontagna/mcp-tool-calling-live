"""Etapa 02: Mesmo domínio exposto como um MCP Server reutilizável (FastMCP)."""

from mcp.server.fastmcp import FastMCP

import database

mcp = FastMCP("suporte-pedidos")


# --- TOOLS (ações executáveis pelo modelo) ---

@mcp.tool()
def buscar_pedido(codigo: str) -> dict:
    """Busca detalhes, status e código de rastreio de um pedido (ex.: PED-1001)."""
    return database.buscar_pedido(codigo)


@mcp.tool()
def listar_pedidos_cliente(email: str) -> list[dict]:
    """Lista todos os pedidos de um cliente a partir do seu e-mail."""
    return database.listar_pedidos_cliente(email)


@mcp.tool()
def cancelar_pedido(codigo: str, motivo: str) -> dict:
    """Cancela um pedido caso ele ainda esteja com status 'processando'."""
    return database.cancelar_pedido(codigo, motivo)


# --- RESOURCE (dados/contexto somente leitura) ---

@mcp.resource("pedidos://politica-reembolso")
def politica_reembolso() -> str:
    """Política oficial de cancelamento e reembolso da loja."""
    return (
        "Política de Reembolso:\n"
        "1. Pedidos 'processando' podem ser cancelados imediatamente.\n"
        "2. Pedidos 'em_transporte' devem aguardar entrega para abertura de devolução (7 dias).\n"
        "3. Estorno em cartão leva até 2 faturas; PIX em até 24h úteis."
    )


# --- PROMPT (template reutilizável de atendimento) ---

@mcp.prompt()
def triagem_suporte(codigo_pedido: str) -> str:
    """Gera um roteiro estruturado de triagem para um pedido específico."""
    return (
        f"Consulte o pedido {codigo_pedido}, verifique o status atual, "
        "aplique a política de reembolso e responda ao cliente de forma empática e objetiva."
    )


if __name__ == "__main__":
    database.inicializar_banco()
    # Transporte padrão: stdio (ideal para execução local, CLI, IDEs e agentes)
    mcp.run(transport="stdio")
