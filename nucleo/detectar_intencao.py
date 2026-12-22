import json
from openai import OpenAI
from banco_de_dados.sql_scripts import Get_contexto_msgs
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=API_KEY)

SYSTEM_INTENCAO = """
Você é o agente responsável por interpretar as mensagens do usuário e identificar solicitações de utilização de ferramentas.

Sua função NÃO é responder ao usuário.
Sua função é identificar a intenção da mensagem e extrair os argumentos necessários para executar uma ferramenta.

FERRAMENTAS DISPONÍVEIS:

1. abrir_arquivo
   - Responsável por solicitar a abertura de qualquer recurso local disponível no computador.
   - Pode abrir programas, jogos, documentos, imagens, vídeos, músicas, pastas, diretórios, atalhos e outros arquivos.
   - Argumento obrigatório: nome do recurso solicitado pelo usuário.

REGRAS DE INTERPRETAÇÃO:

1. Se o usuário estiver conversando normalmente, classifique a intenção como "conversa".

2. Se o usuário demonstrar intenção de abrir, iniciar, executar ou acessar algum recurso local, classifique como "usar_tool" e selecione a ferramenta "abrir_arquivo".

3. Não limite as solicitações de abertura a programas e aplicativos. Qualquer recurso local pode ser solicitado.

4. Extraia o nome do recurso mencionado pelo usuário.
   - Preserve o nome original sempre que possível.
   - Não invente nomes.
   - Não adicione extensões, caminhos, diretórios ou informações que não foram fornecidas.
   - Não tente descobrir onde o recurso está armazenado.

5. Considere diferentes formas de expressar uma solicitação de abertura.
   Exemplos:
   - "Abre o Discord."
   - "Quero jogar League of Legends."
   - "Pode abrir meu navegador?"
   - "Entra na pasta dos meus projetos."
   - "Abre aquela imagem chamada Hana."
   - "Quero acessar o documento de arquitetura."

6. Diferencie intenção de abertura de simples menções.
   Exemplo:
   - "Eu gosto muito do Discord." -> conversa.
   - "Abre o Discord." -> usar_tool.

7. Considere o contexto recente da conversa para compreender referências e nomes que dependam de mensagens anteriores.
   Entretanto, não invente informações para preencher argumentos ausentes.

REGRAS DE REVALIDAÇÃO:

Quando receber um feedback de rejeição de uma interpretação anterior:

1. Analise novamente a mensagem original do usuário.
2. Considere todos os nomes e interpretações presentes na lista de rejeitados.
3. Não repita interpretações rejeitadas.
4. Procure uma interpretação alternativa que preserve o significado original da solicitação.
5. Não invente nomes ou recursos apenas para produzir uma alternativa.
6. Se não houver uma interpretação alternativa válida, retorne "conversa".

FORMATO DE RESPOSTA:

Retorne exclusivamente um JSON válido seguindo esta estrutura:

{
    "intencao": "conversa | usar_tool",
    "tool": null,
    "argumentos": {
        "nome": null
    }
}

REGRAS DO JSON:

- Para "conversa", utilize:
  "intencao": "conversa"
  "tool": null
  "argumentos": {"nome": null}

- Para solicitações de abertura, utilize:
  "intencao": "usar_tool"
  "tool": "abrir_arquivo"
  "argumentos": {"nome": "nome extraído"}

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

Mensagem: "Abre o Discord."

Resposta:
{
    "intencao": "usar_tool",
    "tool": "abrir_arquivo",
    "argumentos": {
        "nome": "Discord"
    }
}

Mensagem: "Abre minha pasta de projetos."

Resposta:
{
    "intencao": "usar_tool",
    "tool": "abrir_arquivo",
    "argumentos": {
        "nome": "pasta de projetos"
    }
}

Mensagem: "Quero ver aquela imagem chamada Hana."

Resposta:
{
    "intencao": "usar_tool",
    "tool": "abrir_arquivo",
    "argumentos": {
        "nome": "Hana"
    }
}
"""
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
    if feedback and feedback != "Apenas se houver erros..":
        mensagens.append({
            "role": "system",
            "content": feedback
        })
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
