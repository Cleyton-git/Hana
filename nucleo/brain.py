from nucleo.pipilines import Criador_prompt
from nucleo.detectar_intencao import Interpretar_intencao_LLM
from nucleo.response_hana import Response_Hana
from utilitarios.salvar_logs import Salvar_cadeia_de_logs
from utilitarios.voz_hana import Voz_Hana
from memoria.memoria import Operacao_memoria

cadeia_de_logs = []
def Brain(msg, sinais=None):
        intencao = Interpretar_intencao_LLM(msg, cadeia_de_logs)
        Hana_prompt = Criador_prompt(intencao, msg, cadeia_de_logs)
        resposta = Response_Hana(msg, Hana_prompt)
        Voz_Hana(resposta, sinais)
        Operacao_memoria(msg)
        Salvar_cadeia_de_logs(cadeia_de_logs)
        return resposta 
        