import json

def Recuperar_logs_operacao(limite=3):
    operacoes = []
    with open("logs/logs_operacoes.json", "r", encoding="utf-8") as arquivo:
        linhas = arquivo.readlines()

    for linha in reversed(linhas):
        logs_operacao = json.loads(linha)

        for log in logs_operacao:
            if log.startswith("Retorno da ferramenta:"):
                retorno = log.split("Retorno da ferramenta:", 1)[1].strip()

                try:
                    operacoes.append(json.loads(retorno))
                except json.JSONDecodeError:
                    continue

                if len(operacoes) >= limite:
                    return list(reversed(operacoes))

    return list(reversed(operacoes))

def Recuperar_logs_miniHana_episodica(limite=3):
    try:
        with open("logs/mini_Hana_episodicas_logs.json", "r", encoding="utf-8") as arquivo:
            linhas = arquivo.readlines()
    except FileNotFoundError:
        return []

    return [json.loads(linha) for linha in linhas[-limite:] if linha.strip()]

def Recuperar_logs_miniHana_semantica(limite=3):
    try:
        with open("logs/mini_Hana_semantica_logs.json", "r", encoding="utf-8") as arquivo:
            linhas = arquivo.readlines()
    except FileNotFoundError:
        return []

    return [json.loads(linha) for linha in linhas[-limite:] if linha.strip()]