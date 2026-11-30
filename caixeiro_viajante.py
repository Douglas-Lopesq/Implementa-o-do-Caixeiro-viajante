from itertools import permutations
from math import inf, factorial
import random


def _validar_matriz(matriz):
    quantidade = len(matriz)
    if quantidade == 0:
        raise ValueError("A matriz do grafo nao pode ser vazia.")
    if any(len(linha) != quantidade for linha in matriz):
        raise ValueError("A matriz de custos deve ser quadrada.")
    return quantidade


def formatar_rota(rota, prefixo="v"):
    if rota is None:
        return "inexistente"
    return " -> ".join(f"{prefixo}{vertice + 1}" for vertice in rota)


def caixeiro_viajante(matriz, origem=0):
    quantidade = _validar_matriz(matriz)
    if not 0 <= origem < quantidade:
        raise ValueError("A origem deve ser um indice valido da matriz.")

    demais_vertices = [vertice for vertice in range(quantidade) if vertice != origem]
    menor_custo = inf
    melhor_rota = None

    for ordem in permutations(demais_vertices):
        rota = (origem, *ordem, origem)
        custo = 0
        valido = True

        for atual, proximo in zip(rota, rota[1:]):
            peso = matriz[atual][proximo]
            if peso is None:
                custo = inf
                valido = False
                break
            custo += peso

        if valido and custo < menor_custo:
            menor_custo = custo
            melhor_rota = rota

    if melhor_rota is None:
        return None, inf
    return list(melhor_rota), menor_custo


def listar_ciclos(matriz, origem=0):
    quantidade = _validar_matriz(matriz)
    if not 0 <= origem < quantidade:
        raise ValueError("A origem deve ser um indice valido da matriz.")

    demais_vertices = [vertice for vertice in range(quantidade) if vertice != origem]
    for ordem in permutations(demais_vertices):
        rota = (origem, *ordem, origem)
        custo = 0
        valido = True
        for atual, proximo in zip(rota, rota[1:]):
            peso = matriz[atual][proximo]
            if peso is None:
                custo = inf
                valido = False
                break
            custo += peso
        yield list(rota), custo, valido


def forca_bruta_passos(matriz, origem=0):
    quantidade = _validar_matriz(matriz)
    if not 0 <= origem < quantidade:
        raise ValueError("A origem deve ser um indice valido da matriz.")

    demais_vertices = [vertice for vertice in range(quantidade) if vertice != origem]
    total = factorial(len(demais_vertices))
    menor_custo = inf
    melhor_rota = None
    indice = 0

    for ordem in permutations(demais_vertices):
        indice += 1
        rota = (origem, *ordem, origem)
        custo = 0
        valido = True

        for atual, proximo in zip(rota, rota[1:]):
            peso = matriz[atual][proximo]
            if peso is None:
                custo = inf
                valido = False
                break
            custo += peso

        atualizou = False
        if valido and custo < menor_custo:
            menor_custo = custo
            melhor_rota = list(rota)
            atualizou = True

        if valido:
            mensagem = ("Permutacao %d/%d: custo %s." % (indice, total, custo)
                        + (" Novo melhor!" if atualizou else ""))
        else:
            mensagem = "Permutacao %d/%d: rota invalida (sem aresta)." % (indice, total)

        yield {
            "indice": indice,
            "total": total,
            "rota_atual": list(rota),
            "custo_atual": custo,
            "rota_valida": valido,
            "melhor_rota": None if melhor_rota is None else list(melhor_rota),
            "menor_custo": menor_custo,
            "mensagem": mensagem,
        }


