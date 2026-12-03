# Live FIAP — MCP e Tool Calling na Prática

Projeto incremental mostrando a evolução do **Tool Calling acoplado** até o **MCP (Model Context Protocol)** com **Python**, **FastMCP** e **OpenRouter**.

## 1. Setup Rápido

```bash
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Edite `.env` e informe sua `OPENROUTER_API_KEY`.

## 2. Roteiro da Demonstração Ao Vivo

| Etapa | Comando | O que demonstrar |
| :--- | :--- | :--- |
| **01** | `python 01_tool_calling.py` | Loop clássico de Tool Calling: schema JSON manual + execução acoplada no cliente. |
| **02** | `mcp dev 02_mcp_server.py` | Sobe o **MCP Inspector** no navegador para testar `Tools`, `Resources` e `Prompts` visualmente. |
| **03** | Abrir `.vscode/mcp.json` | Conectar o mesmo MCP Server no VS Code Copilot Agent (escreve 1x, roda em qualquer host). |
| **04** | `python 03_mcp_client_agent.py` | Agente Python descobrindo tools via `list_tools()` e lendo `pedidos://politica-reembolso` dinamicamente. |

> **Dica para resetar o banco entre testes:** apague o arquivo `pedidos.db` e rode novamente — ele é recriado automaticamente com os 4 pedidos iniciais (`PED-1001` a `PED-1004`).
