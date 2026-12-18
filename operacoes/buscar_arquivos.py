import sqlite3, shutil, win32com.client, os, winreg
from utilitarios.registrador_erros import Registrar_erro

def Buscador_primario(nome, cadeia_de_logs):
    try:
        resultado = Buscar_path(nome)
        if resultado != []:
            return f"O buscador de paths encontrou caminhos. {resultado}", resultado
        resultado = Buscar_atalho(nome)
        if resultado != []:
            return f"O buscador de atalhos encontrou caminhos. {resultado}", resultado
        resultado = Buscar_registro(nome)
        if resultado != []:
            return f"O buscador de registros encontrou caminhos. {resultado}", resultado
        resultado = Buscar_BD(nome)
        if resultado != []:
            return f"O buscador do banco de dados encontrou caminhos. {resultado}", resultado
        return "Nenhum buscador encontrou o caminho com base nesse nome", None
    except Exception as e:
        Registrar_erro(e, "Buscador_primario", cadeia_de_logs)
        raise

def Buscar_path(nome):
    resultados = []

    caminho = shutil.which(nome)

    if caminho and caminho.lower().endswith(".exe"):
        resultados.append(os.path.abspath(caminho))

    return resultados

def Buscar_atalho(nome):
    resultados = []

    pastas = [
        os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs"),
        os.path.expandvars(r"%PROGRAMDATA%\Microsoft\Windows\Start Menu\Programs")
    ]

    shell = win32com.client.Dispatch("WScript.Shell")

    for pasta in pastas:
        for raiz, diretorios, arquivos in os.walk(pasta):
            for arquivo in arquivos:
                if arquivo.lower().endswith(".lnk") and nome.lower() in arquivo.lower():
                    atalho = os.path.join(raiz, arquivo)

                    try:
                        destino = shell.CreateShortcut(atalho).TargetPath

                        if destino and destino.lower().endswith(".exe") and os.path.isfile(destino):
                            destino = os.path.abspath(destino)

                            if destino not in resultados:
                                resultados.append(destino)

                    except Exception:
                        continue

    return resultados

def Buscar_registro(nome):
    resultados = []

    caminhos = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
    ]

    for raiz, caminho in caminhos:
        try:
            chave = winreg.OpenKey(raiz, caminho)

            for i in range(winreg.QueryInfoKey(chave)[0]):
                subchave_nome = winreg.EnumKey(chave, i)

                try:
                    subchave = winreg.OpenKey(chave, subchave_nome)
                    nome_programa = winreg.QueryValueEx(subchave, "DisplayName")[0]

                    if nome.lower() not in nome_programa.lower():
                        continue

                    try:
                        pasta = winreg.QueryValueEx(subchave, "InstallLocation")[0]
                    except FileNotFoundError:
                        continue

                    if not pasta or not os.path.isdir(pasta):
                        continue

                    for raiz_pasta, diretorios, arquivos in os.walk(pasta):
                        for arquivo in arquivos:
                            if arquivo.lower().endswith(".exe"):
                                caminho_exe = os.path.abspath(
                                    os.path.join(raiz_pasta, arquivo)
                                )

                                if caminho_exe not in resultados:
                                    resultados.append(caminho_exe)

                except (OSError, FileNotFoundError):
                    continue

        except OSError:
            continue

    return resultados

def Buscar_BD(nome):
    conexao = sqlite3.connect("C:/Users/Cleyton/Documents/Projetos/HANA_PROJETO/hana_3.0_revival/banco_de_dados/hana_memorys.db")
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT caminho
        FROM arquivos
        WHERE nome LIKE ?
    """, (f"%{nome.lower()}%",))

    resultados = cursor.fetchone()
    conexao.close()
    if resultados == None:
        return []
    else:
        return resultados

