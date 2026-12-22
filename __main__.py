
import sys
import threading
import traceback

from desktop.main import iniciar_desktop

from nucleo.brain import Brain
from nucleo.response_hana import Response_Hana
from nucleo.personalidade import Personalidade

from utilitarios.voz_hana import Voz_Hana
from utilitarios.salvar_logs import Salvar_cadeia_de_logs


def main(sinais):
    while True:
        try:
            msg = input("-> ")

            resposta_Hana = Brain(msg, sinais)

            print(f"Resposta: {resposta_Hana}")

        except Exception:
            erro_completo = traceback.format_exc()

            prompt = [
                {
                    "role": "system",
                    "content": f"""
### PERSONALIDADE DA HANA
{Personalidade()}

Ocorreu um erro no sistema. Sua tarefa é comunicar o erro.

Você deve:
1. Comunicar a função que deu erro.
2. Explicar o erro rapidamente.
3. Informar onde está ocorrendo.

Você não deve:
1. Inventar erros.
2. Dizer que vai resolver o erro.

Sua única tarefa é comunicar o erro ao usuário.

O erro foi -> {erro_completo}
"""
                }
            ]

            resposta = Response_Hana(
                "Houve um erro no sistema. Comunique isso ao usuario.",
                prompt
            )

            Voz_Hana(resposta, sinais)

            print(f"Resposta: {resposta}")

            Salvar_cadeia_de_logs(
                cadeia_de_logs={"erro": erro_completo}
            )


if __name__ == "__main__":
    app, hana = iniciar_desktop()

    thread = threading.Thread(
        target=main,
        args=(hana.sinais,),
        daemon=True
    )

    thread.start()

    sys.exit(app.exec())
