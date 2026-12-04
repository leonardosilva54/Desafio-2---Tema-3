"""
StockPy - Sistema de Gerenciamento de Estoque e Vendas
Desafio 2 - Lógica de Programação - Tema 3 (Etapa 1)

Requer Python 3.10 ou superior (por causa do match ... case).

ORGANIZAÇÃO DO PROGRAMA
  1. Funções auxiliares ........ leitura/validação de dados e formatação
  2. Funções de negócio ........ uma função para cada requisito do desafio
  3. Função principal (main) ... menu em loop + match ... case

COMO OS DADOS SÃO GUARDADOS (apenas em memória, sem banco de dados)
  - produtos: LISTA de DICIONÁRIOS. Cada dicionário é um produto:
        {"codigo": 1001, "nome": "Mouse Gamer", "categoria": "Periféricos",
         "preco": 89.90, "quantidade": 15, "minimo": 5, "vendidas": 0}
  - estatisticas: DICIONÁRIO com os acumuladores de vendas:
        {"operacoes": 0, "unidades": 0, "faturamento": 0.0}
"""


# =====================================================================
# 1. FUNÇÕES AUXILIARES
# =====================================================================

def formatar_moeda(valor):
    """Converte 89.9 em 'R$ 89,90' (padrão brasileiro)."""
    # f"{valor:,.2f}" gera '1,234.50'; trocamos os separadores para '1.234,50'
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def ler_texto_obrigatorio(mensagem):
    """Repete a pergunta até o usuário digitar algo (não aceita vazio)."""
    while True:
        texto = input(mensagem).strip()          # strip() remove espaços das pontas
        if texto != "":
            return texto
        print("Erro: este campo é obrigatório.")


def ler_inteiro(mensagem, minimo):
    """Lê um número inteiro >= minimo. Repete até receber um valor válido.

    Exemplo: ler_inteiro("Quantidade: ", 1) só aceita 1, 2, 3...
    """
    while True:
        entrada = input(mensagem).strip()
        try:
            numero = int(entrada)                # input() devolve texto: converte
        except ValueError:                       # usuário digitou letras, vazio, 2.5...
            print("Erro: digite um número inteiro.")
            continue
        if numero < minimo:
            print(f"Erro: o valor deve ser maior ou igual a {minimo}.")
        else:
            return numero


def ler_preco(mensagem):
    """Lê um número decimal maior que zero (aceita vírgula ou ponto)."""
    while True:
        entrada = input(mensagem).strip().replace(",", ".")
        try:
            preco = float(entrada)
        except ValueError:
            print("Erro: digite um valor numérico (ex.: 89,90).")
            continue
        if preco <= 0:
            print("Erro: o preço deve ser maior que zero.")
        else:
            return preco


def buscar_produto(produtos, codigo):
    """Procura um produto pelo código.

    Retorna o dicionário do produto, ou None se não existir.
    Como devolve o próprio dicionário (e não uma cópia), qualquer alteração
    feita nele já atualiza a lista 'produtos'.
    """
    for produto in produtos:
        if produto["codigo"] == codigo:
            return produto
    return None


def verificar_estoque(produto):
    """Classifica a situação do estoque (tabela do Requisito 03)."""
    if produto["quantidade"] == 0:
        return "Sem estoque"
    elif produto["quantidade"] <= produto["minimo"]:
        return "Estoque baixo"
    else:
        return "Estoque adequado"


# =====================================================================
# 2. FUNÇÕES DE NEGÓCIO (uma por requisito)
# =====================================================================

def exibir_menu():
    """Requisito 01 - Apresenta o menu principal."""
    print()
    print("=" * 36)
    print("STOCKPY | MENU PRINCIPAL")
    print("=" * 36)
    print("1 - Cadastrar produto")
    print("2 - Listar produtos")
    print("3 - Consultar produto")
    print("4 - Registrar entrada no estoque")
    print("5 - Registrar venda")
    print("6 - Consultar produtos com estoque baixo")
    print("7 - Consultar resumo de vendas")
    print("0 - Encerrar aplicação")


