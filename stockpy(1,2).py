"""
StockPy - Sistema de Gerenciamento de Estoque e Vendas
Desafio 2 - Lógica de Programação - Tema 3 (Etapas 1 e 2)

Requer Python 3.10 ou superior (por causa do match ... case).
Usa apenas a biblioteca padrão: unicodedata (ordenar nomes com acento) e
decimal (arredondamento monetário correto na exibição).

ORGANIZAÇÃO DO PROGRAMA
  1. Funções auxiliares ........ leitura/validação, formatação, busca
  2. Etapa 1 ................... cadastro, listagem, consulta, entrada, venda,
                                 estoque baixo, resumo de vendas
  3. Etapa 2 ................... alterar/excluir, matriz de vendas, estatística,
                                 ranking, recursão, relatório consolidado
  4. Função principal (main) ... menu em loop + match ... case

COMO OS DADOS SÃO GUARDADOS (apenas em memória, sem banco de dados)
  - produtos: LISTA de DICIONÁRIOS (cadastro). Cada produto:
        {"codigo": 1001, "nome": "Mouse Gamer", "categoria": "Periféricos",
         "preco": 89.90, "quantidade": 15, "minimo": 5, "vendidas": 0}
  - vendas: LISTA de DICIONÁRIOS (histórico: um registro por operação). Cada venda:
        {"codigo": 1001, "quantidade": 3, "preco_unitario": 89.90,
         "valor": 269.70, "periodo": 2}          # periodo: 1=Manhã ... 4=Madrugada

  IDEIA CENTRAL: o histórico 'vendas' é a ÚNICA fonte de verdade das vendas.
  Faturamento, unidades, matriz, ranking e relatórios são sempre CALCULADOS a
  partir dele, nunca mantidos em totais separados. Assim os relatórios nunca
  ficam inconsistentes com os registros.
"""

import unicodedata
from decimal import Decimal, ROUND_HALF_UP

# Os quatro períodos comerciais. O período número N fica na posição N-1 da lista
# (e na coluna N-1 da matriz de vendas).
PERIODOS = ["Manhã", "Tarde", "Noite", "Madrugada"]


# =====================================================================
# 1. FUNÇÕES AUXILIARES
# =====================================================================

def formatar_moeda(valor):
    """Converte 89.9 em 'R$ 89,90' (padrão brasileiro, 2 casas decimais).

    Parâmetro: valor (float). Retorno: texto formatado.
    O arredondamento acontece somente aqui, na exibição; os cálculos
    internos usam o valor completo.
    """
    # Decimal + ROUND_HALF_UP = arredondamento "comercial" (774,625 -> 774,63).
    # O arredondamento padrão do Python arredondaria para o par (774,62).
    arredondado = Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    texto = f"{arredondado:,.2f}"                # ex.: '1,234.50'
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def chave_texto(texto):
    """Gera uma chave para ordenar/comparar textos em ordem alfabética.

    Remove acentos e ignora maiúsculas, para que 'Água' venha antes de 'Zebra'
    (sem isso, letras acentuadas iriam para o fim do alfabeto).
    Retorno: texto em minúsculas e sem acentos.
    """
    decomposto = unicodedata.normalize("NFD", texto)    # 'é' vira 'e' + acento
    resultado = ""
    for caractere in decomposto:
        if unicodedata.category(caractere) != "Mn":     # 'Mn' = marca de acento
            resultado += caractere
    return resultado.lower()


def ler_texto_obrigatorio(mensagem):
    """Repete a pergunta até o usuário digitar algo (não aceita vazio)."""
    while True:
        texto = input(mensagem).strip()
        if texto != "":
            return texto
        print("Erro: este campo é obrigatório.")


def ler_inteiro(mensagem, minimo, maximo=None):
    """Lê um número inteiro entre 'minimo' e 'maximo' (maximo é opcional).

    Repete até receber um valor válido. Exemplo:
    ler_inteiro("Quantidade: ", 1) só aceita 1, 2, 3...
    """
    while True:
        entrada = input(mensagem).strip()
        try:
            numero = int(entrada)                # input() devolve texto: converte
        except ValueError:                       # letras, vazio, 2.5...
            print("Erro: digite um número inteiro.")
            continue
        if numero < minimo:
            print(f"Erro: o valor deve ser maior ou igual a {minimo}.")
        elif maximo is not None and numero > maximo:
            print(f"Erro: o valor deve ser menor ou igual a {maximo}.")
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


