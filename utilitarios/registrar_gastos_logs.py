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