def cadastrar_produto(produtos):
    """Requisito 02 - Cadastro com validação de todas as regras de negócio."""
    print("\n--- CADASTRO DE PRODUTO ---")

    # Regra 1: código único. Repete até digitar um código que ainda não existe.
    while True:
        codigo = ler_inteiro("Código do produto: ", 1)
        if buscar_produto(produtos, codigo) is None:
            break
        print("Erro: já existe um produto com este código.")

    nome = ler_texto_obrigatorio("Nome do produto: ")        # Regra 2
    categoria = ler_texto_obrigatorio("Categoria: ")         # Regra 3
    preco = ler_preco("Preço unitário de venda: R$ ")        # Regra 4
    quantidade = ler_inteiro("Quantidade inicial em estoque: ", 0)   # Regra 5
    minimo = ler_inteiro("Quantidade mínima desejada em estoque: ", 0)  # Regra 6

    # Regra 7: guarda a quantidade atual e inicia o contador de vendidas em 0.
    produto = {
        "codigo": codigo,
        "nome": nome,
        "categoria": categoria,
        "preco": preco,
        "quantidade": quantidade,
        "minimo": minimo,
        "vendidas": 0,
    }
    produtos.append(produto)
    print(f"Produto '{nome}' cadastrado com sucesso!")


