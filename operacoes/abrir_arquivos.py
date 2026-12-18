import os, json

def Abrir_arquivos(caminho):
    try:
        if caminho is None:
            return {
                "status": "not_found",
                "caminho": None,
                "resumo": json.dumps({
                    "status": "not_found",
                    "operacao": "abrir_arquivo",
                    "resultado": {
                        "caminho_encontrado": False,
                        "busca_complementar": {
                            "iniciada": True,
                            "status": "em_andamento"
                        }
                    }
                }, ensure_ascii=False, indent=4)
            }

        os.startfile(caminho)
        return {
            "status": "success",
            "caminho": caminho,
            "resumo": json.dumps({
                "status": "success",
                "operacao": "abrir_arquivo",
                "resultado": {
                    "caminho_encontrado": True,
                    "caminho_executado": caminho
                }
            }, ensure_ascii=False, indent=4)
        }

    except Exception as e:
        return {
            "status": "error",
            "caminho": caminho,
            "resumo": json.dumps({
                "status": "error",
                "operacao": "abrir_arquivo",
                "resultado": {
                    "caminho_encontrado": True,
                    "caminho_executado": caminho,
                    "abertura_concluida": False,
                    "erro": str(e)
                }
            }, ensure_ascii=False, indent=4)
        }