def ler_sim_nao(mensagem):
    """Pergunta que só aceita 's' ou 'n'. Retorno: True (sim) ou False (não)."""
    while True:
        resposta = input(mensagem).strip().lower()
        if resposta == "s":
            return True
        if resposta == "n":
            return False
        print("Erro: responda com 's' (sim) ou 'n' (não).")


def ler_periodo():
    """Mostra os períodos comerciais e lê a escolha (1 a 4).

    Retorno: número do período (1=Manhã, 2=Tarde, 3=Noite, 4=Madrugada).
    """
    print("Período da operação:")
    for i in range(len(PERIODOS)):
        print(f"  {i + 1} - {PERIODOS[i]}")
    return ler_inteiro("Informe o período (1 a 4): ", 1, len(PERIODOS))


def buscar_produto(produtos, codigo):
    """Busca CONVENCIONAL (com laço for) de um produto pelo código.

    Retorna o dicionário do produto, ou None se não existir. Como devolve o
    próprio dicionário (e não uma cópia), alterá-lo já atualiza a lista.
    """
    for produto in produtos:
        if produto["codigo"] == codigo:
            return produto
    return None


def indice_do_produto(produtos, codigo):
    """Retorna a posição (índice) do produto na lista, ou -1 se não existir."""
    for i in range(len(produtos)):
        if produtos[i]["codigo"] == codigo:
            return i
    return -1


def verificar_estoque(produto):
    """Classifica a situação do estoque (tabela do Requisito 03)."""
    if produto["quantidade"] == 0:
        return "Sem estoque"
    elif produto["quantidade"] <= produto["minimo"]:
        return "Estoque baixo"
    else:
        return "Estoque adequado"


def tem_historico_vendas(vendas, codigo):
    """True se existe pelo menos um registro de venda do produto."""
    for venda in vendas:
        if venda["codigo"] == codigo:
            return True
    return False


def somar_campo(vendas, campo):
    """Soma um campo numérico ('quantidade' ou 'valor') de todos os registros."""
    total = 0
    for venda in vendas:
        total += venda[campo]
    return total


# =====================================================================
# 2. ETAPA 1
# =====================================================================

def exibir_menu():
    """Requisito 01/16 - Apresenta o menu principal completo."""
    print()
    print("=" * 40)
    print("STOCKPY | MENU PRINCIPAL")
    print("=" * 40)
    print(" 1 - Cadastrar produto")
    print(" 2 - Listar produtos")
    print(" 3 - Consultar produto")
    print(" 4 - Registrar entrada no estoque")
    print(" 5 - Registrar venda")
    print(" 6 - Consultar produtos com estoque baixo")
    print(" 7 - Consultar resumo de vendas")
    print(" 8 - Alterar cadastro de produto")
    print(" 9 - Excluir produto")
    print("10 - Visualizar matriz de vendas")
    print("11 - Consultar análise estatística")
    print("12 - Consultar ranking de produtos")
    print("13 - Realizar busca recursiva")
    print("14 - Calcular valor do estoque por recursão")
    print("15 - Gerar relatório consolidado")
    print(" 0 - Encerrar aplicação")


def cadastrar_produto(produtos):
    """Requisito 02 - Cadastro com validação de todas as regras de negócio."""
    print("\n--- CADASTRO DE PRODUTO ---")

    # Regra 1: código único. Repete até digitar um código que ainda não existe.
    while True:
        codigo = ler_inteiro("Código do produto: ", 1)
        if buscar_produto(produtos, codigo) is None:
            break
        print("Erro: já existe um produto com este código.")

    nome = ler_texto_obrigatorio("Nome do produto: ")                    # Regra 2
    categoria = ler_texto_obrigatorio("Categoria: ")                     # Regra 3
    preco = ler_preco("Preço unitário de venda: R$ ")                    # Regra 4
    quantidade = ler_inteiro("Quantidade inicial em estoque: ", 0)       # Regra 5
    minimo = ler_inteiro("Quantidade mínima desejada em estoque: ", 0)   # Regra 6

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

    # Regra 2: inteiro positivo. Com minimo=1, o zero e negativos são rejeitados.
    adicionada = ler_inteiro("Quantidade recebida: ", 1)
    anterior = produto["quantidade"]
    produto["quantidade"] = anterior + adicionada         # Regra 3

    # Regra 4: mostra anterior, adicionada e novo saldo
    print(f"Quantidade anterior: {anterior}")
    print(f"Quantidade adicionada: {adicionada}")
    print(f"Novo saldo disponível: {produto['quantidade']}")


