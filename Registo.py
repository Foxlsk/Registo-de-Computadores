import sqlite3
import pandas as pd
from fpdf import FPDF
from pathlib import Path
import re
DB_PATH = Path(__file__).resolve().with_name('telemoveis.db')

def pedir_texto(mensagem):
    valor = input(mensagem)
    while valor == "":
        print("Este campo é obrigatório. Tente novamente.")
        valor = input(mensagem)
    return valor

def pedir_numero(mensagem):
    while True:
        valor = input(mensagem)
        if valor == "":
            print("Este campo é obrigatório. Tente novamente.")
            continue
        try:
            return float(valor)
        except ValueError:
            print("Introduza um número válido. Tente novamente.")

def pedir_email(mensagem):
    while True:
        valor = input(mensagem).strip()
        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", valor):
            return valor
        print("Introduza um email válido. Tente novamente.")

def pedir_telefone(mensagem):
    while True:
        valor = input(mensagem)
        try:
            telefone = int(valor)
            if telefone > 0:
                return telefone
        except ValueError:
            pass
        print("Introduza um número de telefone inteiro e válido. Tente novamente.")

def pedir_id(mensagem):
    while True:
        valor = input(mensagem)
        try:
            idtele = int(valor)
            if idtele > 0:
                return idtele
        except ValueError:
            pass
        print("Introduza um ID válido. Tente novamente.")

def criartabela():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS telemoveis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_ticket TEXT GENERATED ALWAYS AS ('TCK-' || printf('%04d', id)) STORED,
            datacriacao DATETIME DEFAULT CURRENT_TIMESTAMP,
            nomecliente TEXT NOT NULL,
            email TEXT NOT NULL,
            ntelefone REAL NOT NULL,
            marca TEXT NOT NULL,
            modelo TEXT NOT NULL,
            preco TEXT NOT NULL,
            avaria TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def inserirtelemoveis():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    nomecliente = pedir_texto("Nome do Cliente: ")
    email = pedir_email("Email: ")
    ntelefone = pedir_telefone("Número de Telefone: ")
    marca = pedir_texto("Marca: ")
    modelo = pedir_texto("Modelo: ")
    preco = pedir_numero("Preço: ")
    avaria = pedir_texto("Avaria: ")
    cursor.execute("INSERT INTO telemoveis (nomecliente, email, ntelefone, marca, modelo, preco, avaria) VALUES (?, ?, ?, ?, ?, ?, ?)", (nomecliente, email, ntelefone, marca, modelo, f"{preco:.2f}€", avaria))
    conn.commit()
    conn.close()
    print("Telemovel inserido.")

def listartelemoveis():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, codigo_ticket, nomecliente, email, ntelefone, marca, modelo, preco, avaria FROM telemoveis")
    registos = cursor.fetchall()
    conn.close()

    print("\n--- Telemoveis ---")
    if not registos:
        print("Sem registos.")
    else:
        for idtele, codigotck, nomecliente, email, ntelefone, marca, modelo, preco, avaria in registos:
            print(f" codigo_ticket: {codigotck} | ID: {idtele} | Nome: {nomecliente} | Email: {email} | Telefone: {ntelefone} | Marca: {marca} | Modelo: {modelo} | Preço: {preco} | Avaria: {avaria}")

def alterartelemoveis():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    idtele = pedir_id("ID do telemovel a alterar: ")
    cursor.execute("SELECT * FROM telemoveis WHERE id = ?", (idtele,))
    registo = cursor.fetchone()

    if registo:
        nomecliente = pedir_texto(f"Nome do Cliente (atual: {registo[3]}): ")
        email = pedir_email(f"Email (atual: {registo[4]}): ")
        ntelefone = pedir_telefone(f"Número de Telefone (atual: {registo[5]}): ")
        marca = pedir_texto(f"Marca (atual: {registo[6]}): ")
        modelo = pedir_texto(f"Modelo (atual: {registo[7]}): ")
        preco = pedir_numero(f"Preço (atual: {registo[8]}): ")
        avaria = pedir_texto(f"Avaria (atual: {registo[9]}): ")

        cursor.execute("UPDATE telemoveis SET nomecliente = ?, email = ?, ntelefone = ?, marca = ?, modelo = ?, preco = ?, avaria = ? WHERE id = ?", (nomecliente, email, ntelefone, marca, modelo, f"{preco:.2f}€", avaria, idtele))
        conn.commit()
        print("Telemovel alterado.")
    else:
        print("ID não encontrado.")

    
    conn.close()

