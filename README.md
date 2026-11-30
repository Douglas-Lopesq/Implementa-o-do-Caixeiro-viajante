# Caixeiro Viajante (Força Bruta) e Dijkstra

Projeto da disciplina **Estrutura de Dados Não Linear**. Implementa dois
algoritmos clássicos de grafos:

1. **Problema do Caixeiro Viajante (TSP)** resolvido por **força bruta**,
   enumerando todas as permutações dos vértices (exceto a origem fixa).
2. **Caminho mínimo** pelo **algoritmo de Dijkstra** em grafos ponderados
   com pesos não negativos.

A aplicação possui uma **interface gráfica (PyQt5)** que anima a execução
dos dois algoritmos, mostrando o grafo, as rotas/caminhos explorados e os
custos calculados em cada passo.

## Estrutura do projeto

- `caixeiro_viajante.py` — algoritmos (força bruta, Dijkstra), geradores de
  passos para animação e grafos padrão (5 e 18 vértices).
- `gui.py` — interface gráfica PyQt5.
- `README.md` — este arquivo.
- `RELATORIO.md` — relatório técnico detalhado sobre o código.
- `Aula 5 - Caxeiro Viajante.pdf` / `6-AlgDijkstra.pdf` — material de aula.

## Requisitos

- Python 3.10+
- PyQt5

Instalação (exemplo):

```bash
pip install PyQt5
```

## Como executar

### Algoritmos no terminal

```bash
python3 caixeiro_viajante.py
```

### Interface gráfica

```bash
python3 gui.py
```

Em ambientes sem display (servidor/CI), use o backend offscreen:

```bash
QT_QPA_PLATFORM=offscreen python3 gui.py
```

## Funcionalidades da GUI

- Aba **Força Bruta (TSP - 5 vértices)**: anima a enumeração das
  permutações, destacando a rota atual (azul) e a melhor rota encontrada
  (verde tracejado), além do custo mínimo.
- Aba **Dijkstra (18 vértices)**: anima a fixação dos vértices, as
  relaxações e exibe as distâncias e o caminho mínimo final.
- Controles de origem/destino, velocidade, iniciar/pausar, passo a passo e
  reiniciar.

## Observações

- O grafo do TSP é completo com 5 vértices (força bruta viável: 4! = 24
  permutações).
- O grafo do Dijkstra possui 18 vértices e arestas não negativas.
- `None` na matriz indica ausência de aresta.