def dijkstra(matriz, origem, destino=None):
    quantidade = _validar_matriz(matriz)
    if not 0 <= origem < quantidade:
        raise ValueError("A origem deve ser um indice valido da matriz.")
    if destino is not None and not 0 <= destino < quantidade:
        raise ValueError("O destino deve ser um indice valido da matriz.")

    INF = inf
    dist = [INF] * quantidade
    prev = [None] * quantidade
    visitado = [False] * quantidade
    dist[origem] = 0
    ordem_visitados = []

    for _ in range(quantidade):
        u = None
        for i in range(quantidade):
            if not visitado[i] and (u is None or dist[i] < dist[u]):
                u = i
        if u is None or dist[u] == INF:
            break
        visitado[u] = True
        ordem_visitados.append(u)

        if u == destino:
            break

        for v in range(quantidade):
            peso = matriz[u][v]
            if peso is None or visitado[v]:
                continue
            nova = dist[u] + peso
            if nova < dist[v]:
                dist[v] = nova
                prev[v] = u

    caminho = None
    custo = INF
    if destino is not None and dist[destino] != INF:
        custo = dist[destino]
        caminho = []
        atual = destino
        while atual is not None:
            caminho.append(atual)
            atual = prev[atual]
        caminho.reverse()
        if not caminho or caminho[0] != origem:
            caminho = None
            custo = INF

    return {
        "distancias": dist,
        "predecessores": prev,
        "visitados": ordem_visitados,
        "caminho": caminho,
        "custo": custo,
    }


def dijkstra_passos(matriz, origem, destino=None):
    quantidade = _validar_matriz(matriz)
    if not 0 <= origem < quantidade:
        raise ValueError("A origem deve ser um indice valido da matriz.")
    if destino is not None and not 0 <= destino < quantidade:
        raise ValueError("O destino deve ser um indice valido da matriz.")

    INF = inf
    dist = [INF] * quantidade
    prev = [None] * quantidade
    visitado = [False] * quantidade
    dist[origem] = 0
    visitados = set()

    yield {
        "visitados": set(visitados),
        "atual": None,
        "distancias": list(dist),
        "predecessores": list(prev),
        "relaxados": [],
        "mensagem": "Inicializacao: dist[%d] = 0, demais = infinito." % origem,
        "concluido": False,
        "caminho": None,
        "custo": None,
    }

    while True:
        u = None
        for i in range(quantidade):
            if not visitado[i] and (u is None or dist[i] < dist[u]):
                u = i
        if u is None or dist[u] == INF:
            break

        visitado[u] = True
        visitados.add(u)

        relaxados = []
        for v in range(quantidade):
            peso = matriz[u][v]
            if peso is None or visitado[v]:
                continue
            nova = dist[u] + peso
            if nova < dist[v]:
                dist[v] = nova
                prev[v] = u
                relaxados.append((u, v, nova))

        concluido = False
        caminho = None
        custo = None
        if destino is not None and u == destino:
            concluido = True
        if destino is None and len(visitados) == quantidade:
            concluido = True

        if concluido:
            if destino is not None and dist[destino] != INF:
                custo = dist[destino]
                caminho = []
                atual = destino
                while atual is not None:
                    caminho.append(atual)
                    atual = prev[atual]
                caminho.reverse()
                if not caminho or caminho[0] != origem:
                    caminho = None
                    custo = INF

        mensagem = "Vertice %d fixado com distancia %s. Relaxadas %d aresta(s)." % (u, dist[u], len(relaxados))
        if concluido:
            mensagem = mensagem + " Algoritmo concluido."

        yield {
            "visitados": set(visitados),
            "atual": u,
            "distancias": list(dist),
            "predecessores": list(prev),
            "relaxados": relaxados,
            "mensagem": mensagem,
            "concluido": concluido,
            "caminho": caminho,
            "custo": custo,
        }

        if concluido:
            break

    caminho_final = None
    custo_final = None
    if destino is not None and dist[destino] != INF:
        custo_final = dist[destino]
        caminho_final = []
        atual = destino
        while atual is not None:
            caminho_final.append(atual)
            atual = prev[atual]
        caminho_final.reverse()
        if not caminho_final or caminho_final[0] != origem:
            caminho_final = None
            custo_final = INF

    yield {
        "visitados": set(visitados),
        "atual": None,
        "distancias": list(dist),
        "predecessores": list(prev),
        "relaxados": [],
        "mensagem": "Execucao finalizada.",
        "concluido": True,
        "caminho": caminho_final,
        "custo": custo_final,
    }


def grafo_tsp_5():
    return [
        [None, 2, 9, 10, 7],
        [2, None, 6, 4, 3],
        [9, 6, None, 8, 5],
        [10, 4, 8, None, 6],
        [7, 3, 5, 6, None],
    ]


