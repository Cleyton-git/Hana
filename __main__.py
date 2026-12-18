from nucleo.brain import Brain
from nucleo.response_hana import Response_Hana
from utilitarios.voz_hana import Voz_Hana
from nucleo.personalidade import Personalidade
import traceback
from utilitarios.salvar_logs import Salvar_cadeia_de_logs

def main():
    while True:
        try:
            msg = input("-> ")
            resposta_Hana = Brain(msg)
            print(f"Resposta: {resposta_Hana}")
            
        except Exception as e:
            erro_completo = traceback.format_exc()
            prompt = [
    {
        "role": "system",
        "content": f"""
### PERSONALIDADE DA HANA
{Personalidade()}

Ocorreu um erro no sistema sua tarefa é comunicar o erro que aconteceu.

Você deve:
    1. Comunicar a função que deu erro
    2. Explicar esse erro para o usuario. De forma rapida, sem usar muito texto
    3. Falar aonde o erro esta ocorrendo
Você não deve:
    1. Inventar erros (se chegou aqui deu um erro no sistema)
    2. Falar que vai arrumar ou pode arrumar o erro (isso é tarefa do usuario)
    
Lembre-se: SUA UNICA TAREFA É COMUNICAR QUE HOUVE UM ERRO PARA O USUARIO, você não é capaz de arrumar o erro portanto não fale isso, apenas comunique

O erro foi -> {erro_completo}
"""
    }
]
            resposta = Response_Hana("Houve um erro no sistema. Comunique isso para o usuario (lembre-se apenas COMUNIQUE, você não é capaz de resolver o erro)", prompt)
            Voz_Hana(resposta)
            print(f"Resposta: {resposta}")
            Salvar_cadeia_de_logs(cadeia_de_logs={"erro": erro_completo})

if __name__ == "__main__":
    main()
