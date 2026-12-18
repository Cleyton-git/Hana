from banco_de_dados.sql_scripts import Save_message
from openai import OpenAI
from utilitarios.salvar_logs import Salvar_tokens_logs
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=API_KEY)

def Response_Hana(msg, prompt):
    response = client.chat.completions.create(
        model="gpt-6-luna",
        messages=prompt
    )
    Salvar_tokens_logs(response)
    resposta = response.choices[0].message.content
    
    Save_message(role="user", content=f"Arquiteto - {msg}")
    Save_message(role="assistant", content=f"Hana - {resposta}")
    return resposta
