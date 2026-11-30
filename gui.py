# -*- coding: utf-8 -*-
"""Interface grafica (PyQt5) em tema de colmeia para TSP (Forca Bruta) e Dijkstra.

Execute com:
    python3 gui.py
"""

import math
import os
import sys

from PyQt5.QtCore import QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt5.QtGui import (
    QBrush,
    QColor,
    QFont,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)
from PyQt5.QtWidgets import (
    QAction,
    QActionGroup,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QSpinBox,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import caixeiro_viajante as cv

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
BEE_IMAGE_PATH = os.path.join(ASSETS_DIR, "bee.png")
HONEYCOMB_IMAGE_PATH = os.path.join(ASSETS_DIR, "honeycomb.png")

APP_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #fff8e7;
    color: #3e2723;
    font-family: "Sans", "DejaVu Sans", Arial;
}
QMenuBar {
    background-color: #5d3a1a;
    color: #fff8e1;
    font-weight: bold;
    padding: 3px 6px;
}
QMenuBar::item {
    background: transparent;
    padding: 5px 12px;
    border-radius: 4px;
}
QMenuBar::item:selected {
    background-color: #8d5524;
}
QMenu {
    background-color: #fffaf0;
    color: #3e2723;
    border: 1px solid #d99b26;
}
QMenu::item:selected {
    background-color: #ffe082;
    color: #3e2723;
}
QTabWidget::pane {
    border: 2px solid #e0a943;
    border-radius: 6px;
    background-color: #fff8e7;
}
QTabBar::tab {
    background-color: #f3dfb3;
    color: #4e342e;
    border: 1px solid #d99b26;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 7px 18px;
    margin-right: 4px;
}
QTabBar::tab:selected {
    background-color: #ffb300;
    color: #2c1608;
}
QGroupBox {
    background-color: #fffdf6;
    border: 2px solid #e5b354;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
    color: #5d3a1a;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
    background-color: #fffdf6;
}
QPushButton {
    background-color: #f59e0b;
    color: #2c1608;
    border: 1px solid #b45309;
    border-radius: 6px;
    padding: 5px 11px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #fbbf24;
}
QPushButton:pressed {
    background-color: #d97706;
    color: #ffffff;
}
QPushButton:disabled {
    background-color: #e6d5b8;
    color: #8d6e63;
    border-color: #cbb799;
}
QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #ffffff;
    border: 1px solid #d99b26;
    border-radius: 4px;
    padding: 3px 6px;
    color: #3e2723;
}
QTextEdit {
    background-color: #fffef9;
    border: 1px solid #e0a943;
    border-radius: 6px;
    color: #3e2723;
}
QTableWidget {
    background-color: #ffffff;
    gridline-color: #ecd29c;
    border: 1px solid #d99b26;
    border-radius: 4px;
    selection-background-color: #ffe082;
    selection-color: #2c1608;
}
QHeaderView::section {
    background-color: #f7d78c;
    color: #3e2723;
    font-weight: bold;
    border: 1px solid #d99b26;
    padding: 3px;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #ead2a4;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #d97706;
    border: 1px solid #78350f;
    width: 14px;
    margin: -5px 0;
    border-radius: 7px;
}
"""


def _format_weight(peso):
    if peso is None:
        return "-"
    if isinstance(peso, float) and peso.is_integer():
        return str(int(peso))
    return str(peso)


def _point_to_segment_distance(pt, a, b):
    """Retorna (distancia, ponto_mais_proximo) entre pt e o segmento ab."""
    dx = b.x() - a.x()
    dy = b.y() - a.y()
    len_sq = dx * dx + dy * dy
    if len_sq == 0:
        return math.hypot(pt.x() - a.x(), pt.y() - a.y()), a
    t = ((pt.x() - a.x()) * dx + (pt.y() - a.y()) * dy) / len_sq
    t = max(0.0, min(1.0, t))
    proj = QPointF(a.x() + t * dx, a.y() + t * dy)
    return math.hypot(pt.x() - proj.x(), pt.y() - proj.y()), proj


def _quad_bezier_point(p0, ctrl, p1, t):
    u = 1.0 - t
    x = u * u * p0.x() + 2 * u * t * ctrl.x() + t * t * p1.x()
    y = u * u * p0.y() + 2 * u * t * ctrl.y() + t * t * p1.y()
    return QPointF(x, y)


def _quad_bezier_tangent(p0, ctrl, p1, t):
    dx = 2 * (1 - t) * (ctrl.x() - p0.x()) + 2 * t * (p1.x() - ctrl.x())
    dy = 2 * (1 - t) * (ctrl.y() - p0.y()) + 2 * t * (p1.y() - ctrl.y())
    return dx, dy


class EdgeEditDialog(QDialog):
    """Dialogo para editar ou remover o valor de um trajeto entre dois alveolos."""

    def __init__(self, u, v, current_weight, undirected=True, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Editar Trajeto da Colmeia")
        self.remove_edge = False

        layout = QVBoxLayout(self)
        arrow = "↔" if undirected else "→"
        title = QLabel(f"Trajeto entre v{u + 1} {arrow} v{v + 1}")
        title.setFont(QFont("Sans", 11, QFont.Bold))
        layout.addWidget(title)

        form = QFormLayout()
        self.weight_spin = QDoubleSpinBox()
        self.weight_spin.setDecimals(2)
        self.weight_spin.setRange(0.0, 99999.0)
        self.weight_spin.setSingleStep(1.0)
        self.weight_spin.setValue(float(current_weight) if current_weight is not None else 1.0)
        form.addRow("Valor (peso) do trajeto:", self.weight_spin)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        save_btn = QPushButton("Salvar Valor")
        save_btn.clicked.connect(self.accept)
        buttons.addWidget(save_btn)

        remove_btn = QPushButton("Remover Trajeto")
        remove_btn.clicked.connect(self._on_remove)
        buttons.addWidget(remove_btn)

        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(cancel_btn)
        layout.addLayout(buttons)

    def _on_remove(self):
        self.remove_edge = True
        self.accept()

    def get_weight(self):
        if self.remove_edge:
            return None
        val = self.weight_spin.value()
        return int(val) if val.is_integer() else round(val, 2)


class HiveCanvas(QWidget):
    """Canvas da colmeia com alveolos hexagonais, trajetos interativos e abelha animada."""

    edgeClicked = pyqtSignal(int, int)
    nodeMoved = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.matriz = []
        self.positions = []
        self.custom_positions = False
        self.layout_mode = "favo"  # "favo" ou "anel"
        self.show_weights = True
        self.edit_mode = False
        self.selected_for_edge = None

        self.origin_node = 0
        self.dest_node = None

        # Estados do algoritmo
        self.current_path = None
        self.best_path = None
        self.visited = set()
        self.relaxed_edges = set()
        self.highlight_node = None
        self.distances = []

        # Estado da abelha
        self.bee_pos = None
        self.bee_angle = 0.0
        self.bee_scale_phase = 0.0
        self.bee_visited = set()
        self.pollen_trail = []
        self.hud_text = ""

        # Interacao mouse
        self._dragging_node = None
        self._drag_moved = False
        self._hover_edge = None
        self._hover_node = None

        # Carrega sprites
        self.bee_pixmap = QPixmap(BEE_IMAGE_PATH) if os.path.exists(BEE_IMAGE_PATH) else QPixmap()
        self.hive_tile = QPixmap(HONEYCOMB_IMAGE_PATH) if os.path.exists(HONEYCOMB_IMAGE_PATH) else QPixmap()

        self.setMinimumSize(480, 440)
        self.setMouseTracking(True)

    def set_graph(self, matriz, preserve_positions=False):
        old_n = len(self.matriz)
        self.matriz = matriz
        n = len(matriz)
        if not preserve_positions or n != old_n or not self.custom_positions:
            self.custom_positions = False
            self.positions = self._compute_positions(n)
        self.reset_visuals()

    def reset_visuals(self):
        self.current_path = None
        self.best_path = None
        self.visited = set()
        self.relaxed_edges = set()
        self.highlight_node = None
        self.distances = []
        self.bee_visited = set()
        self.pollen_trail = []
        self.selected_for_edge = None
        if self.positions and 0 <= self.origin_node < len(self.positions):
            self.bee_pos = QPointF(self.positions[self.origin_node])
        else:
            self.bee_pos = None
        self.bee_angle = 0.0
        self.update()

    def set_layout_mode(self, mode):
        self.layout_mode = mode
        self.custom_positions = False
        self.positions = self._compute_positions(len(self.matriz))
        if self.positions and 0 <= self.origin_node < len(self.positions):
            self.bee_pos = QPointF(self.positions[self.origin_node])
        self.pollen_trail = []
        self.update()

    def _node_radius(self, n):
        if n <= 7:
            return 25
        if n <= 14:
            return 21
        if n <= 22:
            return 18
        return 15

    def _compute_positions(self, n):
        if n == 0:
            return []
        w = max(self.width(), 480)
        h = max(self.height(), 440)
        cx = w / 2.0
        cy = h / 2.0

        if self.layout_mode == "anel":
            rx = max(90.0, w / 2.0 - 65.0)
            ry = max(90.0, h / 2.0 - 65.0)
            pts = []
            for i in range(n):
                ang = 2.0 * math.pi * i / n - math.pi / 2.0
                pts.append(QPointF(cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
            return pts

        # Layout em favo de colmeia (grade hexagonal em espiral)
        axial_coords = self._hex_spiral_coords(n)
        # Normaliza e escala para caber com folga no canvas
        raw_pts = []
        for q, r in axial_coords:
            # Coordenadas pointy-top
            x = math.sqrt(3.0) * (q + r / 2.0)
            y = 1.5 * r
            raw_pts.append((x, y))

        min_x = min(p[0] for p in raw_pts)
        max_x = max(p[0] for p in raw_pts)
        min_y = min(p[1] for p in raw_pts)
        max_y = max(p[1] for p in raw_pts)

        mid_x = (min_x + max_x) / 2.0
        mid_y = (min_y + max_y) / 2.0
        span_x = max(max_x - min_x, 1.5)
        span_y = max(max_y - min_y, 1.5)

        usable_w = max(w - 130.0, 240.0)
        usable_h = max(h - 140.0, 240.0)
        scale = min(usable_w / span_x, usable_h / span_y)
        scale = min(scale, 115.0)

        pts = []
        for x, y in raw_pts:
            px = cx + (x - mid_x) * scale
            py = cy + (y - mid_y) * scale
            pts.append(QPointF(px, py))
        return pts

    def _hex_spiral_coords(self, n):
        """Gera coordenadas axiais (q, r) em espiral hexagonal a partir do centro."""
        coords = [(0, 0)]
        if n <= 1:
            return coords[:n]
        directions = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
        ring = 1
        while len(coords) < n:
            q, r = -ring, ring
            # Comeca pelo canto (-ring, ring) ou (0, -ring) para equilibrio visual
            q, r = 0, -ring
            for d_idx in range(6):
                dq, dr = directions[(d_idx + 1) % 6]
                # Direcao ao longo da borda do anel
                step_dirs = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
                sdq, sdr = step_dirs[d_idx]
                for _ in range(ring):
                    coords.append((q, r))
                    if len(coords) == n:
                        return coords
                    q += sdq
                    r += sdr
            ring += 1
        return coords[:n]

    def resizeEvent(self, event):
        if self.matriz and not self.custom_positions:
            old_positions = list(self.positions)
            self.positions = self._compute_positions(len(self.matriz))
            if self.bee_pos is not None and not old_positions:
                self.bee_pos = QPointF(self.positions[self.origin_node])
        super().resizeEvent(event)

    def _edge_control_point(self, i, j):
        """Calcula ponto de controle de Bezier quando aresta passa perto de outro alveolo ou e assimetrica."""
        n = len(self.positions)
        p1 = self.positions[i]
        p2 = self.positions[j]
        mid = QPointF((p1.x() + p2.x()) / 2.0, (p1.y() + p2.y()) / 2.0)

        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            return None

        nx = -dy / dist
        ny = dx / dist

        # Se matriz e assimetrica com ambos sentidos distintos, curva ligeiramente para separar ida/volta
        rev_peso = self.matriz[j][i] if j < len(self.matriz) and i < len(self.matriz) else None
        fwd_peso = self.matriz[i][j] if i < len(self.matriz) and j < len(self.matriz) else None
        asymmetric = rev_peso is not None and fwd_peso != rev_peso

        node_r = self._node_radius(n)
        blocked = False
        for k in range(n):
            if k == i or k == j:
                continue
            d, _ = _point_to_segment_distance(self.positions[k], p1, p2)
            if d < node_r * 1.25:
                blocked = True
                break

        if not blocked and not asymmetric:
            return None

        offset = 24.0 if asymmetric else 38.0
        if i > j and asymmetric:
            offset = 24.0
        elif not asymmetric and ((i + j) % 2 == 1):
            offset = -offset

        return QPointF(mid.x() + nx * offset, mid.y() + ny * offset)

    def edge_point_at(self, i, j, t):
        """Retorna (ponto, angulo_graus) ao longo da aresta i -> j no parametro t."""
        p1 = self.positions[i]
        p2 = self.positions[j]
        ctrl = self._edge_control_point(i, j)
        if ctrl is None:
            pt = QPointF(p1.x() + (p2.x() - p1.x()) * t, p1.y() + (p2.y() - p1.y()) * t)
            dx, dy = p2.x() - p1.x(), p2.y() - p1.y()
        else:
            pt = _quad_bezier_point(p1, ctrl, p2, t)
            dx, dy = _quad_bezier_tangent(p1, ctrl, p2, t)
        angle = math.degrees(math.atan2(dy, dx)) + 90.0 if (dx != 0 or dy != 0) else 0.0
        return pt, angle

    def _draw_edge_path(self, painter, i, j):
        p1 = self.positions[i]
        p2 = self.positions[j]
        ctrl = self._edge_control_point(i, j)
        path = QPainterPath(p1)
        if ctrl is None:
            path.lineTo(p2)
        else:
            path.quadTo(ctrl, p2)
        painter.drawPath(path)
        return ctrl

    def _hexagon_polygon(self, center, radius):
        pts = []
        for k in range(6):
            ang = math.radians(60 * k - 30)
            pts.append(QPointF(center.x() + radius * math.cos(ang), center.y() + radius * math.sin(ang)))
        return QPolygonF(pts)

    def _find_node_at(self, pos):
        r = self._node_radius(len(self.positions)) + 6
        for i, p in enumerate(self.positions):
            if math.hypot(pos.x() - p.x(), pos.y() - p.y()) <= r:
                return i
        return None

    def _find_edge_at(self, pos):
        n = len(self.matriz)
        best_dist = 14.0
        best_edge = None
        for i in range(n):
            for j in range(n):
                if i == j or self.matriz[i][j] is None:
                    continue
                # Se for simetrico, evita checar duplicado
                if i > j and self.matriz[j][i] == self.matriz[i][j]:
                    continue
                ctrl = self._edge_control_point(i, j)
                p1, p2 = self.positions[i], self.positions[j]
                if ctrl is None:
                    d, _ = _point_to_segment_distance(pos, p1, p2)
                else:
                    # Amostra pontos ao longo da curva
                    d = min(
                        math.hypot(pos.x() - _quad_bezier_point(p1, ctrl, p2, s / 12.0).x(),
                                   pos.y() - _quad_bezier_point(p1, ctrl, p2, s / 12.0).y())
                        for s in range(13)
                    )
                if d < best_dist:
                    best_dist = d
                    best_edge = (i, j)
        return best_edge

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton or not self.positions:
            return
        pos = event.pos()
        node = self._find_node_at(pos)
        if node is not None:
            if self.edit_mode:
                if self.selected_for_edge is None:
                    self.selected_for_edge = node
                    self.update()
                elif self.selected_for_edge == node:
                    self.selected_for_edge = None
                    self.update()
                else:
                    u = self.selected_for_edge
                    self.selected_for_edge = None
                    self.update()
                    self.edgeClicked.emit(u, node)
                return
            self._dragging_node = node
            self._drag_moved = False
            return

        edge = self._find_edge_at(pos)
        if edge is not None:
            self.edgeClicked.emit(edge[0], edge[1])

    def mouseMoveEvent(self, event):
        pos = event.pos()
        if self._dragging_node is not None:
            r = self._node_radius(len(self.positions)) + 8
            nx = max(r, min(self.width() - r, pos.x()))
            ny = max(r + 24, min(self.height() - r, pos.y()))
            self.positions[self._dragging_node] = QPointF(nx, ny)
            self.custom_positions = True
            self._drag_moved = True
            self.update()
            return

        old_hover_node = self._hover_node
        old_hover_edge = self._hover_edge
        self._hover_node = self._find_node_at(pos)
        self._hover_edge = None if self._hover_node is not None else self._find_edge_at(pos)

        if self._hover_edge is not None:
            u, v = self._hover_edge
            peso = _format_weight(self.matriz[u][v])
            self.setCursor(Qt.PointingHandCursor)
            self.setToolTip(f"Trajeto v{u + 1} ↔ v{v + 1} (peso: {peso}) — clique para alterar")
        elif self._hover_node is not None:
            self.setCursor(Qt.OpenHandCursor if not self.edit_mode else Qt.PointingHandCursor)
            if self.edit_mode:
                self.setToolTip(f"Alveolo v{self._hover_node + 1} — clique em dois alveolos para criar/editar trajeto")
            else:
                self.setToolTip(f"Alveolo v{self._hover_node + 1} — arraste para mover na colmeia")
        else:
            self.setCursor(Qt.ArrowCursor)
            self.setToolTip("")

        if old_hover_node != self._hover_node or old_hover_edge != self._hover_edge:
            self.update()

    def mouseReleaseEvent(self, event):
        if self._dragging_node is not None:
            if self._drag_moved:
                self.nodeMoved.emit()
            self._dragging_node = None
            self._drag_moved = False

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        # 1. Fundo de colmeia (favo pixel-art ladrilhado + veu dourado suave para contraste)
        if not self.hive_tile.isNull():
            tw = self.hive_tile.width()
            th = self.hive_tile.height()
            for x in range(0, self.width(), tw):
                for y in range(0, self.height(), th):
                    painter.drawPixmap(x, y, self.hive_tile)
            painter.fillRect(self.rect(), QColor(255, 245, 220, 155))
        else:
            painter.fillRect(self.rect(), QColor("#ffefc2"))

        n = len(self.matriz)
        if n == 0:
            return
        if len(self.positions) != n:
            self.positions = self._compute_positions(n)
            if self.bee_pos is None and 0 <= self.origin_node < n:
                self.bee_pos = QPointF(self.positions[self.origin_node])

        # 2. Arestas base
        weight_labels = []
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                peso = self.matriz[i][j]
                if peso is None:
                    continue
                is_sym = self.matriz[j][i] == peso
                if is_sym and i > j:
                    continue

                is_hover = self._hover_edge in ((i, j), (j, i) if is_sym else None)
                is_relaxed = (i, j) in self.relaxed_edges

                if is_relaxed:
                    pen = QPen(QColor("#8e24aa"), 3.2)
                elif is_hover:
                    pen = QPen(QColor("#d84315"), 3.2)
                else:
                    pen = QPen(QColor(115, 68, 28, 175), 1.8)

                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                ctrl = self._draw_edge_path(painter, i, j)

                if not is_sym:
                    # Seta direcional pequena perto de j
                    pt_end, ang = self.edge_point_at(i, j, 0.78)
                    self._draw_small_arrow(painter, pt_end, ang - 90.0, pen.color())

                if self.show_weights or is_hover:
                    pt_mid, _ = self.edge_point_at(i, j, 0.5)
                    weight_labels.append((pt_mid, _format_weight(peso), is_hover or is_relaxed))

        # 3. Caminho atual explorado (azul vibrante com halo branco)
        if self.current_path and len(self.current_path) >= 2:
            painter.setBrush(Qt.NoBrush)
            for a, b in zip(self.current_path, self.current_path[1:]):
                painter.setPen(QPen(QColor(255, 255, 255, 200), 6.0, Qt.SolidLine, Qt.RoundCap))
                self._draw_edge_path(painter, a, b)
                painter.setPen(QPen(QColor("#1565c0"), 3.6, Qt.SolidLine, Qt.RoundCap))
                self._draw_edge_path(painter, a, b)

        # 4. Melhor rota / caminho minimo (verde esmeralda tracejado com halo)
        if self.best_path and len(self.best_path) >= 2:
            painter.setBrush(Qt.NoBrush)
            for a, b in zip(self.best_path, self.best_path[1:]):
                painter.setPen(QPen(QColor(255, 255, 255, 210), 6.5, Qt.SolidLine, Qt.RoundCap))
                self._draw_edge_path(painter, a, b)
                painter.setPen(QPen(QColor("#2e7d32"), 3.8, Qt.DashLine, Qt.RoundCap))
                self._draw_edge_path(painter, a, b)

        # 5. Badges de peso nos trajetos (desenhados acima das linhas)
        painter.setFont(QFont("Sans", 8, QFont.Bold))
        for pt_mid, txt, highlight in weight_labels:
            rect = QRectF(pt_mid.x() - 13, pt_mid.y() - 9, 26, 18)
            if len(txt) > 3:
                rect = QRectF(pt_mid.x() - 18, pt_mid.y() - 9, 36, 18)
            painter.setBrush(QBrush(QColor("#ffecb3") if highlight else QColor(255, 250, 235, 235)))
            painter.setPen(QPen(QColor("#d84315") if highlight else QColor("#8d5524"), 1.2))
            painter.drawRoundedRect(rect, 6, 6)
            painter.setPen(QPen(QColor("#3e2723")))
            painter.drawText(rect, Qt.AlignCenter, txt)

        # 6. Alveolos (vertices hexagonais da colmeia)
        r = self._node_radius(n)
        for i in range(n):
            center = self.positions[i]
            hex_poly = self._hexagon_polygon(center, r)

            is_visited = i in self.visited or i in self.bee_visited
            is_origin = i == self.origin_node
            is_dest = self.dest_node is not None and i == self.dest_node
            is_highlight = i == self.highlight_node
            is_selected = i == self.selected_for_edge

            # Sombra suave do alveolo
            shadow_poly = self._hexagon_polygon(QPointF(center.x() + 2, center.y() + 3), r)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor(93, 58, 26, 70)))
            painter.drawPolygon(shadow_poly)

            # Preenchimento de mel dentro do alveolo
            grad = QRadialGradient(center.x() - r * 0.25, center.y() - r * 0.25, r * 1.2)
            if is_visited:
                grad.setColorAt(0.0, QColor("#ffd54f"))
                grad.setColorAt(0.65, QColor("#ff8f00"))
                grad.setColorAt(1.0, QColor("#e65100"))
            else:
                grad.setColorAt(0.0, QColor("#fff8e1"))
                grad.setColorAt(0.6, QColor("#ffe082"))
                grad.setColorAt(1.0, QColor("#ffb300"))

            border_color = QColor("#5d3a1a")
            border_w = 2.4
            if is_origin:
                border_color = QColor("#4e342e")
                border_w = 3.2
            elif is_dest:
                border_color = QColor("#1b5e20")
                border_w = 3.2

            painter.setBrush(QBrush(grad))
            painter.setPen(QPen(border_color, border_w))
            painter.drawPolygon(hex_poly)

            # Anel interno de destaque para origem / destino / atual
            if is_origin or is_dest or is_highlight or is_selected:
                outer_color = (
                    QColor("#d84315")
                    if (is_highlight or is_selected)
                    else (QColor("#2e7d32") if is_dest else QColor("#6d4c41"))
                )
                painter.setBrush(Qt.NoBrush)
                painter.setPen(QPen(outer_color, 3.0))
                painter.drawPolygon(self._hexagon_polygon(center, r + 5))

            # Rotulo do alveolo (v1..vN)
            painter.setPen(QPen(QColor("#2c1608")))
            painter.setFont(QFont("Sans", 9 if r >= 20 else 8, QFont.Bold))
            label_rect = QRectF(center.x() - r, center.y() - r, 2 * r, 2 * r)
            painter.drawText(label_rect, Qt.AlignCenter, f"v{i + 1}")

            # Etiqueta pequena de origem/destino ou distancia Dijkstra
            sub_txt = None
            if self.distances and i < len(self.distances):
                d_val = self.distances[i]
                sub_txt = "∞" if d_val == float("inf") else f"d={_format_weight(d_val)}"
            elif is_origin:
                sub_txt = "ORIGEM"
            elif is_dest:
                sub_txt = "DESTINO"

            if sub_txt:
                painter.setFont(QFont("Sans", 7, QFont.Bold))
                badge_w = max(34, len(sub_txt) * 6 + 8)
                badge_rect = QRectF(center.x() - badge_w / 2.0, center.y() + r + 5, badge_w, 15)
                painter.setBrush(QBrush(QColor(255, 250, 235, 230)))
                painter.setPen(QPen(QColor("#8d5524"), 1.0))
                painter.drawRoundedRect(badge_rect, 4, 4)
                painter.setPen(QPen(QColor("#3e2723")))
                painter.drawText(badge_rect, Qt.AlignCenter, sub_txt)

        # 7. Rastro de polen da abelha
        if len(self.pollen_trail) > 1:
            total_t = len(self.pollen_trail)
            for idx, pt in enumerate(self.pollen_trail):
                alpha = int(190 * (idx + 1) / total_t)
                rad = 2.5 + 2.5 * (idx + 1) / total_t
                painter.setPen(Qt.NoPen)
                painter.setBrush(QBrush(QColor(255, 213, 79, alpha)))
                painter.drawEllipse(pt, rad, rad)

        # 8. Abelha animada indo em direcao aos alveolos
        if self.bee_pos is not None:
            self._draw_bee(painter, self.bee_pos, self.bee_angle)

        # 9. Legenda / HUD superior
        painter.setFont(QFont("Sans", 8, QFont.Bold))
        hud_bar = QRectF(8, 8, self.width() - 16, 26)
        painter.setBrush(QBrush(QColor(255, 248, 225, 225)))
        painter.setPen(QPen(QColor("#d99b26"), 1.2))
        painter.drawRoundedRect(hud_bar, 6, 6)
        painter.setPen(QPen(QColor("#4e342e")))
        legenda = "Azul: trajeto atual | Verde tracejado: melhor rota"
        if self.hud_text:
            legenda = f"{self.hud_text}   •   {legenda}"
        painter.drawText(hud_bar.adjusted(8, 0, -8, 0), Qt.AlignVCenter | Qt.AlignLeft, legenda)

    def _draw_small_arrow(self, painter, tip, angle_deg, color):
        rad = math.radians(angle_deg)
        size = 8.0
        p1 = QPointF(tip.x() - size * math.cos(rad - 0.45), tip.y() - size * math.sin(rad - 0.45))
        p2 = QPointF(tip.x() - size * math.cos(rad + 0.45), tip.y() - size * math.sin(rad + 0.45))
        painter.save()
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.NoPen)
        painter.drawPolygon(QPolygonF([tip, p1, p2]))
        painter.restore()

    def _draw_bee(self, painter, pos, angle_deg):
        painter.save()
        painter.translate(pos)
        painter.rotate(angle_deg)
        flutter_x = 1.0 + 0.06 * math.sin(self.bee_scale_phase)
        flutter_y = 1.0 - 0.03 * math.sin(self.bee_scale_phase)
        painter.scale(flutter_x, flutter_y)

        if not self.bee_pixmap.isNull():
            size = 44.0
            target = QRectF(-size / 2.0, -size / 2.0, size, size)
            painter.drawPixmap(target.toRect(), self.bee_pixmap)
        else:
            # Fallback vetorial caso o sprite nao esteja disponivel
            painter.setBrush(QBrush(QColor("#ffb300")))
            painter.setPen(QPen(QColor("#212121"), 2))
            painter.drawEllipse(QPointF(0, 0), 10, 14)
        painter.restore()


class HiveSimulatorWidget(QWidget):
    """Widget completo da colmeia: controles, canvas animado da abelha e menu de edicao."""

    def __init__(self, mode="tsp", parent=None):
        super().__init__(parent)
        self.mode = mode  # "tsp" ou "dijkstra"
        self.matriz = cv.grafo_tsp_5() if mode == "tsp" else cv.grafo_dijkstra_18()
        self.gen = None
        self.auto_running = False
        self.finished = False
        self._updating_table = False

        # Fila de voo da abelha
        self.flight_queue = []  # lista de tuplas (u, v)
        self.flight_seg_idx = 0
        self.flight_t = 0.0
        self.bee_current_node = 0

        self.anim_timer = QTimer(self)
        self.anim_timer.setInterval(20)
        self.anim_timer.timeout.connect(self._on_anim_tick)

        self._build_ui()
        self._sync_controls_to_graph()
        self.reset_simulation()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter)

        # === ESQUERDA: Controles de execucao + Canvas da Colmeia + Log ===
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 4, 0)

        # Barra de execucao
        ctrl_box = QGroupBox("Voo da Abelha e Execucao")
        ctrl_layout = QHBoxLayout(ctrl_box)

        ctrl_layout.addWidget(QLabel("Origem:"))
        self.origin_spin = QSpinBox()
        self.origin_spin.setPrefix("v")
        self.origin_spin.valueChanged.connect(self._on_endpoint_changed)
        ctrl_layout.addWidget(self.origin_spin)

        self.dest_label = QLabel("Destino:")
        self.dest_spin = QSpinBox()
        self.dest_spin.setPrefix("v")
        self.dest_spin.valueChanged.connect(self._on_endpoint_changed)
        ctrl_layout.addWidget(self.dest_label)
        ctrl_layout.addWidget(self.dest_spin)
        if self.mode == "tsp":
            self.dest_label.hide()
            self.dest_spin.hide()

        ctrl_layout.addWidget(QLabel("Velocidade:"))
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(1, 100)
        self.speed_slider.setValue(45)
        self.speed_slider.setMinimumWidth(90)
        self.speed_slider.setMaximumWidth(150)
        ctrl_layout.addWidget(self.speed_slider)

        self.start_btn = QPushButton("Iniciar Voo")
        self.start_btn.clicked.connect(self.toggle_run)
        ctrl_layout.addWidget(self.start_btn)

        self.step_btn = QPushButton("Passo")
        self.step_btn.clicked.connect(self.step_once)
        ctrl_layout.addWidget(self.step_btn)

        self.solve_btn = QPushButton("Melhor Rota")
        self.solve_btn.setToolTip("Calcula e faz a abelha voar diretamente pela melhor rota")
        self.solve_btn.clicked.connect(self.run_direct_solution)
        ctrl_layout.addWidget(self.solve_btn)

        self.reset_btn = QPushButton("Reiniciar")
        self.reset_btn.clicked.connect(self.reset_simulation)
        ctrl_layout.addWidget(self.reset_btn)

        left_layout.addWidget(ctrl_box)

        # Splitter vertical: Canvas Colmeia + Log
        v_splitter = QSplitter(Qt.Vertical)
        self.canvas = HiveCanvas()
        self.canvas.edgeClicked.connect(self._open_edge_dialog)
        v_splitter.addWidget(self.canvas)

        log_box = QGroupBox("Registro de Voos e Calculos")
        log_layout = QVBoxLayout(log_box)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(QFont("Monospace", 9))
        log_layout.addWidget(self.log)
        v_splitter.addWidget(log_box)
        v_splitter.setSizes([520, 170])
        left_layout.addWidget(v_splitter, 1)

        self.status_label = QLabel("Pronto.")
        self.status_label.setFont(QFont("Sans", 9, QFont.Bold))
        left_layout.addWidget(self.status_label)

        splitter.addWidget(left_widget)

        # === DIREITA: Menu de Quantidade de Vertices/Grafos e Edicao de Valores ===
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(4, 0, 0, 0)

        # 1. Menu de Quantidade e Cenarios
        graph_box = QGroupBox("Menu da Colmeia (Quantidade e Grafos)")
        graph_layout = QVBoxLayout(graph_box)

        preset_row = QHBoxLayout()
        preset_row.addWidget(QLabel("Grafo:"))
        self.preset_combo = QComboBox()
        self.preset_combo.addItems([
            "Padrao TSP (5 alveolos)",
            "Padrao Dijkstra (18 alveolos)",
            "Colmeia Pequena (4 alveolos)",
            "Colmeia Media (6 alveolos)",
            "Colmeia Grande (10 alveolos)",
            "Personalizado",
        ])
        if self.mode == "dijkstra":
            self.preset_combo.setCurrentIndex(1)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        preset_row.addWidget(self.preset_combo, 1)
        graph_layout.addLayout(preset_row)

        size_row = QHBoxLayout()
        size_row.addWidget(QLabel("Qtd. de Alveolos (Vertices):"))
        self.node_count_spin = QSpinBox()
        self.node_count_spin.setRange(3, 12 if self.mode == "tsp" else 28)
        self.node_count_spin.setValue(len(self.matriz))
        size_row.addWidget(self.node_count_spin)
        self.apply_size_btn = QPushButton("Aplicar Qtd.")
        self.apply_size_btn.clicked.connect(self._apply_node_count)
        size_row.addWidget(self.apply_size_btn)
        graph_layout.addLayout(size_row)

        opts_row = QHBoxLayout()
        self.complete_chk = QCheckBox("Grafo Completo")
        self.complete_chk.setChecked(self.mode == "tsp")
        opts_row.addWidget(self.complete_chk)

        self.undirected_chk = QCheckBox("Nao-direcionado")
        self.undirected_chk.setChecked(True)
        opts_row.addWidget(self.undirected_chk)
        graph_layout.addLayout(opts_row)

        layout_row = QHBoxLayout()
        layout_row.addWidget(QLabel("Formato:"))
        self.layout_combo = QComboBox()
        self.layout_combo.addItems(["Favo de Colmeia", "Anel Hexagonal"])
        self.layout_combo.currentIndexChanged.connect(self._on_layout_changed)
        layout_row.addWidget(self.layout_combo, 1)

        self.rand_btn = QPushButton("Pesos Aleatorios")
        self.rand_btn.clicked.connect(self.randomize_graph)
        layout_row.addWidget(self.rand_btn)
        graph_layout.addLayout(layout_row)

        canvas_opts_row = QHBoxLayout()
        self.weights_chk = QCheckBox("Mostrar pesos")
        self.weights_chk.setChecked(True)
        self.weights_chk.toggled.connect(self._on_weights_toggled)
        canvas_opts_row.addWidget(self.weights_chk)

        self.edit_mode_chk = QCheckBox("Clicar 2 alveolos p/ editar")
        self.edit_mode_chk.toggled.connect(self._on_edit_mode_toggled)
        canvas_opts_row.addWidget(self.edit_mode_chk)
        graph_layout.addLayout(canvas_opts_row)

        right_layout.addWidget(graph_box)

        # 2. Alteracao de Valores do Trajeto
        edit_box = QGroupBox("Alterar Valores do Trajeto (Custos)")
        edit_layout = QVBoxLayout(edit_box)

        quick_row = QHBoxLayout()
        quick_row.addWidget(QLabel("De:"))
        self.quick_from = QSpinBox()
        self.quick_from.setPrefix("v")
        quick_row.addWidget(self.quick_from)

        quick_row.addWidget(QLabel("Para:"))
        self.quick_to = QSpinBox()
        self.quick_to.setPrefix("v")
        self.quick_to.setValue(2)
        quick_row.addWidget(self.quick_to)

        quick_row.addWidget(QLabel("Valor:"))
        self.quick_weight = QDoubleSpinBox()
        self.quick_weight.setDecimals(1)
        self.quick_weight.setRange(0.0, 99999.0)
        self.quick_weight.setValue(5.0)
        quick_row.addWidget(self.quick_weight)

        self.quick_set_btn = QPushButton("Definir")
        self.quick_set_btn.clicked.connect(self._apply_quick_edge)
        quick_row.addWidget(self.quick_set_btn)

        self.quick_del_btn = QPushButton("Remover")
        self.quick_del_btn.clicked.connect(self._remove_quick_edge)
        quick_row.addWidget(self.quick_del_btn)
        edit_layout.addLayout(quick_row)

        hint = QLabel("Edite a matriz abaixo ('-' = sem trajeto) ou clique em um trajeto na colmeia:")
        hint.setWordWrap(True)
        hint.setFont(QFont("Sans", 8))
        edit_layout.addWidget(hint)

        self.matrix_table = QTableWidget()
        self.matrix_table.cellChanged.connect(self._on_table_cell_changed)
        edit_layout.addWidget(self.matrix_table, 1)

        right_layout.addWidget(edit_box, 1)
        splitter.addWidget(right_widget)
        splitter.setSizes([720, 410])

    # === Sincronizacao Grafo / Controles / Tabela ===

    def _sync_controls_to_graph(self):
        n = len(self.matriz)
        self.node_count_spin.blockSignals(True)
        self.node_count_spin.setValue(n)
        self.node_count_spin.blockSignals(False)

        for spin in (self.origin_spin, self.dest_spin, self.quick_from, self.quick_to):
            spin.blockSignals(True)
            spin.setRange(1, n)
            spin.blockSignals(False)

        if self.origin_spin.value() > n:
            self.origin_spin.setValue(1)
        if self.dest_spin.value() > n or self.dest_spin.value() == self.origin_spin.value():
            self.dest_spin.setValue(n)
        if self.quick_from.value() > n:
            self.quick_from.setValue(1)
        if self.quick_to.value() > n or self.quick_to.value() == self.quick_from.value():
            self.quick_to.setValue(min(2, n))

        self.canvas.origin_node = self.origin_spin.value() - 1
        self.canvas.dest_node = (self.dest_spin.value() - 1) if self.mode == "dijkstra" else None
        self.canvas.set_graph(self.matriz)
        self._populate_matrix_table()

    def _populate_matrix_table(self):
        n = len(self.matriz)
        self._updating_table = True
        self.matrix_table.setRowCount(n)
        self.matrix_table.setColumnCount(n)
        headers = [f"v{i + 1}" for i in range(n)]
        self.matrix_table.setHorizontalHeaderLabels(headers)
        self.matrix_table.setVerticalHeaderLabels(headers)
        self.matrix_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)

        for i in range(n):
            for j in range(n):
                if i == j:
                    item = QTableWidgetItem("—")
                    item.setFlags(Qt.ItemIsEnabled)
                    item.setBackground(QColor("#f5e3ba"))
                    item.setTextAlignment(Qt.AlignCenter)
                else:
                    item = QTableWidgetItem(_format_weight(self.matriz[i][j]))
                    item.setTextAlignment(Qt.AlignCenter)
                self.matrix_table.setItem(i, j, item)
        self._updating_table = False

    def _on_table_cell_changed(self, row, col):
        if self._updating_table or row == col:
            return
        item = self.matrix_table.item(row, col)
        if item is None:
            return
        raw = item.text().strip().lower()
        if raw in ("", "-", "none", "inf", "∞"):
            novo_peso = None
        else:
            try:
                val = float(raw.replace(",", "."))
                if val < 0 or math.isnan(val) or math.isinf(val):
                    raise ValueError()
                novo_peso = int(val) if val.is_integer() else round(val, 2)
            except ValueError:
                self._updating_table = True
                item.setText(_format_weight(self.matriz[row][col]))
                self._updating_table = False
                self.status_label.setText("Valor invalido! Use numero >= 0 ou '-' para remover trajeto.")
                return

        self._set_edge_weight(row, col, novo_peso)

    def _set_edge_weight(self, u, v, peso):
        if u == v:
            return
        self.matriz[u][v] = peso
        if self.undirected_chk.isChecked():
            self.matriz[v][u] = peso

        self._updating_table = True
        if self.matrix_table.item(u, v):
            self.matrix_table.item(u, v).setText(_format_weight(peso))
        if self.undirected_chk.isChecked() and self.matrix_table.item(v, u):
            self.matrix_table.item(v, u).setText(_format_weight(peso))
        self._updating_table = False

        self._mark_custom_preset()
        self.canvas.set_graph(self.matriz, preserve_positions=True)
        self.reset_simulation()
        desc = "removido" if peso is None else f"alterado para {_format_weight(peso)}"
        self.status_label.setText(f"Trajeto v{u + 1} ↔ v{v + 1} {desc}.")

    def _mark_custom_preset(self):
        self.preset_combo.blockSignals(True)
        self.preset_combo.setCurrentIndex(self.preset_combo.count() - 1)
        self.preset_combo.blockSignals(False)

    def _open_edge_dialog(self, u, v):
        dlg = EdgeEditDialog(u, v, self.matriz[u][v], self.undirected_chk.isChecked(), self)
        if dlg.exec_() == QDialog.Accepted:
            self._set_edge_weight(u, v, dlg.get_weight())

    def _apply_quick_edge(self):
        u = self.quick_from.value() - 1
        v = self.quick_to.value() - 1
        if u == v:
            self.status_label.setText("Escolha dois alveolos diferentes para definir um trajeto.")
            return
        val = self.quick_weight.value()
        peso = int(val) if val.is_integer() else round(val, 2)
        self._set_edge_weight(u, v, peso)

    def _remove_quick_edge(self):
        u = self.quick_from.value() - 1
        v = self.quick_to.value() - 1
        if u == v:
            return
        self._set_edge_weight(u, v, None)

    def _on_preset_selected(self, index):
        if index == 0:
            self.matriz = cv.grafo_tsp_5()
            self.complete_chk.setChecked(True)
        elif index == 1:
            if self.mode == "tsp":
                QMessageBox.information(
                    self,
                    "Aviso de Complexidade",
                    "O grafo padrao do Dijkstra possui 18 vertices (17! permutacoes no TSP). "
                    "Redimensionando ou ajustando limite para o modo Forca Bruta, use a aba Dijkstra para 18 alveolos.",
                )
                self._mark_custom_preset()
                return
            self.matriz = cv.grafo_dijkstra_18()
            self.complete_chk.setChecked(False)
        elif index == 2:
            self.matriz = cv.gerar_grafo_aleatorio(4, completo=self.complete_chk.isChecked())
        elif index == 3:
            self.matriz = cv.gerar_grafo_aleatorio(6, completo=self.complete_chk.isChecked())
        elif index == 4:
            if self.mode == "tsp":
                resp = QMessageBox.question(
                    self,
                    "Grafo Grande no TSP",
                    "10 alveolos no TSP por forca bruta geram 9! = 362.880 rotas.\n"
                    "Deseja carregar mesmo assim?",
                )
                if resp != QMessageBox.Yes:
                    self._mark_custom_preset()
                    return
            self.matriz = cv.gerar_grafo_aleatorio(10, completo=self.complete_chk.isChecked())
        else:
            return

        self._sync_controls_to_graph()
        self.reset_simulation()

    def _apply_node_count(self):
        novo_n = self.node_count_spin.value()
        if self.mode == "tsp" and novo_n >= 9:
            total = math.factorial(novo_n - 1)
            resp = QMessageBox.question(
                self,
                "Confirmar Quantidade de Alveolos",
                f"Com {novo_n} alveolos, o algoritmo de Forca Bruta possui {total:,} permutacoes.\n"
                "Deseja aplicar esta quantidade?",
            )
            if resp != QMessageBox.Yes:
                self.node_count_spin.setValue(len(self.matriz))
                return

        self.matriz = cv.redimensionar_grafo(
            self.matriz,
            novo_n,
            completo=self.complete_chk.isChecked(),
        )
        self._mark_custom_preset()
        self._sync_controls_to_graph()
        self.reset_simulation()
        self.status_label.setText(f"Colmeia atualizada para {novo_n} alveolos.")

    def randomize_graph(self):
        n = len(self.matriz)
        self.matriz = cv.gerar_grafo_aleatorio(n, completo=self.complete_chk.isChecked())
        self._mark_custom_preset()
        self._sync_controls_to_graph()
        self.reset_simulation()
        self.status_label.setText(f"Novos pesos aleatorios gerados para {n} alveolos.")

    def prompt_node_count_dialog(self):
        max_n = 12 if self.mode == "tsp" else 28
        val, ok = QInputDialog.getInt(
            self,
            "Quantidade de Alveolos (Vertices)",
            f"Informe a quantidade de vertices do grafo (3 a {max_n}):",
            len(self.matriz),
            3,
            max_n,
        )
        if ok:
            self.node_count_spin.setValue(val)
            self._apply_node_count()

    def _on_layout_changed(self, idx):
        self.canvas.set_layout_mode("favo" if idx == 0 else "anel")

    def _on_weights_toggled(self, checked):
        self.canvas.show_weights = checked
        self.canvas.update()

    def _on_edit_mode_toggled(self, checked):
        self.canvas.edit_mode = checked
        self.canvas.selected_for_edge = None
        self.canvas.update()

    def _on_endpoint_changed(self):
        self.reset_simulation()

    # === Controle da Simulacao e Voo da Abelha ===

    def reset_simulation(self):
        self.anim_timer.stop()
        self.auto_running = False
        self.finished = False
        self.start_btn.setText("Iniciar Voo")
        self.flight_queue = []
        self.flight_seg_idx = 0
        self.flight_t = 0.0

        origem = self.origin_spin.value() - 1
        self.bee_current_node = origem
        self.canvas.origin_node = origem
        self.canvas.dest_node = (self.dest_spin.value() - 1) if self.mode == "dijkstra" else None
        self.canvas.reset_visuals()
        self.log.clear()

        if self.mode == "tsp":
            self.gen = cv.forca_bruta_passos(self.matriz, origem)
            total = math.factorial(len(self.matriz) - 1)
            self.canvas.hud_text = f"TSP na Colmeia ({len(self.matriz)} alveolos)"
            self.status_label.setText(
                f"Pronto. {total:,} rotas possiveis a partir de v{origem + 1}."
            )
        else:
            destino = self.dest_spin.value() - 1
            self.gen = cv.dijkstra_passos(self.matriz, origem, destino)
            self.canvas.hud_text = f"Dijkstra: v{origem + 1} → v{destino + 1}"
            self.status_label.setText(
                f"Pronto. Menor trajeto na colmeia de v{origem + 1} para v{destino + 1}."
            )

    def toggle_run(self):
        if self.auto_running:
            self.auto_running = False
            self.start_btn.setText("Continuar Voo")
        else:
            if self.finished or self.gen is None:
                self.reset_simulation()
            self.auto_running = True
            self.start_btn.setText("Pausar")
            if not self.flight_queue:
                self._advance_algorithm_step()
            if not self.anim_timer.isActive():
                self.anim_timer.start()

    def step_once(self):
        self.auto_running = False
        if self.finished:
            self.reset_simulation()
        self.start_btn.setText("Continuar Voo")
        self._advance_algorithm_step()
        if self.flight_queue and not self.anim_timer.isActive():
            self.anim_timer.start()

    def run_direct_solution(self):
        self.anim_timer.stop()
        self.auto_running = False
        origem = self.origin_spin.value() - 1

        if self.mode == "tsp":
            if len(self.matriz) > 10:
                QMessageBox.warning(
                    self,
                    "Muitos Alveolos",
                    "Mais de 10 alveolos em forca bruta exata pode demorar muito.",
                )
                return
            rota, custo = cv.caixeiro_viajante(self.matriz, origem)
            self.reset_simulation()
            self.finished = True
            if rota is None:
                self.status_label.setText("Nao existe ciclo fechado visitando todos os alveolos.")
                self.log.append("Nenhuma rota valida encontrada.")
                return
            self.canvas.best_path = rota
            self.canvas.current_path = rota
            self.canvas.hud_text = f"Melhor rota encontrada! Custo: {_format_weight(custo)}"
            self.status_label.setText(f"Melhor rota: {cv.formatar_rota(rota)} | custo {_format_weight(custo)}")
            self.log.append(f"MELHOR ROTA DIRETA: {cv.formatar_rota(rota)} (custo {_format_weight(custo)})")
            self._queue_path_flight(rota)
        else:
            destino = self.dest_spin.value() - 1
            res = cv.dijkstra(self.matriz, origem, destino)
            self.reset_simulation()
            self.finished = True
            self.canvas.visited = set(res["visitados"])
            self.canvas.distances = list(res["distancias"])
            if res["caminho"] is None:
                self.status_label.setText(f"Nao existe trajeto de v{origem + 1} ate v{destino + 1}.")
                self.log.append("Caminho inexistente.")
                return
            self.canvas.best_path = res["caminho"]
            self.canvas.current_path = res["caminho"]
            self.canvas.hud_text = f"Menor trajeto! Custo: {_format_weight(res['custo'])}"
            self.status_label.setText(
                f"Caminho minimo: {cv.formatar_rota(res['caminho'])} | custo {_format_weight(res['custo'])}"
            )
            self.log.append(
                f"CAMINHO MINIMO: {cv.formatar_rota(res['caminho'])} (custo {_format_weight(res['custo'])})"
            )
            self._queue_path_flight(res["caminho"])

        self.start_btn.setText("Concluido")
        if self.flight_queue and not self.anim_timer.isActive():
            self.anim_timer.start()

    def _queue_path_flight(self, path):
        self.flight_queue = []
        self.flight_seg_idx = 0
        self.flight_t = 0.0
        self.canvas.pollen_trail = []
        self.canvas.bee_visited = {path[0]} if path else set()
        if path and len(path) >= 2:
            for a, b in zip(path, path[1:]):
                if self.matriz[a][b] is not None:
                    self.flight_queue.append((a, b))
                else:
                    # Interrompe o voo se a aresta nao existir (rota invalida TSP)
                    break

    def _advance_algorithm_step(self):
        if self.gen is None:
            return
        try:
            estado = next(self.gen)
        except StopIteration:
            self.auto_running = False
            self.finished = True
            self.start_btn.setText("Concluido")
            if self.mode == "tsp" and self.canvas.best_path:
                self.canvas.current_path = self.canvas.best_path
                self._queue_path_flight(self.canvas.best_path)
                self.canvas.hud_text = "Concluido! Voando pela melhor rota"
                self.status_label.setText(
                    f"Execucao concluida. Melhor rota: {cv.formatar_rota(self.canvas.best_path)}"
                )
            else:
                self.status_label.setText("Execucao concluida.")
            self.canvas.update()
            return

        if self.mode == "tsp":
            self._handle_tsp_state(estado)
        else:
            self._handle_dijkstra_state(estado)

    def _handle_tsp_state(self, estado):
        rota_atual = estado["rota_atual"]
        melhor_rota = estado["melhor_rota"]
        self.canvas.current_path = rota_atual
        self.canvas.best_path = melhor_rota

        custo_atual = estado["custo_atual"]
        custo_txt = "inexistente" if custo_atual == float("inf") else _format_weight(custo_atual)
        menor = estado["menor_custo"]
        menor_txt = "inexistente" if menor == float("inf") else _format_weight(menor)

        self.canvas.hud_text = (
            f"Rota {estado['indice']}/{estado['total']} (custo: {custo_txt} | melhor: {menor_txt})"
        )
        self.status_label.setText(
            f"Permutacao {estado['indice']}/{estado['total']} | atual: {custo_txt} | melhor: {menor_txt}"
        )

        melhor_txt = "N/A" if melhor_rota is None else cv.formatar_rota(melhor_rota)
        self.log.append(
            f"[{estado['indice']}/{estado['total']}] {cv.formatar_rota(rota_atual)} = {custo_txt} "
            f"| melhor: {melhor_txt} ({menor_txt})"
        )

        self._queue_path_flight(rota_atual)
        self.canvas.update()

    def _handle_dijkstra_state(self, estado):
        self.canvas.visited = set(estado["visitados"])
        self.canvas.distances = list(estado["distancias"])
        self.canvas.highlight_node = estado["atual"]
        self.canvas.relaxed_edges = {(u, v) for u, v, _ in estado.get("relaxados", [])}

        # Formata mensagem amigavel com v1..vN
        atual = estado["atual"]
        if atual is None and not estado["concluido"]:
            msg = f"Inicializacao: dist[v{self.origin_spin.value()}] = 0, demais = ∞."
        elif atual is not None:
            d_u = _format_weight(estado["distancias"][atual])
            msg = f"Alveolo v{atual + 1} fixado (dist = {d_u}). Relaxadas {len(estado['relaxados'])} aresta(s)."
            if estado["concluido"]:
                msg += " Caminho encontrado!"
        else:
            msg = "Execucao finalizada."

        self.status_label.setText(msg)
        self.log.append(msg)
        for u, v, nd in estado.get("relaxados", []):
            self.log.append(f"  relaxou v{u + 1} → v{v + 1} (nova dist {_format_weight(nd)})")

        if estado.get("concluido") and estado.get("caminho"):
            caminho = estado["caminho"]
            custo = _format_weight(estado["custo"])
            self.canvas.current_path = caminho
            self.canvas.best_path = caminho
            self.canvas.hud_text = f"Menor trajeto: {cv.formatar_rota(caminho)} (custo {custo})"
            self.log.append(f"  CAMINHO MINIMO: {cv.formatar_rota(caminho)} (custo {custo})")
            self._queue_path_flight(caminho)
            self.auto_running = False
            self.finished = True
            self.start_btn.setText("Concluido")
        elif atual is not None:
            # Faz a abelha voar em direcao ao alveolo recem-fixado
            prev_node = estado["predecessores"][atual]
            start_node = prev_node if prev_node is not None else self.bee_current_node
            self.flight_queue = []
            self.flight_seg_idx = 0
            self.flight_t = 0.0
            if start_node != atual:
                self.flight_queue.append((start_node, atual))
            self.canvas.hud_text = f"Abelha indo para o alveolo v{atual + 1}"

        self.canvas.update()

    def _on_anim_tick(self):
        self.canvas.bee_scale_phase += 0.55

        if not self.flight_queue or self.flight_seg_idx >= len(self.flight_queue):
            if self.auto_running and not self.finished:
                self._advance_algorithm_step()
                if not self.flight_queue and not self.auto_running:
                    self.anim_timer.stop()
            else:
                self.anim_timer.stop()
            self.canvas.update()
            return

        # Velocidade controlada pelo slider (1 -> lento, 100 -> bem rapido)
        speed_val = self.speed_slider.value()
        step_t = 0.018 + (speed_val / 100.0) ** 1.6 * 0.28

        u, v = self.flight_queue[self.flight_seg_idx]
        self.flight_t += step_t

        if self.flight_t >= 1.0:
            self.flight_t = 0.0
            self.flight_seg_idx += 1
            self.bee_current_node = v
            self.canvas.bee_visited.add(v)
            pt_end, ang = self.canvas.edge_point_at(u, v, 1.0)
            self.canvas.bee_pos = pt_end
            self.canvas.bee_angle = ang
            self.canvas.pollen_trail.append(pt_end)
            if len(self.canvas.pollen_trail) > 22:
                self.canvas.pollen_trail.pop(0)
        else:
            pt, ang = self.canvas.edge_point_at(u, v, self.flight_t)
            self.canvas.bee_pos = pt
            self.canvas.bee_angle = ang
            self.canvas.pollen_trail.append(pt)
            if len(self.canvas.pollen_trail) > 22:
                self.canvas.pollen_trail.pop(0)

        self.canvas.update()


class HiveMainWindow(QMainWindow):
    """Janela principal com menu superior da colmeia e abas TSP / Dijkstra."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Colmeia de Grafos — Caixeiro Viajante (Forca Bruta) & Dijkstra")
        self.resize(1240, 820)

        self.tabs = QTabWidget()
        self.tabs.setElideMode(Qt.ElideNone)
        self.tabs.setUsesScrollButtons(False)
        tab_font = self.tabs.tabBar().font()
        tab_font.setBold(True)
        self.tabs.tabBar().setFont(tab_font)
        self.tsp_tab = HiveSimulatorWidget(mode="tsp")
        self.dijkstra_tab = HiveSimulatorWidget(mode="dijkstra")
        self.tabs.addTab(self.tsp_tab, "Caixeiro Viajante (Forca Bruta)")
        self.tabs.addTab(self.dijkstra_tab, "Dijkstra (Menor Trajeto)")
        self.setCentralWidget(self.tabs)

        self._create_menu_bar()

    def _active_tab(self):
        return self.tabs.currentWidget()

    def _create_menu_bar(self):
        bar = self.menuBar()

        # Menu Colmeia / Grafo
        grafo_menu = bar.addMenu("Colmeia (Grafo)")

        act_qtd = QAction("Alterar Quantidade de Alveolos (Vertices)...", self)
        act_qtd.triggered.connect(lambda: self._active_tab().prompt_node_count_dialog())
        grafo_menu.addAction(act_qtd)

        act_rand = QAction("Gerar Novos Valores Aleatorios de Trajeto", self)
        act_rand.triggered.connect(lambda: self._active_tab().randomize_graph())
        grafo_menu.addAction(act_rand)

        grafo_menu.addSeparator()

        act_tsp5 = QAction("Carregar Padrao TSP (5 alveolos)", self)
        act_tsp5.triggered.connect(lambda: self._active_tab().preset_combo.setCurrentIndex(0))
        grafo_menu.addAction(act_tsp5)

        act_dij18 = QAction("Carregar Padrao Dijkstra (18 alveolos)", self)
        act_dij18.triggered.connect(self._load_dijkstra_18)
        grafo_menu.addAction(act_dij18)

        grafo_menu.addSeparator()

        act_sair = QAction("Sair", self)
        act_sair.triggered.connect(self.close)
        grafo_menu.addAction(act_sair)

        # Menu Algoritmo
        algo_menu = bar.addMenu("Algoritmo")

        act_tab_tsp = QAction("Ir para Caixeiro Viajante (Forca Bruta)", self)
        act_tab_tsp.triggered.connect(lambda: self.tabs.setCurrentIndex(0))
        algo_menu.addAction(act_tab_tsp)

        act_tab_dij = QAction("Ir para Dijkstra (Menor Trajeto)", self)
        act_tab_dij.triggered.connect(lambda: self.tabs.setCurrentIndex(1))
        algo_menu.addAction(act_tab_dij)

        algo_menu.addSeparator()

        act_start = QAction("Iniciar / Pausar Voo da Abelha", self)
        act_start.triggered.connect(lambda: self._active_tab().toggle_run())
        algo_menu.addAction(act_start)

        act_direct = QAction("Calcular Melhor Rota Direta", self)
        act_direct.triggered.connect(lambda: self._active_tab().run_direct_solution())
        algo_menu.addAction(act_direct)

        act_reset = QAction("Reiniciar Simulacao", self)
        act_reset.triggered.connect(lambda: self._active_tab().reset_simulation())
        algo_menu.addAction(act_reset)

        # Menu Visualizacao
        view_menu = bar.addMenu("Visualizacao")
        layout_group = QActionGroup(self)

        act_favo = QAction("Layout em Favo de Colmeia", self, checkable=True, checked=True)
        act_favo.triggered.connect(lambda: self._active_tab().layout_combo.setCurrentIndex(0))
        layout_group.addAction(act_favo)
        view_menu.addAction(act_favo)

        act_anel = QAction("Layout em Anel Hexagonal", self, checkable=True)
        act_anel.triggered.connect(lambda: self._active_tab().layout_combo.setCurrentIndex(1))
        layout_group.addAction(act_anel)
        view_menu.addAction(act_anel)

        view_menu.addSeparator()

        act_weights = QAction("Mostrar Pesos nos Trajetos", self, checkable=True, checked=True)
        act_weights.toggled.connect(lambda checked: self._active_tab().weights_chk.setChecked(checked))
        view_menu.addAction(act_weights)

    def _load_dijkstra_18(self):
        self.tabs.setCurrentIndex(1)
        self.dijkstra_tab.preset_combo.setCurrentIndex(1)


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLESHEET)
    window = HiveMainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
