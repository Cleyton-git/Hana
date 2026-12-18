from utilitarios.registrador_erros import Registrar_erro
from openai import OpenAI
import os
import math

client = OpenAI()

def Buscar_por_embedding_aplicativos(nome_aplicativo, resposta_buscador, cadeia_de_logs):
    try:
        candidatos = []
        for caminho in resposta_buscador:
            nome_exe = os.path.splitext(os.path.basename(caminho))[0]

            candidatos.append({
                "nome": nome_exe.lower().strip(),
                "caminho": caminho
            })

        if not candidatos:
            return "Nenhum candidato disponível para comparação por similaridade.", []

        nomes = [candidato["nome"] for candidato in candidatos]

        resposta = client.embeddings.create(
            model="text-embedding-3-small",
            input=[nome_aplicativo] + nomes
        )

        embeddings = [item.embedding for item in resposta.data]

        embedding_solicitado = embeddings[0]

        for candidato, embedding in zip(candidatos, embeddings[1:]):
            produto_escalar = sum(
                a * b for a, b in zip(embedding_solicitado, embedding)
            )

            norma_a = math.sqrt(sum(a * a for a in embedding_solicitado))
            norma_b = math.sqrt(sum(b * b for b in embedding))

            similaridade = produto_escalar / (norma_a * norma_b)

            candidato["similaridade"] = round(similaridade * 100, 2)

        candidatos.sort(
            key=lambda x: x["similaridade"],
            reverse=True
        )

        return f"Similaridades calculadas e candidatos ordenados do maior para o menor: {candidatos}.", candidatos

    except Exception as e:
        Registrar_erro(e, "Buscar_por_embedding_aplicativos", cadeia_de_logs)
        raise
