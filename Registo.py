import sqlite3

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
    conn = sqlite3.connect('telemoveis.db')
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
            preco REAL NOT NULL,
            avaria TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def inserirtelemoveis():
    conn = sqlite3.connect('telemoveis.db')
    cursor = conn.cursor()
    nomecliente = pedir_texto("Nome do Cliente: ")
    email = pedir_texto("Email: ")
    ntelefone = pedir_numero("Número de Telefone: ")
    marca = pedir_texto("Marca: ")
    modelo = pedir_texto("Modelo: ")
    preco = pedir_numero("Preço: ")
    avaria = pedir_texto("Avaria: ")
    cursor.execute("INSERT INTO telemoveis (nomecliente, email, ntelefone, marca, modelo, preco, avaria) VALUES (?, ?, ?, ?, ?, ?, ?)", (nomecliente, email, ntelefone, marca, modelo, preco, avaria))
    conn.commit()
    conn.close()
    print("Telemovel inserido.")

def listartelemoveis():
    conn = sqlite3.connect('telemoveis.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, codigo_ticket, nomecliente, email, ntelefone, marca, modelo, preco, avaria FROM telemoveis")
    registos = cursor.fetchall()
    conn.close()

    print("\n--- Telemoveis ---")
    if not registos:
        print("Sem registos.")
    else:
        for idtele, codigotck, nomecliente, email, ntelefone, marca, modelo, preco, avaria in registos:
            print(f" codigo_ticket: {codigotck} | ID: {idtele} | Nome: {nomecliente} | Email: {email} | Telefone: {ntelefone} | Marca: {marca} | Modelo: {modelo} | Preço: {preco:.2f} | Avaria: {avaria}")

def alterartelemoveis():
    conn = sqlite3.connect('telemoveis.db')
    cursor = conn.cursor()
    idtele = pedir_id("ID do telemovel a alterar: ")
    cursor.execute("SELECT * FROM telemoveis WHERE id = ?", (idtele,))
    registo = cursor.fetchone()

    if registo:
        nomecliente = pedir_texto(f"Nome do Cliente (atual: {registo[3]}): ")
        email = pedir_texto(f"Email (atual: {registo[4]}): ")
        ntelefone = pedir_numero(f"Número de Telefone (atual: {registo[5]}): ")
        marca = pedir_texto(f"Marca (atual: {registo[6]}): ")
        modelo = pedir_texto(f"Modelo (atual: {registo[7]}): ")
        preco = pedir_numero(f"Preço (atual: {registo[8]}): ")
        avaria = pedir_texto(f"Avaria (atual: {registo[9]}): ")

        cursor.execute("UPDATE telemoveis SET nomecliente = ?, email = ?, ntelefone = ?, marca = ?, modelo = ?, preco = ?, avaria = ? WHERE id = ?", (nomecliente, email, ntelefone, marca, modelo, preco, avaria, idtele))
        conn.commit()
        print("Telemovel alterado.")
    else:
        print("ID não encontrado.")

    
    conn.close()

def apagartelemoveis():
    conn = sqlite3.connect('telemoveis.db')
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

def menu():
    criartabela()
    while True:
        print("\n--- Menu ---")
        print("1. Inserir Telemovel")
        print("2. Listar Telemovel")
        print("3. Apagar Telemovel")
        print("4. Alterar Telemovel")
        print("5. Sair")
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
            break
        else:
            print("Opção inválida.")

menu()
