import mysql.connector

# --- Conexão com o banco MySQL ---
def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",             
        password="",             
        database="passebus"      
    )

# --- Função para cadastrar um novo usuário ---
def cadastrar_usuario():
    cpf = input("Digite seu CPF: ")
    nome = input("Digite seu nome: ")
    email = input("Digite seu e-mail: ")
    senha = input("Crie uma senha numérica: ")

    conexao = conectar()
    cursor = conexao.cursor()

    # Verificar se CPF já existe
    cursor.execute("SELECT * FROM tb_usuario WHERE nr_cpf=%s", (cpf,))
    if cursor.fetchone():
        print(" CPF já cadastrado!")
    else:
        sql = "INSERT INTO tb_usuario (nm_nome, ds_email, nr_cpf, ds_senha) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (nome, email, cpf, senha))
        conexao.commit()
        print("Usuário cadastrado com sucesso!")

    cursor.close()
    conexao.close()

# --- Função para login ---
def login():
    cpf = input("Digite seu CPF: ")
    senha = input("Digite sua senha: ")

    conexao = conectar()
    cursor = conexao.cursor(dictionary=True)

    cursor.execute("SELECT * FROM tb_usuario WHERE nr_cpf=%s AND ds_senha=%s", (cpf, senha))
    usuario = cursor.fetchone()

    if usuario:
        print("\n Login realizado com sucesso!")
        menu_usuario(usuario["id_usuario"])
    else:
        print(" CPF ou senha incorretos!")

    cursor.close()
    conexao.close()

# --- Função para menu do usuário --- 
def menu_usuario(id_usuario):
    conexao = conectar()
    cursor = conexao.cursor(dictionary=True)

    # Inicializar saldo se não existir
    cursor.execute("CREATE TABLE IF NOT EXISTS tb_saldo (id_saldo INT AUTO_INCREMENT PRIMARY KEY, id_usuario INT UNIQUE, vlr_saldo DECIMAL(10,2) DEFAULT 0, FOREIGN KEY (id_usuario) REFERENCES tb_usuario(id_usuario))")
    conexao.commit()

    # Verificar se usuário já tem saldo
    cursor.execute("SELECT vlr_saldo FROM tb_saldo WHERE id_usuario=%s", (id_usuario,))
    resultado = cursor.fetchone()
    if not resultado:
        cursor.execute("INSERT INTO tb_saldo (id_usuario, vlr_saldo) VALUES (%s, 0)", (id_usuario,))
        conexao.commit()

    while True:
        cursor.execute("SELECT vlr_saldo FROM tb_saldo WHERE id_usuario=%s", (id_usuario,))
        saldo = cursor.fetchone()["vlr_saldo"]

        print("\n=== MENU PASSE DE ÔNIBUS ===")
        print("1 - Consultar saldo")
        print("2 - Recarregar cartão")
        print("3 - Adicionar passe (simulação)")
        print("4 - Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            print(f" Seu saldo atual é: R$ {saldo:.2f}")

        elif opcao == "2":
            try:
                valor = float(input("Digite o valor da recarga: R$ "))
                if valor > 0:
                    cursor.execute("UPDATE tb_saldo SET vlr_saldo = vlr_saldo + %s WHERE id_usuario=%s", (valor, id_usuario))
                    conexao.commit()
                    print(f" Recarga de R$ {valor:.2f} realizada com sucesso!")
                else:
                    print(" Valor inválido.")
            except ValueError:
                print(" Entrada inválida.")

        elif opcao == "3":
            print(" Passe adicionado (função simulada).")

        elif opcao == "4":
            print(" Saindo do sistema...")
            break
        else:
            print(" Opção inválida!")

    cursor.close()
    conexao.close()

# --- Menu principal ---
def menu_principal():
    while True:
        print("\n=== SISTEMA DE RECARGA DE ÔNIBUS ===")
        resp = input("Você já tem cadastro? (Sim/Nao): ")

        if resp.lower() == "sim":
            login()
        elif resp.lower() == "nao":
            cadastrar_usuario()
        else:
            print(" Resposta inválida!")

        continuar = input("Deseja voltar ao menu principal? (s/n): ")
        if continuar.lower() != "s":
            print(" Programa encerrado.")
            break

# --- Executa o programa ---
if __name__ == "__main__":
    menu_principal()
    
