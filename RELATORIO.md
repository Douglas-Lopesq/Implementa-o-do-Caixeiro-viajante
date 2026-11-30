# Relatório Técnico — Caixeiro Viajante (Força Bruta) e Dijkstra

## 1. Visão geral

Este relatório descreve o código do projeto, que implementa dois algoritmos
clássicos sobre grafos:

- **Problema do Caixeiro Viajante (TSP)** por força bruta, enumerando todas
  as permutações dos vértices.
- **Algoritmo de Dijkstra**, para o cálculo do caminho mínimo entre dois
  vértices em grafos ponderados com pesos não negativos.

O projeto também inclui uma interface gráfica (PyQt5) que anima a execução
dos dois algoritmos.

## 2. Representação do grafo

Os grafos são representados por uma **matriz de custos** (matriz de
adjacência ponderada) `matriz[u][v]`:

- um número (peso da aresta) indica que existe aresta de `u` para `v`;
- `None` indica ausência de aresta.

A matriz deve ser quadrada. Essa representação é simples e permite acesso
O(1) ao peso de qualquer aresta, o que é conveniente para os algoritmos
implementados.

## 3. Módulo `caixeiro_viajante.py`

### 3.1 Validação (`_validar_matriz`)

Verifica se a matriz é não vazia e quadrada, lançando `ValueError` caso
contrário. Usada por todas as funções públicas.

### 3.2 Força bruta — TSP

#### `caixeiro_viajante(matriz, origem=0)`

- Fixa a `origem` (eliminando rotações equivalentes).
- Gera todas as permutações dos demais vértices com `itertools.permutations`.
- Para cada permutação monta a rota `(origem, ..., origem)` e calcula o
custo somando os pesos das arestas consecutivas.
- Se alguma aresta for `None`, a rota é marcada inválida (custo infinito).
- Mantém a rota de menor custo.
- Complexidade: O((n-1)!) permutações, cada uma O(n) para calcular o custo,
  totalizando O(n·(n-1)!) = O(n!).
- Retorna `(None, inf)` se não existir ciclo hamiltoniano.

#### `listar_ciclos(matriz, origem=0)`

Gerador que devolve `(rota, custo, valido)` para cada permutação. Útil para
exibir/depurar todas as rotas.

#### `forca_bruta_passos(matriz, origem=0)`

Gerador usado pela GUI. A cada permutação devolve um dicionário com:
- `indice`, `total`: progresso;
- `rota_atual`, `custo_atual`, `rota_valida`;
- `melhor_rota`, `menor_custo`: melhor solução até o momento;
- `mensagem`: descrição textual do passo.

### 3.3 Dijkstra

#### `dijkstra(matriz, origem, destino=None)`

Implementação clássica O(V²) com matriz de adjacência:

1. Inicializa `dist[v] = inf` para todo v, `dist[origem] = 0`.
2. Repete V vezes:
   - seleciona o vértice não visitado de menor `dist`;
   - se for `inf`, interrompe (grafo desconexo);
   - marca como visitado;
   - para cada vizinho não visitado com aresta, relaxa: se
     `dist[u] + peso < dist[v]`, atualiza `dist[v]` e `prev[v] = u`.
3. Se `destino` for informado e alcançável, reconstrói o caminho a partir
   de `prev`.

Retorna dicionário com `distancias`, `predecessores`, `visitados`,
`caminho` e `custo`.

#### `dijkstra_passos(matriz, origem, destino=None)`

Gerador que devolve snapshots do estado para animação:
- estado inicial (distâncias);
- após fixar cada vértice (conjunto de visitados, vértice atual,
  distâncias, predecessores, arestas relaxadas, mensagem);
- passo final com o caminho mínimo.

### 3.4 Grafos padrão

- `grafo_tsp_5()`: grafo completo com 5 vértices.
- `grafo_dijkstra_18()`: grafo com 18 vértices (cadeia principal + arestas
  extras), garantindo conectividade.

### 3.5 `main()`

Executa o exemplo clássico de 4 vértices dos slides: lista todos os ciclos e
exibe o menor.

## 4. Módulo `gui.py`

### 4.1 `GraphCanvas`

Widget de desenho (QPainter) que:
- posiciona os vértices em círculo;
- desenha arestas e pesos (quando o grafo é pequeno);
- destaca a rota/caminho atual em azul;
- destaca a melhor rota (TSP) em verde tracejado;
- colore os vértices visitados (Dijkstra) e destaca o vértice atual.

### 4.2 `BruteForceWidget`

Aba da força bruta:
- controles de origem, velocidade, iniciar/pausar, passo, reiniciar;
- anima `forca_bruta_passos`, atualizando canvas e log.

### 4.3 `DijkstraWidget`

Aba do Dijkstra:
- controles de origem, destino, velocidade, iniciar/pausar, passo, reiniciar;
- anima `dijkstra_passos`, exibindo distâncias e caminho mínimo.

### 4.4 `main()`

Cria a janela principal com abas e executa o loop de eventos Qt.

## 5. Complexidade e viabilidade

- Força bruta TSP: O(n!), viável apenas para n pequeno (n=5 → 24
  permutações).
- Dijkstra com matriz: O(V²), adequado para grafos de tamanho moderado.

## 6. Como executar

```bash
python3 caixeiro_viajante.py   # terminal
python3 gui.py                 # interface grafica
```

## 7. Possíveis extensões

- Heurísticas para TSP (vizinho mais próximo, 2-opt) para grafos maiores.
- Dijkstra com fila de prioridade (heap) para O((V+E) log V).
- Edição interativa do grafo na GUI.