def grafo_dijkstra_18():
    n = 18
    matriz = [[None] * n for _ in range(n)]

    for i in range(n - 1):
        peso = (i * 3 + 5) % 9 + 1
        matriz[i][i + 1] = peso
        matriz[i + 1][i] = peso

    extras = [
        (0, 5, 12), (2, 8, 7), (3, 10, 9), (5, 12, 6),
        (7, 14, 11), (9, 16, 8), (11, 17, 5), (4, 15, 10),
        (6, 13, 4), (1, 9, 15), (8, 15, 6), (12, 17, 9),
    ]
    for u, v, peso in extras:
        matriz[u][v] = peso
        matriz[v][u] = peso

    return matriz


def gerar_grafo_aleatorio(
    quantidade,
    completo=True,
    peso_min=1,
    peso_max=15,
    densidade=0.45,
    seed=None,
):
    """Gera uma matriz de adjacencia simetrica com pesos aleatorios."""
    if quantidade < 2:
        raise ValueError("O grafo deve possuir ao menos 2 vertices.")
    if peso_min < 0 or peso_max < peso_min:
        raise ValueError("Intervalo de pesos invalido.")

    rng = random.Random(seed)
    matriz = [[None] * quantidade for _ in range(quantidade)]

    if completo:
        for i in range(quantidade):
            for j in range(i + 1, quantidade):
                peso = rng.randint(peso_min, peso_max)
                matriz[i][j] = peso
                matriz[j][i] = peso
        return matriz

    # Garante conectividade via arvore geradora aleatoria
    ordem = list(range(quantidade))
    rng.shuffle(ordem)
    for idx in range(1, quantidade):
        u = ordem[idx]
        v = ordem[rng.randrange(0, idx)]
        peso = rng.randint(peso_min, peso_max)
        matriz[u][v] = peso
        matriz[v][u] = peso

    for i in range(quantidade):
        for j in range(i + 1, quantidade):
            if matriz[i][j] is None and rng.random() < densidade:
                peso = rng.randint(peso_min, peso_max)
                matriz[i][j] = peso
                matriz[j][i] = peso

    return matriz


def redimensionar_grafo(
    matriz,
    nova_quantidade,
    completo=True,
    peso_min=1,
    peso_max=15,
    seed=None,
):
    """Redimensiona a matriz preservando pesos existentes e conectando novos vertices."""
    if nova_quantidade < 2:
        raise ValueError("O grafo deve possuir ao menos 2 vertices.")

    antiga = _validar_matriz(matriz)
    rng = random.Random(seed)
    nova = [[None] * nova_quantidade for _ in range(nova_quantidade)]

    comum = min(antiga, nova_quantidade)
    for i in range(comum):
        for j in range(comum):
            if i != j:
                nova[i][j] = matriz[i][j]

    for i in range(comum, nova_quantidade):
        if completo:
            for j in range(i):
                peso = rng.randint(peso_min, peso_max)
                nova[i][j] = peso
                nova[j][i] = peso
        else:
            # Conecta cada novo vertice a 1-2 vertices anteriores para manter conexo
            alvos = rng.sample(range(i), k=min(2, i))
            for j in alvos:
                peso = rng.randint(peso_min, peso_max)
                nova[i][j] = peso
                nova[j][i] = peso

    return nova


def main():
    matriz = [
        [None, 1, 4, 6],
        [1, None, 2, 3],
        [4, 2, None, 3],
        [6, 3, 3, None],
    ]

    print("Ciclos possiveis (origem v1):")
    for rota, custo, valido in listar_ciclos(matriz):
        texto_rota = " -> ".join("v%d" % (vertice + 1) for vertice in rota)
        custo_texto = "inexistente" if custo == inf else str(custo)
        print("%s: custo %s" % (texto_rota, custo_texto))

    rota, custo = caixeiro_viajante(matriz)
    if rota is None:
        print("\nNao existe um ciclo que percorra todos os vertices.")
    else:
        texto_rota = " -> ".join("v%d" % (vertice + 1) for vertice in rota)
        print("\nMenor ciclo: %s" % texto_rota)
        print("Custo minimo: %s" % custo)


if __name__ == "__main__":
    main()
