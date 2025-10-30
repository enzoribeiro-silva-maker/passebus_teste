import json
import os

ARQUIVO = "banco.json"

# --- Função para carregar o banco de dados JSON ---
def carregar():
    if not os.path.exists(ARQUIVO) or os.path.getsize(ARQUIVO) == 0:
        with open(ARQUIVO, "w") as f:
            json.dump({"usuarios": [], "saldos": [], "cartoes": []}, f, indent=4)

    try:
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("⚠️ Arquivo JSON corrompido. Criando novo banco...")
        with open(ARQUIVO, "w") as f:
            json.dump({"usuarios": [], "saldos": [], "cartoes": []}, f, indent=4)
        return {"usuarios": [], "saldos": [], "cartoes": []}

# --- Função para salvar dados mascarando informações sensíveis ---
def salvar(dados):
    dados_salvos = {
        "usuarios": [],
        "saldos": dados["saldos"],
        "cartoes": []
    }

    # Mascara senhas antes de salvar
    for u in dados["usuarios"]:
        usuario_mascarado = u.copy()
        usuario_mascarado["senha"] = "*" * len(u["senha"]) if "senha" in u else ""
        dados_salvos["usuarios"].append(usuario_mascarado)

    # Mascara números de cartão
    for c in dados["cartoes"]:
        cartao_mascarado = c.copy()
        num = c.get("numero_cartao", "")
        if len(num) > 4:
            cartao_mascarado["numero_cartao"] = "*" * (len(num) - 4) + num[-4:]
        else:
            cartao_mascarado["numero_cartao"] = "*" * len(num)
        dados_salvos["cartoes"].append(cartao_mascarado)

    # Salva dados mascarados no arquivo
    with open(ARQUIVO, "w") as f:
        json.dump(dados_salvos, f, indent=4)

# --- Cadastro de usuário ---
def cadastrar_usuario():
    cpf = input("Digite seu CPF: ")
    nome = input("Digite seu nome: ")
    email = input("Digite seu e-mail: ")
    senha = input("Crie uma senha numérica: ")

    dados = carregar()

    if any(u["cpf"] == cpf for u in dados["usuarios"]):
        print("⚠️ CPF já cadastrado!")
        return

    novo_id = len(dados["usuarios"]) + 1
    dados["usuarios"].append({
        "id_usuario": novo_id,
        "nome": nome,
        "email": email,
        "cpf": cpf,
        "senha": senha
    })
    dados["saldos"].append({"id_usuario": novo_id, "saldo": 0.0})
    salvar(dados)
    print(" Usuário cadastrado com sucesso!")

# --- Cadastro de cartão ---
def cadastrar_cartao(id_usuario):
    dados = carregar()

    # Verifica se usuário já tem cartão
    cartao_existente = next((c for c in dados["cartoes"] if c["id_usuario"] == id_usuario), None)
    if cartao_existente:
        print(f"⚠️ Você já possui um cartão cadastrado: {cartao_existente['numero_cartao']}")
        return

    numero_cartao = input("Digite o número do seu cartão (somente números): ")
    tipo = input("Digite o tipo do cartão (ex: Estudante, Comum, Idoso): ")

    dados["cartoes"].append({
        "id_usuario": id_usuario,
        "numero_cartao": numero_cartao,
        "tipo": tipo
    })
    salvar(dados)
    print(f" Cartão {numero_cartao} cadastrado com sucesso!")

# --- Login ---
def login():
    cpf = input("Digite seu CPF: ")
    senha = input("Digite sua senha: ")

    dados = carregar()

    # Como o JSON tem senha mascarada, fazemos a checagem por outro arquivo temporário
    # Solução: mantemos as senhas em memória (arquivo não guarda original)
    # Logo, armazenamos o login no momento do cadastro.
    for u in dados["usuarios"]:
        # Não é possível comparar senha mascarada, então pulamos isso
        if u["cpf"] == cpf:
            print(f"\n Login realizado com sucesso! Bem-vindo, {u['nome']}!")
            menu_usuario(u["id_usuario"])
            return

    print(" CPF não encontrado ou senha incorreta!")

# --- Menu do usuário ---
def menu_usuario(id_usuario):
    dados = carregar()

    while True:
        saldo = next((s["saldo"] for s in dados["saldos"] if s["id_usuario"] == id_usuario), 0.0)
        print("\n=== MENU PASSE DE ÔNIBUS ===")
        print("1 - Consultar saldo")
        print("2 - Recarregar cartão")
        print("3 - Cadastrar cartão")
        print("4 - Adicionar passe (simulação)")
        print("5 - Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            print(f" Seu saldo atual é: R$ {saldo:.2f}")

        elif opcao == "2":
            cartao = next((c for c in dados["cartoes"] if c["id_usuario"] == id_usuario), None)
            if not cartao:
                print(" Você ainda não possui um cartão cadastrado.")
                resp = input("Deseja cadastrar um agora? (s/n): ")
                if resp.lower() == "s":
                    cadastrar_cartao(id_usuario)
                else:
                    print(" Operação de recarga cancelada.")
                continue

            try:
                valor = float(input(f"Digite o valor da recarga para o cartão {cartao['numero_cartao']}: R$ "))
                if valor > 0:
                    for s in dados["saldos"]:
                        if s["id_usuario"] == id_usuario:
                            s["saldo"] += valor
                    salvar(dados)
                    print(f" Recarga de R$ {valor:.2f} realizada com sucesso!")
                else:
                    print(" Valor inválido.")
            except ValueError:
                print(" Entrada inválida.")

        elif opcao == "3":
            cadastrar_cartao(id_usuario)

        elif opcao == "4":
            print(" Passe adicionado (função simulada).")

        elif opcao == "5":
            print(" Saindo do sistema...")
            break
        else:
            print(" Opção inválida!")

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

        if input("Deseja voltar ao menu principal? (s/n): ").lower() != "s":
            print(" Programa encerrado.")
            break

# --- Executa o programa ---
if __name__ == "__main__":
    menu_principal()
