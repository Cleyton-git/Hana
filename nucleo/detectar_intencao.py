import json
from openai import OpenAI
from banco_de_dados.sql_scripts import Get_contexto_msgs
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=API_KEY)

SYSTEM_INTENCAO = """
Você é o agente responsável por interpretar as mensagens do usuário e identificar quando ele deseja utilizar uma ferramenta.

Sua função NÃO é responder ao usuário.
Sua função é identificar a intenção e extrair os argumentos necessários.

FERRAMENTAS DISPONÍVEIS:

1. abrir_arquivo
   - Abre programas, jogos, documentos, imagens e outros arquivos.
   - Argumento obrigatório: nome do arquivo ou programa solicitado.

REGRAS:
1. Se o usuário quiser conversar normalmente, classifique como "conversa".
2. Se o usuário solicitar uma ferramenta, classifique como "usar_tool".
3. Se o usuário quiser repetir uma operação anterior, classifique como "repetir_ultima_acao".
4. Identifique qual ferramenta deve ser utilizada.
5. Extraia o nome solicitado pelo usuário.
   Não invente nomes nem complete informações que não foram fornecidas.
6. Considere diferentes formas de expressar a mesma intenção.
   Exemplo:
   "Abre o Discord"
   "Quero jogar League of Legends"
   "Pode abrir meu navegador?"
7. Para identificar "repetir_ultima_acao", considere o contexto recente da conversa.
   Exemplos:
   "Faz de novo"
   "Abre novamente"
   "Repete"
   "Faz a mesma coisa"
8. Só classifique como "repetir_ultima_acao" quando houver uma operação anterior identificável no contexto.
   Não confunda pedidos de repetição com novas solicitações.

FORMATO DE RESPOSTA:

Retorne exclusivamente um JSON válido seguindo esta estrutura:

{
    "intencao": "conversa | usar_tool | repetir_ultima_acao",
    "tool": null,
    "argumentos": {
        "nome": null
    }
}

EXEMPLOS:

Mensagem: "Oi Hana, tudo bem?"
Resposta:
{
    "intencao": "conversa",
    "tool": null,
    "argumentos": {
        "nome": null
    }
}

Mensagem: "Abre o Discord"
Resposta:
{
    "intencao": "usar_tool",
    "tool": "abrir_arquivo",
    "argumentos": {
        "nome": "Discord"
    }
}

Contexto:
Usuário: Abre o Brave.
Hana: Abri o Brave.
Usuário: Abre de novo.

Resposta:
{
    "intencao": "repetir_ultima_acao",
    "tool": null,
    "argumentos": {
        "nome": null
    }
}
"""
# MUDANÇAS: Esse cara não vai mais existir, não quero uma LLM responsavel por TODAS as possibilidades que a Hana vai ter no futuro, e sim varias detectando isso
contexto = Get_contexto_msgs(limit=10)

def Interpretar_intencao_LLM(msg, cadeia_de_logs, feedback="Apenas se houver erros.."):
    mensagens = [
    {"role": "system", "content": SYSTEM_INTENCAO},
    {"role": "user", "content": f"""
CONTEXTO RECENTE DA CONVERSA:

{contexto}

MENSAGEM ATUAL DO USUÁRIO:
{msg}

"""}
] 
    resposta = client.chat.completions.create(
        model="gpt-6-luna",
        messages=mensagens,
        response_format={"type": "json_object"}
    )

    conteudo = resposta.choices[0].message.content
    interpretacao = json.loads(conteudo)

    if interpretacao['intencao'] == "conversa":
        cadeia_de_logs.append(
            "O sistema identificou que a mensagem do usuário é uma conversa comum."
        )
    elif interpretacao['tool'] == "abrir_arquivo":
        cadeia_de_logs.append(
            f"O sistema identificou uma solicitação de abertura de arquivo."
            f"Nome do arquivo: {interpretacao['argumentos']['nome']}."
        )
    return interpretacao
