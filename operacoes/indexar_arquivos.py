import os, sqlite3

EXTENSOES_PERMITIDAS = {
    #".exe", ".lnk", ".bat", ".cmd" < ja foram
    ".pdf"
}

def Indexar_arquivos(discos):
    conexao = sqlite3.connect("C:/Users/Cleyton/Documents/Projetos/HANA_PROJETO/hana_3.0_revival/banco_de_dados/hana_memorys.db")
    cursor = conexao.cursor()

    for disco in discos:
        for raiz, diretorios, arquivos in os.walk(disco):
            for arquivo in arquivos:
                caminho = os.path.join(raiz, arquivo)
                nome, extensao = os.path.splitext(arquivo)
                
                if extensao.lower() not in EXTENSOES_PERMITIDAS:
                    continue
                if extensao == "":
                    continue

                if extensao in EXTENSOES_PERMITIDAS:
                    try:
                        print(f"Inserido arquivo: {nome.lower()}. extensão: {extensao}")
                        cursor.execute("""
                            INSERT OR IGNORE INTO arquivos
                            (nome, caminho, extensao)
                            VALUES (?, ?, ?)
                        """, (nome.lower(), caminho, extensao))
                        conexao.commit()
                        print("Inserido...")

                    except sqlite3.Error as erro:
                        print(f"Erro: {erro}")

    conexao.close()

Indexar_arquivos([
    r"C:\\"
])
    