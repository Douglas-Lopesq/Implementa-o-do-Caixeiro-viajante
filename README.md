# Caixeiro Viajante (Força Bruta) e Dijkstra — Colmeia de Grafos

Projeto da disciplina **Estrutura de Dados Não Linear**. Implementa dois
algoritmos clássicos de grafos em uma **interface gráfica temática de colmeia**,
onde uma abelha animada voa em direção aos alvéolos (vértices) conforme os
algoritmos exploram as rotas:

1. **Problema do Caixeiro Viajante (TSP)** resolvido por **força bruta**,
   enumerando todas as permutações dos vértices (exceto a origem fixa).
2. **Caminho mínimo** pelo **algoritmo de Dijkstra** em grafos ponderados
   com pesos não negativos.

## Tecnologias utilizadas

- **Python 3 (3.10+)** — linguagem principal do projeto, escolhida pela
  clareza na implementação de algoritmos de grafos, geradores (`yield`) para
  execução passo a passo e tipagem dinâmica para matrizes de adjacência.
- **Biblioteca Padrão do Python**:
  - `itertools` (`permutations`) — geração das permutações de rotas no TSP
    por força bruta.
  - `math` (`inf`, `factorial`, funções trigonométricas e geométricas) —
    cálculo de custos infinitos, total de permutações e posicionamento/rotação
    da abelha e dos alvéolos hexagonais.
  - `random` (`Random`) — geração de grafos aleatórios (completos ou conexos
    esparsos) e redimensionamento preservando arestas existentes.
  - `os` e `sys` — resolução de caminhos dos recursos gráficos (`assets/`) e
    inicialização da aplicação.
- **PyQt5 (bindings Qt 5 para Python)** — framework responsável por toda a
  interface gráfica desktop:
  - **`PyQt5.QtWidgets`** — construção da janela principal (`QMainWindow`),
    barra de menus (`QMenuBar`), abas (`QTabWidget`), painel dividido
    (`QSplitter`), tabela editável da matriz de custos (`QTableWidget`),
    diálogos de edição de arestas (`QDialog`) e controles (`QSpinBox`,
    `QComboBox`, `QSlider`, `QPushButton`).
  - **`PyQt5.QtGui`** — renderização vetorial customizada com `QPainter`,
    `QPainterPath` (curvas de Bézier quadráticas para evitar sobreposição de
    arestas), `QPolygonF` (alvéolos hexagonais), `QRadialGradient` (efeito de
    mel nos alvéolos visitados) e `QPixmap` (textura ladrilhada da colmeia e
    sprite rotacionado da abelha).
  - **`PyQt5.QtCore`** — loop de animação em tempo real com `QTimer`
    (intervalos de 20 ms para suavizar o voo da abelha e o rastro de pólen),
    geometria (`QPointF`, `QRectF`) e sinais customizados (`pyqtSignal`).
  - **Qt Style Sheets (QSS)** — estilização visual da aplicação com paleta
    em tons de mel, âmbar e madeira.
- **Assets gráficos em PNG (`assets/`)** — sprites em pixel art usados no
  canvas (`bee.png` com canal alfa transparente para a abelha e
  `honeycomb.png` como padrão contínuo de favo de mel).

## Estrutura do projeto

- `caixeiro_viajante.py` — algoritmos (força bruta e Dijkstra), geradores de
  passos para animação, grafos padrão (5 e 18 vértices), gerador aleatório e
  redimensionamento de matrizes.
- `gui.py` — interface gráfica PyQt5 em tema de colmeia (`HiveMainWindow`,
  `HiveSimulatorWidget`, `HiveCanvas` e `EdgeEditDialog`).
- `assets/` — imagens usadas na interface (`bee.png` e `honeycomb.png`).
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

- **Aba Caixeiro Viajante (Força Bruta)**: anima a abelha percorrendo as rotas
  entre os alvéolos, destacando a rota atual (azul) e a melhor rota
  encontrada (verde tracejado), além do custo mínimo.
- **Aba Dijkstra (Menor Trajeto)**: anima a abelha voando em direção a cada
  alvéolo fixado, destaca relaxamentos de arestas, exibe as distâncias em cada
  alvéolo e percorre o caminho mínimo final.
- **Menu da Colmeia (Quantidade e Grafos)**:
  - Alteração da quantidade de alvéolos (vértices) com preservação dos custos
    já configurados.
  - Seleção de grafos padrão (TSP 5 vértices, Dijkstra 18 vértices) ou
    geração de grafos completos/conexos com pesos aleatórios.
  - Alternância de layout (**Favo de Colmeia** ou **Anel Hexagonal**) e
    movimentação livre dos alvéolos por arraste.
- **Alteração de Valores do Trajeto**:
  - Edição direta pela **matriz de custos** (`-` representa ausência de aresta).
  - Editor rápido (`De` / `Para` / `Valor` + botões **Definir** e **Remover**).
  - Clique direto em qualquer trajeto (ou em dois alvéolos no modo de edição)
    no canvas da colmeia.
- **Controles de execução**: origem/destino, velocidade do voo,
  **Iniciar/Pausar Voo**, **Passo**, **Melhor Rota** (cálculo direto) e
  **Reiniciar**.

## Observações

- O grafo padrão do TSP é completo com 5 vértices (força bruta viável:
  `4! = 24` permutações).
- O grafo padrão do Dijkstra possui 18 vértices e arestas não negativas.
- `None` na matriz (exibido como `-` na tabela) indica ausência de aresta.
