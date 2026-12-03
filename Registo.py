from dbm import sqlite3
import sqlite3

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
    nomecliente = input("Nome do Cliente: ")
    email = input("Email: ")
    ntelefone = float(input("Número de Telefone: "))
    marca = input("Marca: ")
    modelo = input("Modelo: ")
    preco = float(input("Preço: "))
    avaria = str(input("Avaria: "))
    cursor.execute("INSERT INTO telemoveis (nomecliente, email, ntelefone, marca, modelo, preco, avaria) VALUES (?, ?, ?, ?, ?, ?, ?)", (nomecliente, email, ntelefone, marca, modelo, preco, avaria))
    conn.commit()
    conn.close()
    print("Telemoveis inserido.")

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
    idtele = int(input("ID do telemoveis a alterar: "))
    cursor.execute("SELECT * FROM telemoveis WHERE id = ?", (idtele,))
    registo = cursor.fetchone()

    if registo:
        nomecliente = input(f"Nome do Cliente ({registo[3]}): ") or registo[3]
        email = input(f"Email ({registo[4]}): ") or registo[4]
        ntelefone = float(input(f"Número de Telefone ({registo[5]}): ") or registo[5])
        marca = input(f"Marca ({registo[6]}): ") or registo[6]
        modelo = input(f"Modelo ({registo[7]}): ") or registo[7]
        preco = float(input(f"Preço ({registo[8]}): ") or registo[8])
        avaria = str(input(f"Avaria ({registo[9]}): ") or registo[9])

        cursor.execute("UPDATE telemoveis SET nomecliente = ?, email = ?, ntelefone = ?, marca = ?, modelo = ?, preco = ?, avaria = ? WHERE id = ?", (nomecliente, email, ntelefone, marca, modelo, preco, avaria, idtele))
        conn.commit()
        print("Telemoveis alterado.")
    else:
        print("ID não encontrado.")

    
    conn.close()

def apagartelemoveis():
    conn = sqlite3.connect('telemoveis.db')
    cursor = conn.cursor()
    idtele = int(input("ID do telemoveis a apagar: "))
    cursor.execute("DELETE FROM telemoveis WHERE id = ?", (idtele,))
    conn.commit()
    afetadas = cursor.rowcount
    conn.close()

    if afetadas > 0:
        print("Telemoveis apagado.")
    else:
        print("ID não encontrado.")

def menu():
    criartabela()
    while True:
        print("\n--- Menu ---")
        print("1. Inserir Telemoveis")
        print("2. Listar Telemoveis")
        print("3. Apagar Telemoveis")
        print("4. Alterar Telemoveis")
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
