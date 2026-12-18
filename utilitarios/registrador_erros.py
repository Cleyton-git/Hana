def Registrar_erro(e, funcao, cadeia_de_logs):
    if not getattr(e, "registrado", False):
        cadeia_de_logs.append(
            f"Erro na função {funcao}: {e}"
        )
        e.registrado = True