def registrar_venda(produtos, vendas):
    """Requisito 06 (Etapa 1) + Requisito 10 (período da venda, Etapa 2).

    Parâmetros: produtos (cadastro) e vendas (histórico, recebe o novo registro).
    Cada venda aceita é guardada em 'vendas'; todos os relatórios derivam disso.
    """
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

    periodo = ler_periodo()                               # Etapa 2: período da venda

    valor_total = produto["preco"] * quantidade           # Regra 4
    produto["quantidade"] -= quantidade                   # Regra 5
    produto["vendidas"] += quantidade                     # contador do produto

    # Regras 6, 7 e 8: em vez de totais separados, guardamos o registro da
    # operação. Faturamento, unidades e nº de operações saem deste histórico.
    vendas.append({
        "codigo": codigo,
        "quantidade": quantidade,
        "preco_unitario": produto["preco"],   # preço NA DATA da venda
        "valor": valor_total,
        "periodo": periodo,
    })

    print("=" * 36)
    print("VENDA REALIZADA")
    print("=" * 36)
    print(f"Produto: {produto['nome']}")
    print(f"Quantidade: {quantidade}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Valor total: {formatar_moeda(valor_total)}")
    print(f"Período: {PERIODOS[periodo - 1]}")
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
    """Conta produtos com estoque atual <= mínimo. Retorna um inteiro."""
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


def resumo_vendas(produtos, vendas):
    """Requisito 08 - Indicadores comerciais, calculados a partir do histórico."""
    operacoes = len(vendas)
    unidades = somar_campo(vendas, "quantidade")
    faturamento = somar_campo(vendas, "valor")

    print("=" * 36)
    print("RESUMO GERAL DE VENDAS")
    print("=" * 36)
    print(f"Total de produtos: {len(produtos)}")
    print(f"Total de vendas: {operacoes}")
    print(f"Unidades vendidas: {unidades}")
    print(f"Faturamento: {formatar_moeda(faturamento)}")

    ticket = calcular_ticket_medio(faturamento, operacoes)
    if ticket is None:
        print("Ticket médio: nenhuma venda realizada até o momento.")
    else:
        print(f"Ticket médio: {formatar_moeda(ticket)}")

    print(f"Produtos em alerta: {contar_alertas(produtos)}")
    print("=" * 36)


# =====================================================================
# 3. ETAPA 2
# =====================================================================

# ---------- Requisito 09: alterar e excluir ----------