def apagartelemoveis():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    idtele = pedir_id("ID do telemovel a apagar: ")
    cursor.execute("DELETE FROM telemoveis WHERE id = ?", (idtele,))
    conn.commit()
    afetadas = cursor.rowcount
    conn.close()

    if afetadas > 0:
        print("Telemovel apagado.")
    else:
        print("ID não encontrado.")

def exportar_para_csvpdf():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM telemoveis", conn)
    conn.close()
    df.to_csv('telemoveis.csv', index=False)
    pdf = FPDF(orientation='L')
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Relatório de Telemóveis", ln=True, align='C')
    pdf.set_font("Arial", size=7)

    # Usa a largura da página e reparte colunas maiores para os campos textuais.
    pesos = [10, 14, 18, 22, 25, 15, 15, 17, 12, 30]
    largura_util = pdf.w - pdf.l_margin - pdf.r_margin
    total_pesos = sum(pesos[:len(df.columns)])
    larguras = [largura_util * peso / total_pesos for peso in pesos[:len(df.columns)]]

    def dividir_texto(valor, largura):
        palavras = str(valor).split()
        linhas = []
        atual = ""
        for palavra in palavras or [""]:
            tentativa = f"{atual} {palavra}".strip()
            if pdf.get_string_width(tentativa) <= largura - 2:
                atual = tentativa
                continue
            if atual:
                linhas.append(atual)
            atual = ""
            for caractere in palavra:
                if pdf.get_string_width(atual + caractere) > largura - 2:
                    linhas.append(atual)
                    atual = caractere
                else:
                    atual += caractere
        if atual or not linhas:
            linhas.append(atual)
        return linhas

    def desenhar_linha(valores, cabecalho=False):
        textos = [dividir_texto(valor, larguras[i]) for i, valor in enumerate(valores)]
        altura = max(len(texto) for texto in textos) * 4 + 2
        if pdf.get_y() + altura > pdf.h - pdf.b_margin:
            pdf.add_page()
            if not cabecalho:
                desenhar_linha(df.columns, cabecalho=True)
        x, y = pdf.l_margin, pdf.get_y()
        for i, linhas in enumerate(textos):
            pdf.rect(x, y, larguras[i], altura)
            for numero, texto in enumerate(linhas):
                pdf.set_xy(x + 1, y + 1 + numero * 4)
                pdf.cell(larguras[i] - 2, 4, texto)
            x += larguras[i]
        pdf.set_xy(pdf.l_margin, y + altura)

    desenhar_linha(df.columns, cabecalho=True)
    pdf.set_font("Arial", size=7)
    for _, row in df.iterrows():
        desenhar_linha([str(valor) for valor in row])

    pdf.ln(3)
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 10, f"Número de Telemóveis: {len(df)}", ln=True)
    pdf.output("telemoveis.pdf")
    print("Dados exportados para telemoveis.csv e telemoveis.pdf.")

def menu():
    criartabela()
    while True:
        print("\nBem-vindo à nossa humilde loja de reparações de telemoveis!")
        print("      =====Jorge&Telemoveis=====")
        print("\n--- Menu ---")
        print("1. Inserir Telemovel")
        print("2. Listar Telemovel")
        print("3. Apagar Telemovel")
        print("4. Alterar Telemovel")
        print("5. Exportar para CSV/PDF")
        print("6. Sair")
        opcao = input("Escolha uma opção: ")

        if opcao == '1':
            inserirtelemoveis()
        elif opcao == '2':
            listartelemoveis()
        elif opcao == '3':
            apagartelemoveis()
        elif opcao == '4':
            alterartelemoveis()          
        elif opcao == '5':
            exportar_para_csvpdf()
        elif opcao == '6':
            print("Programa a encerrar. Até logo!")
            break
        else:
            print("Opção inválida.")

menu()
