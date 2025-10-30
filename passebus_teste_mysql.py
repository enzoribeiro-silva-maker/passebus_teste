import mysql.connector
import mysql.connector
import tkinter as tk
from tkinter import messagebox, ttk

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
    

# --- Conexão com o banco MySQL ---
def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="passebus"
    )

# --- Cadastrar novo usuário ---
def cadastrar_usuario():
    nome = entry_nome.get()
    email = entry_email.get()
    senha = entry_senha.get()

    if not nome or not email or not senha:
        messagebox.showwarning("Aviso", "Preencha todos os campos!")
        return

    conexao = conectar()
    cursor = conexao.cursor()

    sql = "INSERT INTO tb_usuario (nm_nome, ds_email, ds_senha) VALUES (%s, %s, %s)"
    cursor.execute(sql, (nome, email, senha))
    conexao.commit()

    messagebox.showinfo("Sucesso", "Usuário cadastrado com sucesso!")

    cursor.close()
    conexao.close()
    listar_usuarios()

    entry_nome.delete(0, tk.END)
    entry_email.delete(0, tk.END)
    entry_senha.delete(0, tk.END)

# --- Listar usuários no TreeView ---
def listar_usuarios():
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT id_usuario, nm_nome, ds_email FROM tb_usuario")
    registros = cursor.fetchall()

    # Limpa tabela antes de recarregar
    for item in tree.get_children():
        tree.delete(item)

    for linha in registros:
        tree.insert("", "end", values=linha)

    cursor.close()
    conexao.close()

# --- Interface Tkinter ---
janela = tk.Tk()
janela.title("Cadastro de Usuários (Banco MySQL)")
janela.geometry("600x400")
janela.configure(bg="#F5F6F7")

titulo = tk.Label(janela, text="Cadastro de Usuários", font=("Arial", 16, "bold"), bg="#F5F6F7")
titulo.pack(pady=10)

frame = tk.Frame(janela, bg="#F5F6F7")
frame.pack(pady=10)

tk.Label(frame, text="Nome:", bg="#F5F6F7").grid(row=0, column=0, sticky="e")
entry_nome = tk.Entry(frame, width=35)
entry_nome.grid(row=0, column=1, pady=5)

tk.Label(frame, text="Email:", bg="#F5F6F7").grid(row=1, column=0, sticky="e")
entry_email = tk.Entry(frame, width=35)
entry_email.grid(row=1, column=1, pady=5)

tk.Label(frame, text="Senha:", bg="#F5F6F7").grid(row=2, column=0, sticky="e")
entry_senha = tk.Entry(frame, width=35, show="*")
entry_senha.grid(row=2, column=1, pady=5)

btn_frame = tk.Frame(janela, bg="#F5F6F7")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Cadastrar", command=cadastrar_usuario, bg="#27AE60", fg="white", width=12).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Atualizar Lista", command=listar_usuarios, bg="#2980B9", fg="white", width=15).grid(row=0, column=1, padx=5)

tree = ttk.Treeview(janela, columns=("ID", "Nome", "Email"), show="headings", height=8)
tree.heading("ID", text="ID")
tree.heading("Nome", text="Nome")
tree.heading("Email", text="Email")
tree.column("ID", width=50)
tree.column("Nome", width=200)
tree.column("Email", width=200)
tree.pack(pady=10)

listar_usuarios()
janela.mainloop()
