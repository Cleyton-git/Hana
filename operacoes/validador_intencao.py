from operacoes.buscar_arquivos import Buscador_primario
from nucleo.detectar_intencao import Interpretar_intencao_LLM
from operacoes.embedding_aplicativos import Buscar_por_embedding_aplicativos

def Validar_abertura_aplicativo(msg, nome_aplicativo, cadeia_de_logs):
    caminho_final = None
    resultados_errados = []
    historico_tentativas = []

    cadeia_de_logs.append(
        "Iniciando a validação de abertura de aplicativos. "
        "A operação poderá realizar até 4 tentativas de interpretação e busca."
    )

    for tentativa_atual in range(1, 4):
        registro = {
            "tentativa": tentativa_atual,
            "nome_bruto_llm": nome_aplicativo,
            "resultado_busca": None,
            "resultado_embedding": None,
            "caminho_validado": None,
            "similaridade": None,
            "status": None,
            "erro": None
        }
        cadeia_de_logs.append(f"TENTATIVA {tentativa_atual}:")
        cadeia_de_logs.append(f"nome_bruto_llm: {nome_aplicativo}")

        if nome_aplicativo is None:
            registro["status"] = "FAIL"
            registro["erro"] = "Nenhum nome de aplicativo foi identificado."

            resultados_errados.append({
                "interpretacao": nome_aplicativo,
                "motivo": ("Nenhum nome de aplicativo foi identificado. "
                            "Analise novamente a mensagem original e tente extrair "
                            "um nome de aplicativo válido."
                            )
                    })
        elif any(nome_aplicativo == item["interpretacao"] for item in resultados_errados if item["interpretacao"] is not None):
            registro["status"] = "FAIL"
            registro["erro"] = "Interpretação já rejeitada anteriormente."

            resultados_errados.append({
                "interpretacao": nome_aplicativo,
                "motivo": ("Essa interpretação já foi rejeitada anteriormente. "
                            "Não repita esse nome e procure uma alternativa."
                        )
            })
        else:
            log, caminho = Buscador_primario(nome_aplicativo, cadeia_de_logs)
            registro["resultado_busca"] = log
            cadeia_de_logs.append(f"resultado_busca: {log}")
            if caminho is None:
                registro["status"] = "FAIL"
                registro["erro"] = "Nenhum caminho encontrado."

                resultados_errados.append({
                    "interpretacao": nome_aplicativo,
                    "motivo": (
                        "Os buscadores não encontraram nenhum caminho "
                        "para essa interpretação. Reanalise a mensagem "
                        "original e tente extrair outro nome."
                    )
                })

            else:
                log, resultados = Buscar_por_embedding_aplicativos(nome_aplicativo, caminho, cadeia_de_logs)

                registro["resultado_embedding"] = log

                if resultados:
                    melhor_candidato = resultados[0]

                    similaridade = melhor_candidato["similaridade"]
                    caminho_encontrado = melhor_candidato["caminho"]

                    registro["caminho_validado"] = caminho_encontrado
                    registro["similaridade"] = similaridade

                    if similaridade >= 60:
                        caminho_final = caminho_encontrado
                        registro["status"] = "SUCCESS"

                        cadeia_de_logs.append(
                            f"Validação aprovada na tentativa "
                            f"{tentativa_atual}/4. "
                            f"Caminho selecionado: '{caminho_final}'. "
                            f"Similaridade: {similaridade}%."
                        )

                    else:
                        registro["status"] = "FAIL"
                        registro["erro"] = (
                            f"Similaridade de {similaridade}%, "
                            "abaixo do mínimo de 60%."
                        )

                        resultados_errados.append({
                            "interpretacao": nome_aplicativo,
                            "motivo": (
                                "Nenhum dos caminhos encontrados atingiu "
                                "a similaridade mínima de 60%. Reanalise "
                                "a mensagem original e tente outra interpretação."
                            )
                        })

                else:
                    registro["status"] = "FAIL"
                    registro["erro"] = (
                        "A comparação por similaridade não retornou candidatos."
                    )

                    resultados_errados.append({
                        "interpretacao": nome_aplicativo,
                        "motivo": (
                            "A comparação por similaridade não retornou "
                            "candidatos. Tente outra interpretação."
                        )
                    })

        historico_tentativas.append(registro)

        if caminho_final is not None:
            break

        if tentativa_atual < 4:
            cadeia_de_logs.append(
                f"A tentativa {tentativa_atual} não foi bem-sucedida. "
                "Solicitando uma nova interpretação."
            )

            intencao = Revalidar_intencao(
                msg, cadeia_de_logs, resultados_errados
            )

            nome_aplicativo = intencao["argumentos"]["nome"]


    cadeia_de_logs.append(
        "========== RELATÓRIO DA OPERAÇÃO: ABRIR ARQUIVO =========="
    )
    cadeia_de_logs.append(f"SOLICITAÇÃO ORIGINAL: {msg}")
    cadeia_de_logs.append("HISTÓRICO DE TENTATIVAS:")

    for registro in historico_tentativas:
        cadeia_de_logs.append(
            f"""
TENTATIVA {registro['tentativa']}
nome_bruto_llm: {registro['nome_bruto_llm']}
resultado_busca: {registro['resultado_busca']}
resultado_embedding: {registro['resultado_embedding']}
caminho_validado: {registro['caminho_validado']}
similaridade: {registro['similaridade']}
status: {registro['status']}
erro: {registro['erro']}
"""
        )

    cadeia_de_logs.append(
        f"RESULTADO DA VALIDAÇÃO: "
        f"{'SUCCESS' if caminho_final is not None else 'FAIL'}"
    )

    return caminho_final


def Revalidar_intencao(msg, cadeia_de_logs, feedback):
    feedback = f"""
A interpretação anterior foi rejeitada pelo sistema.

LISTA DE NOMES REJEITADOS:
{feedback}

REGRAS OBRIGATÓRIAS:
- Não utilize nenhum nome presente na lista de rejeitados.
- Não repita nenhuma interpretação que tenha sido rejeitada.
- Procure uma interpretação alternativa para a mensagem original.
- Preserve o significado da solicitação do usuário.

Retorne somente uma intenção válida conforme o formato definido.
"""
    return Interpretar_intencao_LLM(msg, cadeia_de_logs, feedback)