def alterar_produto(produtos):
    """Requisito 09 - Altera nome, categoria, preço e/ou estoque mínimo.

    Regras: o código não muda; os novos valores passam pelas mesmas validações
    do cadastro (mesmas funções de leitura); a quantidade em estoque NÃO pode
    ser editada aqui (só por entrada e venda).
    """
    print("\n--- ALTERAR CADASTRO DE PRODUTO ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:
        print("Produto não encontrado.")
        return

    print(f"Produto selecionado: {produto['codigo']} - {produto['nome']}")
    print("(O código e a quantidade em estoque não podem ser alterados aqui.)")

    editando = True
    while editando:                                       # permite alterar vários campos
        print("\nO que deseja alterar?")
        print(f"1 - Nome ............. {produto['nome']}")
        print(f"2 - Categoria ........ {produto['categoria']}")
        print(f"3 - Preço unitário ... {formatar_moeda(produto['preco'])}")
        print(f"4 - Estoque mínimo ... {produto['minimo']}")
        print("0 - Concluir alterações")
        escolha = input("Opção: ").strip()

        match escolha:
            case "1":
                produto["nome"] = ler_texto_obrigatorio("Novo nome: ")
                print("Nome atualizado.")
            case "2":
                produto["categoria"] = ler_texto_obrigatorio("Nova categoria: ")
                print("Categoria atualizada.")
            case "3":
                produto["preco"] = ler_preco("Novo preço unitário: R$ ")
                print("Preço atualizado. (Vendas já feitas mantêm o preço da época.)")
            case "4":
                produto["minimo"] = ler_inteiro("Novo estoque mínimo: ", 0)
                print("Estoque mínimo atualizado.")
            case "0":
                editando = False
                print("Alterações concluídas.")
            case _:
                print("Opção inválida!")


def excluir_produto(produtos, vendas):
    """Requisito 09 - Exclui um produto, com confirmação.

    Bloqueia a exclusão se o produto tiver histórico de vendas, para não
    quebrar os relatórios de movimentação (matriz, ranking, estatísticas).
    """
    print("\n--- EXCLUIR PRODUTO ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:
        print("Produto não encontrado.")
        return

    if tem_historico_vendas(vendas, codigo):              # Regra 4
        print("Exclusão não permitida: o produto possui histórico de vendas.")
        return

    if ler_sim_nao(f"Confirma a exclusão de '{produto['nome']}'? (s/n): "):   # Regra 3
        produtos.remove(produto)
        print("Produto excluído com sucesso.")
    else:
        print("Exclusão cancelada.")


# ---------- Requisito 10: matriz de vendas ----------

def construir_matriz_vendas(produtos, vendas):
    """Monta a matriz de vendas com LISTAS ANINHADAS.

    - Cada LINHA i corresponde a produtos[i] (mesma ordem do cadastro).
    - Cada COLUNA j corresponde a PERIODOS[j] (0=Manhã ... 3=Madrugada).
    - matriz[i][j] = unidades vendidas do produto i no período j.

    Nada é guardado à parte: a matriz é reconstruída a partir do histórico
    'vendas' toda vez que é chamada, então sempre reflete os registros reais.
    Retorno: lista de listas (len(produtos) linhas x 4 colunas).
    """
    matriz = []
    for produto in produtos:                              # 1) matriz zerada
        linha = []
        for periodo in PERIODOS:
            linha.append(0)
        matriz.append(linha)

    for venda in vendas:                                  # 2) preenche com o histórico
        i = indice_do_produto(produtos, venda["codigo"])  # linha do produto
        j = venda["periodo"] - 1                          # coluna do período
        matriz[i][j] += venda["quantidade"]
    return matriz


def total_por_produto(matriz, i):
    """Total vendido pelo produto da linha i (soma da linha). Retorna inteiro."""
    total = 0
    for quantidade in matriz[i]:
        total += quantidade
    return total


def total_por_periodo(matriz):
    """Total vendido em cada período (soma de cada coluna).

    Retorno: lista com 4 totais, na ordem Manhã, Tarde, Noite, Madrugada.
    """
    totais = []
    for j in range(len(PERIODOS)):
        soma = 0
        for linha in matriz:
            soma += linha[j]
        totais.append(soma)
    return totais


def exibir_matriz_vendas(produtos, vendas):
    """Requisito 10 - Mostra a matriz organizada no terminal, com totais."""
    print("\n--- MATRIZ DE VENDAS (unidades por período) ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return
    if len(vendas) == 0:
        print("Nenhuma venda registrada ainda (matriz zerada).")

    matriz = construir_matriz_vendas(produtos, vendas)

    cabecalho = f"{'Cód.':<6}{'Produto':<20}"
    for nome_periodo in PERIODOS:
        cabecalho += f"{nome_periodo:>11}"
    cabecalho += f"{'Total':>9}"
    print(cabecalho)
    print("-" * len(cabecalho))

    for i in range(len(produtos)):
        linha = f"{produtos[i]['codigo']:<6}{produtos[i]['nome']:<20.19}"
        for quantidade in matriz[i]:
            linha += f"{quantidade:>11}"
        linha += f"{total_por_produto(matriz, i):>9}"
        print(linha)

    print("-" * len(cabecalho))
    totais = total_por_periodo(matriz)
    rodape = f"{'Total por período':<26}"
    soma_geral = 0
    for total in totais:
        rodape += f"{total:>11}"
        soma_geral += total
    rodape += f"{soma_geral:>9}"
    print(rodape)


# ---------- Totais por produto (base de estatística, ranking e relatório) ----------

def calcular_totais_por_produto(produtos, vendas):
    """Calcula, a partir do histórico, as unidades e o faturamento de cada produto.

    Retorno: lista de NOVOS dicionários (um por produto, na ordem do cadastro):
        {"codigo", "nome", "categoria", "unidades", "faturamento"}
    Como são dicionários novos, ordená-los não mexe no cadastro original.
    """
    totais = []
    for produto in produtos:
        unidades = 0
        faturamento = 0.0
        for venda in vendas:
            if venda["codigo"] == produto["codigo"]:
                unidades += venda["quantidade"]
                faturamento += venda["valor"]
        totais.append({
            "codigo": produto["codigo"],
            "nome": produto["nome"],
            "categoria": produto["categoria"],
            "unidades": unidades,
            "faturamento": faturamento,
        })
    return totais


def escolher_destaque(totais, campo, maior):
    """Escolhe o produto com maior (ou menor) valor de 'campo' entre os que venderam.

    Parâmetros: totais (de calcular_totais_por_produto), campo ('unidades' ou
    'faturamento'), maior (True = maior valor, False = menor valor).
    Desempate: nome do produto em ordem alfabética.
    Retorno: dicionário do produto escolhido, ou None se ninguém vendeu.
    """
    escolhido = None
    for item in totais:
        if item["unidades"] == 0:                         # só quem teve vendas
            continue
        if escolhido is None:
            escolhido = item
            continue
        if maior:
            melhor = item[campo] > escolhido[campo]
        else:
            melhor = item[campo] < escolhido[campo]
        empate = item[campo] == escolhido[campo]
        if melhor or (empate and chave_texto(item["nome"]) < chave_texto(escolhido["nome"])):
            escolhido = item
    return escolhido


def acumular_categorias(totais):
    """Soma o faturamento por categoria.

    Retorno: lista de dicionários {"nome": categoria, "faturamento": soma}.
    Categorias que só diferem por maiúsculas/acentos são tratadas como uma só.
    """
    categorias = []
    for item in totais:
        achou = False
        for categoria in categorias:
            if chave_texto(categoria["nome"]) == chave_texto(item["categoria"]):
                categoria["faturamento"] += item["faturamento"]
                achou = True
        if not achou:
            categorias.append({"nome": item["categoria"],
                               "faturamento": item["faturamento"]})
    return categorias


def escolher_categoria_destaque(categorias):
    """Categoria de maior faturamento (desempate alfabético). None se não há vendas."""
    escolhida = None
    for categoria in categorias:
        if categoria["faturamento"] <= 0:
            continue
        if escolhida is None or categoria["faturamento"] > escolhida["faturamento"]:
            escolhida = categoria
        elif (categoria["faturamento"] == escolhida["faturamento"]
              and chave_texto(categoria["nome"]) < chave_texto(escolhida["nome"])):
            escolhida = categoria
    return escolhida


def escolher_periodo_destaque(totais_periodo):
    """Índice do período com mais unidades vendidas, ou -1 se nada foi vendido.

    Empate: vale a ordem Manhã, Tarde, Noite, Madrugada. O '>' estrito faz o
    primeiro período encontrado vencer os empates.
    """
    indice = -1
    maior = 0
    for j in range(len(totais_periodo)):
        if totais_periodo[j] > maior:
            maior = totais_periodo[j]
            indice = j
    return indice


def localizar_extremos_vendas(vendas):
    """Acha a maior e a menor venda (por valor financeiro).

    Retorno: (posicao_maior, posicao_menor) na lista 'vendas', ou (-1, -1) se
    não há vendas. Em empate vale a operação mais antiga.
    """
    if len(vendas) == 0:
        return -1, -1
    pos_maior = 0
    pos_menor = 0
    for i in range(len(vendas)):
        if vendas[i]["valor"] > vendas[pos_maior]["valor"]:
            pos_maior = i
        if vendas[i]["valor"] < vendas[pos_menor]["valor"]:
            pos_menor = i
    return pos_maior, pos_menor


def descrever_venda(produtos, vendas, posicao):
    """Texto com os dados de uma operação de venda (para a análise estatística)."""
    venda = vendas[posicao]
    produto = buscar_produto(produtos, venda["codigo"])
    return (f"Operação nº {posicao + 1} - {produto['nome']} "
            f"({venda['quantidade']} un.) - {formatar_moeda(venda['valor'])} "
            f"- {PERIODOS[venda['periodo'] - 1]}")


# ---------- Requisito 11: análise estatística ----------

def analise_estatistica(produtos, vendas):
    """Requisito 11 - Indicadores estatísticos das operações comerciais."""
    print("\n" + "=" * 52)
    print("ANÁLISE ESTATÍSTICA DE VENDAS")
    print("=" * 52)

    if len(produtos) == 0:
        print("Nenhum produto cadastrado. Não há dados para analisar.")
        return

    faturamento = somar_campo(vendas, "valor")
    unidades = somar_campo(vendas, "quantidade")
    totais = calcular_totais_por_produto(produtos, vendas)
    mais = escolher_destaque(totais, "unidades", True)
    menos = escolher_destaque(totais, "unidades", False)
    pos_maior, pos_menor = localizar_extremos_vendas(vendas)
    ticket = calcular_ticket_medio(faturamento, len(vendas))

    print(f"Faturamento total: {formatar_moeda(faturamento)}")
    print(f"Total de unidades vendidas: {unidades}")
    if ticket is None:
        print("Ticket médio: nenhuma venda realizada.")
    else:
        print(f"Ticket médio: {formatar_moeda(ticket)}")

    if mais is None:
        print("Produto mais vendido: nenhuma venda realizada.")
        print("Produto menos vendido: nenhuma venda realizada.")
        print("Maior venda: nenhuma venda realizada.")
        print("Menor venda: nenhuma venda realizada.")
    else:
        print(f"Produto mais vendido: {mais['nome']} ({mais['unidades']} un.)")
        print(f"Produto menos vendido: {menos['nome']} ({menos['unidades']} un.)")
        print("Maior venda: " + descrever_venda(produtos, vendas, pos_maior))
        print("Menor venda: " + descrever_venda(produtos, vendas, pos_menor))

    # Valor do estoque: VE = soma de (preço x quantidade), pela função recursiva
    valor_estoque = calcular_valor_estoque_recursivo(produtos, 0)
    print(f"Valor estimado do estoque: {formatar_moeda(valor_estoque)}")
    print("(Calculado pelo preço de venda, não pelo custo contábil.)")
    print("=" * 52)


# ---------- Requisito 12: ranking ----------

def vem_antes(a, b):
    """Critério do ranking: True se o item 'a' deve ficar antes do item 'b'.

    Mais unidades vendidas vêm primeiro; em empate, nome em ordem alfabética.
    """
    if a["unidades"] != b["unidades"]:
        return a["unidades"] > b["unidades"]
    return chave_texto(a["nome"]) < chave_texto(b["nome"])


def ordenar_ranking(itens):
    """Ordena o ranking com o método BOLHA (Bubble Sort) visto na disciplina.

    Trabalha sobre uma CÓPIA da lista (itens[:]), então a lista original e,
    principalmente, o cadastro de produtos NÃO mudam de ordem.
    Retorno: nova lista ordenada.
    """
    lista = itens[:]                                      # cópia da lista
    n = len(lista)
    for i in range(n - 1, 0, -1):                         # a cada passada, o "pior"
        for j in range(i):                                # vai para o fim
            if vem_antes(lista[j + 1], lista[j]):
                lista[j], lista[j + 1] = lista[j + 1], lista[j]   # troca
    return lista


def exibir_ranking(produtos, vendas):
    """Requisito 12 - Ranking dos produtos por unidades vendidas (decrescente)."""
    print("\n--- RANKING DE PRODUTOS MAIS VENDIDOS ---")
    totais = calcular_totais_por_produto(produtos, vendas)

    vendidos = []                                         # regra 1: só quem vendeu
    for item in totais:
        if item["unidades"] > 0:
            vendidos.append(item)

    if len(vendidos) == 0:
        print("Nenhuma venda registrada: não há ranking para exibir.")
        return

    ranking = ordenar_ranking(vendidos)
    print(f"{'Pos.':<6}{'Cód.':<7}{'Produto':<22}{'Categoria':<16}"
          f"{'Unid.':>6}{'Faturamento':>15}")
    print("-" * 72)
    for i in range(len(ranking)):
        item = ranking[i]
        print(f"{str(i + 1) + 'º':<6}{item['codigo']:<7}{item['nome']:<22.21}"
              f"{item['categoria']:<16.15}{item['unidades']:>6}"
              f"{formatar_moeda(item['faturamento']):>15}")


# ---------- Requisitos 13 e 14: recursividade ----------

def buscar_produto_recursivo(produtos, codigo, indice, rastrear=False):
    """Requisito 13 - Busca um produto pelo código usando RECURSÃO (sem for/while).

    Parâmetros:
      produtos: lista de produtos
      codigo:   código procurado
      indice:   posição da lista que esta chamada deve examinar (começa em 0)
      rastrear: se True, imprime a pilha de chamadas (uso didático)
    Retorno: o dicionário do produto, ou None se não existir.

    Como funciona: cada chamada olha UM produto e, se não for o procurado,
    delega o resto da busca para outra chamada com indice + 1.
    """
    recuo = "  " * indice                                 # só para o rastreio

    # CASO-BASE 1: passou do fim da lista -> não achou
    if indice >= len(produtos):
        if rastrear:
            print(f"{recuo}[caso-base] índice {indice}: fim da lista -> retorna None")
        return None

    # CASO-BASE 2: achou o produto neste índice
    if produtos[indice]["codigo"] == codigo:
        if rastrear:
            print(f"{recuo}[caso-base] índice {indice}: código {codigo} ENCONTRADO "
                  f"-> retorna '{produtos[indice]['nome']}'")
        return produtos[indice]

    # CASO RECURSIVO: não é este; continua a busca no próximo índice
    if rastrear:
        print(f"{recuo}[chamada] índice {indice}: código {produtos[indice]['codigo']}"
              f" != {codigo} -> chama índice {indice + 1}")
    resultado = buscar_produto_recursivo(produtos, codigo, indice + 1, rastrear)
    if rastrear:
        print(f"{recuo}[retorno] índice {indice}: devolve o resultado recebido")
    return resultado


def calcular_valor_estoque_recursivo(produtos, indice, rastrear=False):
    """Requisito 14 - Valor estimado do estoque por RECURSÃO (sem for/while).

    VE = soma de (preço unitário atual x quantidade disponível) de cada produto.

    Parâmetros:
      produtos: lista de produtos
      indice:   produto que esta chamada processa (começa em 0)
      rastrear: se True, imprime a pilha de chamadas e os retornos
    Retorno: soma (float) dos valores do produto 'indice' até o último.

    Cada chamada processa UM produto e soma o seu valor ao que a chamada
    seguinte devolver. Os valores vão sendo acumulados na VOLTA da recursão.
    Obs.: o limite de recursão do Python (~1000) basta para este protótipo.
    """
    recuo = "  " * indice

    # CASO-BASE: não há mais produtos -> a soma do "resto vazio" é zero
    if indice >= len(produtos):
        if rastrear:
            print(f"{recuo}[caso-base] índice {indice}: lista acabou -> retorna "
                  f"{formatar_moeda(0.0)}")
        return 0.0

    produto = produtos[indice]
    valor_produto = produto["preco"] * produto["quantidade"]
    if rastrear:
        print(f"{recuo}[chamada] índice {indice}: {produto['nome']} = "
              f"{formatar_moeda(produto['preco'])} x {produto['quantidade']} = "
              f"{formatar_moeda(valor_produto)}")

    # CASO RECURSIVO: pede ao próximo nível a soma do restante da lista
    resto = calcular_valor_estoque_recursivo(produtos, indice + 1, rastrear)
    total = valor_produto + resto                         # acumula na volta
    if rastrear:
        print(f"{recuo}[retorno] índice {indice}: {formatar_moeda(valor_produto)} + "
              f"{formatar_moeda(resto)} = {formatar_moeda(total)}")
    return total


def executar_busca_recursiva(produtos):
    """Requisito 13 - Executa a busca recursiva e compara com a busca convencional."""
    print("\n--- BUSCA RECURSIVA DE PRODUTO ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return

    codigo = ler_inteiro("Informe o código do produto: ", 1)
    rastrear = ler_sim_nao("Exibir o rastreio das chamadas recursivas? (s/n): ")

    print()
    recursivo = buscar_produto_recursivo(produtos, codigo, 0, rastrear)
    convencional = buscar_produto(produtos, codigo)

    print()
    if recursivo is None:
        print("Busca recursiva: produto NÃO encontrado (retornou None).")
    else:
        print(f"Busca recursiva: encontrou '{recursivo['nome']}'.")
    if convencional is None:
        print("Busca convencional: produto NÃO encontrado (retornou None).")
    else:
        print(f"Busca convencional: encontrou '{convencional['nome']}'.")

    # 'is' compara se são exatamente o mesmo objeto (ou ambos None)
    if recursivo is convencional:
        print("Comparação: as duas buscas produziram o MESMO resultado.")
    else:
        print("Comparação: resultados DIFERENTES (isso não deveria ocorrer).")


def executar_estoque_recursivo(produtos):
    """Requisito 14 - Mostra o valor do estoque calculado por recursão."""
    print("\n--- VALOR DO ESTOQUE POR RECURSÃO ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado. Valor do estoque: " + formatar_moeda(0.0))
        return

    rastrear = ler_sim_nao("Exibir o rastreio das chamadas recursivas? (s/n): ")
    print()
    valor = calcular_valor_estoque_recursivo(produtos, 0, rastrear)
    print(f"\nValor estimado do estoque: {formatar_moeda(valor)}")
    print("(Calculado pelo preço de venda, não pelo custo contábil.)")


# ---------- Requisito 15: relatório consolidado ----------

def relatorio_consolidado(produtos, vendas):
    """Requisito 15 - Relatório gerencial com todos os indicadores.

    Tudo é calculado a partir de 'produtos' e 'vendas', garantindo consistência
    com os registros operacionais.
    """
    print("\n" + "=" * 52)
    print("RELATÓRIO GERENCIAL CONSOLIDADO")
    print("=" * 52)

    if len(produtos) == 0:
        print("Nenhum produto cadastrado. Não há dados para o relatório.")
        return

    totais = calcular_totais_por_produto(produtos, vendas)
    categorias = acumular_categorias(totais)
    matriz = construir_matriz_vendas(produtos, vendas)
    por_periodo = total_por_periodo(matriz)

    disponiveis = 0
    for produto in produtos:
        disponiveis += produto["quantidade"]

    faturamento = somar_campo(vendas, "valor")
    ticket = calcular_ticket_medio(faturamento, len(vendas))
    mais_vendido = escolher_destaque(totais, "unidades", True)
    maior_fat = escolher_destaque(totais, "faturamento", True)
    categoria_top = escolher_categoria_destaque(categorias)
    indice_periodo = escolher_periodo_destaque(por_periodo)

    print(f"Produtos cadastrados: {len(produtos)}")
    print(f"Categorias existentes: {len(categorias)}")
    print(f"Unidades disponíveis em estoque: {disponiveis}")
    print(f"Unidades vendidas: {somar_campo(vendas, 'quantidade')}")
    print(f"Operações de venda: {len(vendas)}")
    print(f"Faturamento acumulado: {formatar_moeda(faturamento)}")
    if ticket is None:
        print("Ticket médio: nenhuma venda realizada.")
    else:
        print(f"Ticket médio: {formatar_moeda(ticket)}")
    print("Valor estimado do estoque: "
          + formatar_moeda(calcular_valor_estoque_recursivo(produtos, 0)))

    if mais_vendido is None:
        print("Produto mais vendido: nenhuma venda realizada.")
        print("Produto com maior faturamento: nenhuma venda realizada.")
        print("Categoria com maior faturamento: nenhuma venda realizada.")
    else:
        print(f"Produto mais vendido: {mais_vendido['nome']} "
              f"({mais_vendido['unidades']} un.)")
        print(f"Produto com maior faturamento: {maior_fat['nome']} "
              f"({formatar_moeda(maior_fat['faturamento'])})")
        print(f"Categoria com maior faturamento: {categoria_top['nome']} "
              f"({formatar_moeda(categoria_top['faturamento'])})")

    print(f"Produtos em estoque baixo: {contar_alertas(produtos)}")
    if indice_periodo == -1:
        print("Período com mais vendas: nenhuma venda realizada.")
    else:
        print(f"Período com mais vendas: {PERIODOS[indice_periodo]} "
              f"({por_periodo[indice_periodo]} un.)")
    print("=" * 52)


# =====================================================================
# 4. PROGRAMA PRINCIPAL
# =====================================================================

def main():
    produtos = []                                         # cadastro
    vendas = []                                           # histórico de vendas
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
                registrar_venda(produtos, vendas)
            case "6":
                listar_estoque_baixo(produtos)
            case "7":
                resumo_vendas(produtos, vendas)
            case "8":
                alterar_produto(produtos)
            case "9":
                excluir_produto(produtos, vendas)
            case "10":
                exibir_matriz_vendas(produtos, vendas)
            case "11":
                analise_estatistica(produtos, vendas)
            case "12":
                exibir_ranking(produtos, vendas)
            case "13":
                executar_busca_recursiva(produtos)
            case "14":
                executar_estoque_recursivo(produtos)
            case "15":
                relatorio_consolidado(produtos, vendas)
            case "0":
                print("Aplicação encerrada. Até logo!")
                executando = False
            case _:                                       # qualquer outra coisa = "Outrocaso"
                print("Opção inválida! Tente novamente.")


# Só executa main() quando o arquivo é rodado diretamente (não quando importado)
if __name__ == "__main__":
    main()
