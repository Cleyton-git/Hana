import json

def Salvar_logs_operacoes(logs_operacao):
    with open("logs/logs_operacoes.json", "a", encoding="utf-8") as arquivo:
        json.dump(logs_operacao, arquivo, ensure_ascii=False)
        arquivo.write("\n")

def Salvar_cadeia_de_logs(cadeia_de_logs):
    with open("logs/cadeia_de_logs.json", "a", encoding="utf-8") as arquivo:
        json.dump(cadeia_de_logs, arquivo, ensure_ascii=False)
        arquivo.write("\n")

def Salvar_tokens_logs(resposta):
    with open("logs/tokens_logs.json", "a", encoding="utf-8") as arquivo:
        dicionario = {"tokens": 
                        {"entrada": resposta.usage.prompt_tokens,
                         "saida": resposta.usage.completion_tokens,
                         "total": resposta.usage.total_tokens
                        }
                    }
        json.dump(dicionario, arquivo, ensure_ascii=False)
        arquivo.write("\n")
            
def Salvar_perfil(memoria):
    with open("banco_de_dados/perfil.json", "a", encoding="utf-8") as arquivo:
        json.dump({"memory": memoria}, arquivo, ensure_ascii=False)
        arquivo.write("\n")

def Salvar_miniHana_episodica_logs(resposta):
    dados = json.loads(resposta) if isinstance(resposta, str) else resposta

    with open("logs/mini_Hana_episodicas_logs.json", "a", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False)
        arquivo.write("\n")

def Salvar_miniHana_semantica_logs(resposta):
    dados = json.loads(resposta) if isinstance(resposta, str) else resposta

    with open("logs/mini_Hana_semantica_logs.json", "a", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False)
        arquivo.write("\n")
    
