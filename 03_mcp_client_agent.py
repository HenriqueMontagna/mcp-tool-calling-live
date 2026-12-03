"""Etapa 03: Agente Python conectado ao MCP Server (descoberta dinâmica + OpenRouter)."""

import asyncio
import json
import os
import sys
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

load_dotenv()

llm = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")


def mcp_tools_para_openai(mcp_tools) -> list[dict]:
    """Converte dinamicamente o catálogo de tools do MCP para o formato OpenAI/OpenRouter."""
    return [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema,
            },
        }
        for tool in mcp_tools
    ]


async def executar_agente(pergunta: str) -> None:
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["02_mcp_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Descoberta dinâmica: zero schemas hardcoded neste arquivo!
            tools_resp = await session.list_tools()
            resources_resp = await session.list_resources()
            openai_tools = mcp_tools_para_openai(tools_resp.tools)

            print("[MCP] Tools descobertas:", [t.name for t in tools_resp.tools])
            print("[MCP] Resources disponíveis:", [str(r.uri) for r in resources_resp.resources])

            # Carregando o Resource de política no contexto do sistema
            politica = await session.read_resource("pedidos://politica-reembolso")
            texto_politica = politica.contents[0].text

            mensagens = [
                {
                    "role": "system",
                    "content": (
                        "Você é um assistente de suporte. Use as tools descobertas via MCP.\n\n"
                        f"{texto_politica}"
                    ),
                },
                {"role": "user", "content": pergunta},
            ]

            while True:
                resposta = llm.chat.completions.create(
                    model=MODEL,
                    messages=mensagens,
                    tools=openai_tools,
                )
                msg = resposta.choices[0].message
                mensagens.append(msg)

                if not msg.tool_calls:
                    print(f"\nAssistente: {msg.content}")
                    break

                for call in msg.tool_calls:
                    nome = call.function.name
                    args = json.loads(call.function.arguments)
                    print(f"  [LLM -> MCP] {nome}({args})")

                    resultado = await session.call_tool(nome, arguments=args)
                    texto_resultado = "\n".join(
                        bloco.text for bloco in resultado.content if hasattr(bloco, "text")
                    )
                    print(f"  [MCP -> LLM] {texto_resultado}")

                    mensagens.append(
                        {
                            "role": "tool",
                            "tool_call_id": call.id,
                            "content": texto_resultado,
                        }
                    )


if __name__ == "__main__":
    pergunta_demo = (
        "Liste os pedidos da cliente ana@email.com e me diga se ela pode cancelar "
        "o pedido PED-1001 agora segundo a política da loja."
    )
    print(f"Usuário: {pergunta_demo}\n")
    asyncio.run(executar_agente(pergunta_demo))
