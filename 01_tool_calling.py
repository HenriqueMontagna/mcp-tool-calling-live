"""Etapa 01: Tool Calling tradicional (acoplado) usando OpenRouter."""

import json
import os
from dotenv import load_dotenv
from openai import OpenAI

import database

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

# 1. Contrato manual: precisamos escrever e manter o JSON Schema na mão
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "buscar_pedido",
            "description": "Busca os detalhes, status e rastreio de um pedido pelo código.",
            "parameters": {
                "type": "object",
                "properties": {
                    "codigo": {
                        "type": "string",
                        "description": "Código do pedido, ex.: PED-1001",
                    }
                },
                "required": ["codigo"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancelar_pedido",
            "description": "Cancela um pedido se ele ainda estiver em status 'processando'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "codigo": {"type": "string", "description": "Código do pedido"},
                    "motivo": {"type": "string", "description": "Motivo do cancelamento"},
                },
                "required": ["codigo", "motivo"],
            },
        },
    },
]

# 2. Mapa local de execução (acoplado ao domínio dentro do cliente)
FUNCOES_LOCAIS = {
    "buscar_pedido": database.buscar_pedido,
    "cancelar_pedido": database.cancelar_pedido,
}


def perguntar_ao_assistente(pergunta: str) -> str:
    mensagens = [
        {
            "role": "system",
            "content": "Você é um assistente de suporte de e-commerce. Use as ferramentas para consultar ou alterar pedidos.",
        },
        {"role": "user", "content": pergunta},
    ]

    while True:
        resposta = client.chat.completions.create(
            model=MODEL,
            messages=mensagens,
            tools=TOOLS,
        )
        msg = resposta.choices[0].message
        mensagens.append(msg)

        # Se o modelo não pediu nenhuma tool, temos a resposta final
        if not msg.tool_calls:
            return msg.content or ""

        # O LLM NÃO executa código: ele devolve a intenção + argumentos em JSON
        for call in msg.tool_calls:
            nome = call.function.name
            args = json.loads(call.function.arguments)
            print(f"  [LLM -> Tool] {nome}({args})")

            resultado = FUNCOES_LOCAIS[nome](**args)
            print(f"  [App -> LLM]  {resultado}")

            mensagens.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(resultado, ensure_ascii=False),
                }
            )


if __name__ == "__main__":
    database.inicializar_banco()
    pergunta = "Qual o status do pedido PED-1001 e já dá pra cancelar o PED-1003 porque comprei errado?"
    print(f"Usuário: {pergunta}\n")
    resposta_final = perguntar_ao_assistente(pergunta)
    print(f"\nAssistente: {resposta_final}")
