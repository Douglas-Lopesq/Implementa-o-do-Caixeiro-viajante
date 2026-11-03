from itertools import permutations
from math import inf


def caixeiro_viajante(matriz, origem=0):
    """Retorna o menor ciclo hamiltoniano como (rota, custo).

    A matriz representa um grafo direcionado ou não direcionado.
    Use None para indicar que não existe aresta entre dois vértices.
    A rota retornada repete a origem no final. Retorna (None, inf) se
    não houver ciclo que visite todos os vértices.
    """
    quantidade = len(matriz)
    if quantidade == 0:
        raise ValueError("A matriz do grafo não pode ser vazia.")
    if any(len(linha) != quantidade for linha in matriz):
        raise ValueError("A matriz de custos deve ser quadrada.")
    if not 0 <= origem < quantidade:
        raise ValueError("A origem deve ser um índice válido da matriz.")

    demais_vertices = [vertice for vertice in range(quantidade) if vertice != origem]
    menor_custo = inf
    melhor_rota = None

    for ordem in permutations(demais_vertices):
        rota = (origem, *ordem, origem)
        custo = 0

        for atual, proximo in zip(rota, rota[1:]):
            peso = matriz[atual][proximo]
            if peso is None:
                custo = inf
                break
            custo += peso

        if custo < menor_custo:
            menor_custo = custo
            melhor_rota = rota

    if melhor_rota is None:
        return None, inf
    return list(melhor_rota), menor_custo


def listar_ciclos(matriz, origem=0):
    """Gera cada ciclo possível uma vez, mantendo a origem fixa."""
    quantidade = len(matriz)
    if quantidade == 0 or any(len(linha) != quantidade for linha in matriz):
        raise ValueError("A matriz de custos deve ser quadrada e não vazia.")
    if not 0 <= origem < quantidade:
        raise ValueError("A origem deve ser um índice válido da matriz.")

    demais_vertices = [vertice for vertice in range(quantidade) if vertice != origem]
    for ordem in permutations(demais_vertices):
        rota = (origem, *ordem, origem)
        custo = 0
        for atual, proximo in zip(rota, rota[1:]):
            peso = matriz[atual][proximo]
            if peso is None:
                custo = inf
                break
            custo += peso
        yield list(rota), custo


def main():
    # Vértices 0..3 correspondem a v1..v4 no exemplo dos slides.
    matriz = [
        [None, 1, 4, 6],
        [1, None, 2, 3],
        [4, 2, None, 3],
        [6, 3, 3, None],
    ]

    print("Ciclos possíveis (origem v1):")
    for rota, custo in listar_ciclos(matriz):
        texto_rota = " -> ".join(f"v{vertice + 1}" for vertice in rota)
        custo_texto = "inexistente" if custo == inf else str(custo)
        print(f"{texto_rota}: custo {custo_texto}")

    rota, custo = caixeiro_viajante(matriz)
    if rota is None:
        print("\nNão existe um ciclo que percorra todos os vértices.")
    else:
        texto_rota = " -> ".join(f"v{vertice + 1}" for vertice in rota)
        print(f"\nMenor ciclo: {texto_rota}")
        print(f"Custo mínimo: {custo}")


if __name__ == "__main__":
    main()