def listar_produtos(produtos):
    """Requisito 03 - Lista todos os produtos em formato de tabela."""
    print("\n--- LISTA DE PRODUTOS ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return

    # Cabeçalho: ':<6' alinha à esquerda em 6 caracteres, ':>12' à direita em 12
    print(f"{'Cód.':<6}{'Produto':<22}{'Categoria':<16}{'Preço':>12}"
          f"{'Qtd':>6}{'Mín':>6}  Situação")
    print("-" * 85)
    for produto in produtos:
        print(f"{produto['codigo']:<6}{produto['nome']:<22.21}"
              f"{produto['categoria']:<16.15}"
              f"{formatar_moeda(produto['preco']):>12}"
              f"{produto['quantidade']:>6}{produto['minimo']:>6}  "
              f"{verificar_estoque(produto)}")


def consultar_produto(produtos):
    """Requisito 04 - Mostra todos os dados de um produto."""
    print("\n--- CONSULTA DE PRODUTO ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:
        print("Produto não encontrado.")
        return

    print("=" * 36)
    print("CONSULTA DE PRODUTO")
    print("=" * 36)
    print(f"Código: {produto['codigo']}")
    print(f"Produto: {produto['nome']}")
    print(f"Categoria: {produto['categoria']}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Quantidade atual: {produto['quantidade']}")
    print(f"Estoque mínimo: {produto['minimo']}")
    print(f"Situação: {verificar_estoque(produto).upper()}")
    print(f"Unidades vendidas: {produto['vendidas']}")
    print("=" * 36)


def registrar_entrada(produtos):
    """Requisito 05 - Soma mercadoria recebida ao estoque."""
    print("\n--- ENTRADA NO ESTOQUE ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:                                   # Regra 1
        print("Produto não encontrado.")
        return

    adicionada = ler_inteiro("Quantidade recebida: ", 1)  # Regra 2: inteiro positivo
    anterior = produto["quantidade"]
    produto["quantidade"] = anterior + adicionada         # Regra 3

    # Regra 4: mostra anterior, adicionada e novo saldo
    print(f"Quantidade anterior: {anterior}")
    print(f"Quantidade adicionada: {adicionada}")
    print(f"Novo saldo disponível: {produto['quantidade']}")


def registrar_venda(produtos, estatisticas):
    """Requisito 06 - Processa a venda de um produto e atualiza os acumuladores."""
    print("\n--- REGISTRO DE VENDA ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:                                   # Regra 1
        print("Produto não encontrado.")
        return

    if produto["quantidade"] == 0:
        print("Produto sem estoque. Venda não realizada.")
        return

    quantidade = ler_inteiro("Quantidade a vender: ", 1)  # Regra 2

    if quantidade > produto["quantidade"]:                # Regra 3
        print(f"Erro: estoque insuficiente. Disponível: {produto['quantidade']}.")
        return

    valor_total = produto["preco"] * quantidade           # Regra 4
    produto["quantidade"] -= quantidade                   # Regra 5
    produto["vendidas"] += quantidade                     # contador do produto
    estatisticas["faturamento"] += valor_total            # Regra 6
    estatisticas["unidades"] += quantidade                # Regra 7
    estatisticas["operacoes"] += 1                        # Regra 8

    # Comprovante
    print("=" * 36)
    print("VENDA REALIZADA")
    print("=" * 36)
    print(f"Produto: {produto['nome']}")
    print(f"Quantidade: {quantidade}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Valor total: {formatar_moeda(valor_total)}")
    print(f"Estoque restante: {produto['quantidade']}")
    print("=" * 36)


def listar_estoque_baixo(produtos):
    """Requisito 07 - Produtos com quantidade atual <= mínima (inclui zerados)."""
    print("\n--- PRODUTOS COM ESTOQUE BAIXO ---")
    encontrou = False                                     # "bandeira" (flag)

    for produto in produtos:
        if produto["quantidade"] <= produto["minimo"]:
            encontrou = True
            alerta = " (SEM ESTOQUE)" if produto["quantidade"] == 0 else ""
            print(f"Código: {produto['codigo']} | Produto: {produto['nome']} | "
                  f"Atual: {produto['quantidade']} | "
                  f"Mínimo: {produto['minimo']}{alerta}")

    if not encontrou:
        print("Não existem produtos em situação de alerta.")


def contar_alertas(produtos):
    """Conta quantos produtos têm estoque atual <= mínimo. Retorna um inteiro."""
    total = 0
    for produto in produtos:
        if produto["quantidade"] <= produto["minimo"]:
            total += 1
    return total


def calcular_ticket_medio(faturamento, operacoes):
    """Ticket médio = faturamento / nº de vendas. Retorna None se não há vendas."""
    if operacoes == 0:                                    # evita divisão por zero
        return None
    return faturamento / operacoes


def resumo_vendas(produtos, estatisticas):
    """Requisito 08 - Indicadores comerciais."""
    print("=" * 36)
    print("RESUMO GERAL DE VENDAS")
    print("=" * 36)
    print(f"Total de produtos: {len(produtos)}")
    print(f"Total de vendas: {estatisticas['operacoes']}")
    print(f"Unidades vendidas: {estatisticas['unidades']}")
    print(f"Faturamento: {formatar_moeda(estatisticas['faturamento'])}")

    ticket = calcular_ticket_medio(estatisticas["faturamento"],
                                   estatisticas["operacoes"])
    if ticket is None:
        print("Ticket médio: nenhuma venda realizada até o momento.")
    else:
        print(f"Ticket médio: {formatar_moeda(ticket)}")

    print(f"Produtos em alerta: {contar_alertas(produtos)}")
    print("=" * 36)


# =====================================================================
# 3. PROGRAMA PRINCIPAL
# =====================================================================

def main():
    produtos = []                                         # lista de produtos
    estatisticas = {"operacoes": 0, "unidades": 0, "faturamento": 0.0}
    executando = True

    while executando:                                     # o menu volta após cada operação
        exibir_menu()
        opcao = input("Informe a opção desejada: ").strip()

        # Estrutura de múltipla escolha (Python 3.10+)
        match opcao:
            case "1":
                cadastrar_produto(produtos)
            case "2":
                listar_produtos(produtos)
            case "3":
                consultar_produto(produtos)
            case "4":
                registrar_entrada(produtos)
            case "5":
                registrar_venda(produtos, estatisticas)
            case "6":
                listar_estoque_baixo(produtos)
            case "7":
                resumo_vendas(produtos, estatisticas)
            case "0":
                print("Aplicação encerrada. Até logo!")
                executando = False
            case _:                                       # qualquer outra coisa = "Outrocaso"
                print("Opção inválida! Tente novamente.")


# Só executa main() quando o arquivo é rodado diretamente (não quando importado)
if __name__ == "__main__":
    main()
