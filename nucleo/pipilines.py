from nucleo.personalidade import Personalidade
from banco_de_dados.sql_scripts import Get_contexto_msgs
from operacoes.validador_intencao import Validar_abertura_aplicativo
from operacoes.abrir_arquivos import Abrir_arquivos
from utilitarios.salvar_logs import Salvar_logs_operacoes
from utilitarios.recuperar_logs import Recuperar_logs_operacao
from utilitarios.recuperar_logs import Recuperar_logs_miniHana_episodica, Recuperar_logs_miniHana_semantica
from memoria.memoria import memory, USER_ID

def Criador_prompt(intencao, msg, cadeia_de_logs):
    if intencao['intencao'] == "conversa":
        Hana_prompt = Criador_Hana_prompt(msg)
        Hana_prompt.append({ "role": "user", "content": msg})
        cadeia_de_logs.append(
            "O sistema inseriu a mensagem do usuario no prompt da Hana"
            f"Mensagem: {msg}")
    elif intencao['intencao'] == "usar_tool":
        nome_aplicativo = intencao['argumentos']['nome']
        Hana_prompt = Criador_aplicativo_prompt(msg, nome_aplicativo, cadeia_de_logs)
        indice_inicio = cadeia_de_logs.index("INÍCIO DA OPERAÇÃO: ABRIR ARQUIVO")
        logs_operacao = cadeia_de_logs[indice_inicio:]
        Hana_prompt.append({
    "role": "system",
    "content": f"""
### CADEIA DE LOGS DA OPERAÇÃO

{chr(10).join(logs_operacao)}

Utilize os registros para compreender o que aconteceu durante a operação e comunicar o resultado ao usuário de forma natural.
Não reproduza os logs literalmente.
"""
})
        Salvar_logs_operacoes(logs_operacao)
    elif intencao['intencao'] == "repetir_ultima_acao":
        Hana_prompt = Criador_Hana_prompt(msg)
        operacao = Recuperar_logs_operacao(1)
        caminho = operacao[0]["resultado"]["caminho_executado"] 
        response = Abrir_arquivos(caminho)
        Hana_prompt.append({"role": "system", "content": response['resumo']})
    return Hana_prompt

def Criador_aplicativo_prompt(msg, nome_aplicativo, cadeia_de_logs):
    cadeia_de_logs.append("INÍCIO DA OPERAÇÃO: ABRIR ARQUIVO")
    Hana_prompt = Criador_Hana_prompt(msg)
    Hana_prompt.append({"role": "system", "content": "Uma operação para abrir um arquivo ou aplicativo foi iniciada."})
    caminho_aplicativo = Validar_abertura_aplicativo(msg, nome_aplicativo, cadeia_de_logs)
    response = Abrir_arquivos(caminho_aplicativo)
    
    if response['status'] == "not found":
        # Sistema de indexação em thread aqui
        cadeia_de_logs.append("arquivo_aberto: Não")
        cadeia_de_logs.append("caminho_executado: Nenhum")
        cadeia_de_logs.append("status_execucao: FAIL")
        cadeia_de_logs.append("erro_execucao: Nenhum caminho validado.")
    elif response["status"] == "success":
        cadeia_de_logs.append("arquivo_aberto: Sim")
        cadeia_de_logs.append(f"caminho_executado: {caminho_aplicativo}")
        cadeia_de_logs.append("status_execucao: SUCCESS")
        cadeia_de_logs.append("erro_execucao: Nenhum")
    elif response["status"] == "error":
        cadeia_de_logs.append("arquivo_aberto: Não")
        cadeia_de_logs.append(f"caminho_executado: {caminho_aplicativo}")
        cadeia_de_logs.append("status_execucao: FAIL")
        cadeia_de_logs.append(f"erro_execucao: {response}")
    
    cadeia_de_logs.append(f"Retorno da ferramenta: {response['resumo']}")
    
    Hana_prompt.append({"role": "system", "content": response['resumo']})
    return Hana_prompt
        
def Criador_Hana_prompt(msg):
    Hana_personalidade = Personalidade()
    Hana_contexto = Get_contexto_msgs(limit=10) 
    Hana_contexto_operacional = Recuperar_logs_operacao(3)
    memorias = memory.get_all(user_id=USER_ID).get("results", [])
    Hana_contexto_memorias_episodicas = Recuperar_logs_miniHana_episodica(3)
    Hana_contexto_memorias_semanticas = Recuperar_logs_miniHana_semantica(3)

    resultados = memory.search(
        query=msg,
        user_id=USER_ID,
        limit=5
    )
    memorias = [
        resultado["memory"]
        for resultado in resultados.get("results", [])
    ]
    
    Hana = [
    {
        "role": "system",
        "content": f"""
### PERSONALIDADE DA HANA
{Hana_personalidade}

### CONTEXTO_ATUAL 
ULTIMAS 10 MENSAGENS 
{Hana_contexto} 

### MEMÓRIAS RELEVANTES RECUPERADAS
As 5 memórias mais semelhantes à mensagem atual, recuperadas por busca semântica.
Use-as como contexto complementar para interpretar a conversa:
{memorias}

### CONTEXTO SISTEMA DE ABERTURA
ULTIMAS 3 OPERAÇÕES 
{Hana_contexto_operacional}

### CONTEXTO SISTEMA DE MEMORIAS
ULTIMAS 3 OPERAÇÕES MINI_HANA EPISODICA
{Hana_contexto_memorias_episodicas}

ULTIMAS 3 OPERAÇÕES MINI_HANA SEMANTICA
{Hana_contexto_memorias_semanticas}
"""
    }
]
    return Hana

    
