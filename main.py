import tkinter as tk
from tkinter import ttk
import numpy as np
from collections import defaultdict

class SurfaceLabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Лабораторная №12: Построение поверхностей")
        self.root.geometry("1020x720")

        self.control_pts = []
        self.current_method = "Безье"
        self.subdiv_step = 0
        self.max_steps = 3
        self.bezier_grid = (4, 4)

        # UI vars
        self.show_ctrl = tk.BooleanVar(value=True)
        self.show_refined = tk.BooleanVar(value=True)
        self.show_surface = tk.BooleanVar(value=True)

        self.build_ui()

    def build_ui(self):
        main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left panel
        left = ttk.Frame(main_pane, width=280)
        main_pane.add(left)

        # Right panel (canvas)
        right = ttk.Frame(main_pane)
        main_pane.add(right)

        # === Method selection ===
        method_frm = ttk.LabelFrame(left, text="Метод")
        method_frm.pack(fill=tk.X, pady=(0, 10))
        self.method_var = tk.StringVar(value="Безье")
        for name, val in [
            ("Поверхность Безье", "Безье"),
            ("Поверхность Ду-Сабина", "Ду-Сабин"),
            ("Поверхность Кэтмулла-Кларка", "Кэтмулл-Кларк")
        ]:
            ttk.Radiobutton(method_frm, text=name, value=val,
                            variable=self.method_var,
                            command=self.on_method_change).pack(anchor=tk.W, padx=5, pady=2)

        # === Point control ===
        pts_frm = ttk.LabelFrame(left, text="Точки")
        pts_frm.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(pts_frm, text="Клик по холсту → добавить точку", command=self.hint_add).pack(fill=tk.X, pady=2)
        ttk.Button(pts_frm, text="Создать сетку Безье", command=self.make_bezier_grid).pack(fill=tk.X, pady=2)
        ttk.Button(pts_frm, text="Очистить всё", command=self.clear_all).pack(fill=tk.X, pady=2)

        # === Bezier grid params ===
        grid_frm = ttk.LabelFrame(left, text="Сетка Безье")
        grid_frm.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(grid_frm, text="Строки:").pack(anchor=tk.W, padx=5)
        self.rows_var = tk.StringVar(value="4")
        ttk.Entry(grid_frm, textvariable=self.rows_var, width=6).pack(pady=2)
        ttk.Label(grid_frm, text="Столбцы:").pack(anchor=tk.W, padx=5)
        self.cols_var = tk.StringVar(value="4")
        ttk.Entry(grid_frm, textvariable=self.cols_var, width=6).pack(pady=2)

        # === Subdivision params ===
        sub_frm = ttk.LabelFrame(left, text="Параметры")
        sub_frm.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(sub_frm, text="Макс. шагов:").pack(anchor=tk.W, padx=5)
        self.steps_var = tk.StringVar(value="3")
        ttk.Entry(sub_frm, textvariable=self.steps_var, width=6).pack(pady=2)

        # === Controls ===
        ctrl_frm = ttk.LabelFrame(left, text="Управление")
        ctrl_frm.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(ctrl_frm, text="Полное построение", command=self.full_build).pack(fill=tk.X, pady=2)
        ttk.Button(ctrl_frm, text="Следующий шаг", command=self.next_step).pack(fill=tk.X, pady=2)
        ttk.Button(ctrl_frm, text="Сброс", command=self.reset_steps).pack(fill=tk.X, pady=2)

        # === Display options ===
        view_frm = ttk.LabelFrame(left, text="Отображение")
        view_frm.pack(fill=tk.X, pady=(0, 10))
        ttk.Checkbutton(view_frm, text="Исходные точки", variable=self.show_ctrl, command=self.redraw).pack(anchor=tk.W, padx=5)
        ttk.Checkbutton(view_frm, text="Промежуточные точки", variable=self.show_refined, command=self.redraw).pack(anchor=tk.W, padx=5)
        ttk.Checkbutton(view_frm, text="Поверхность", variable=self.show_surface, command=self.redraw).pack(anchor=tk.W, padx=5)

        # === Info panel ===
        info_frm = ttk.LabelFrame(left, text="Информация")
        info_frm.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        self.info_txt = tk.Text(info_frm, height=7, font=("Consolas", 9))
        self.info_txt.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # === Canvas ===
        self.canvas = tk.Canvas(right, bg="white", width=700, height=700)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self.on_click)

        self.update_info()
        self.redraw()

    def on_method_change(self):
        self.current_method = self.method_var.get()
        self.reset_steps()

    def hint_add(self):
        self.info_txt.insert(tk.END, "Добавьте точки, кликая на холсте.\n")
        self.info_txt.see(tk.END)

    def clear_all(self):
        self.control_pts = []
        self.subdiv_step = 0
        self.redraw()
        self.update_info()

    def on_click(self, event):
        if len(self.control_pts) < 30:
            self.control_pts.append((event.x, event.y))
            self.reset_steps()
            self.redraw()
            self.update_info()

    def get_steps(self):
        try:
            self.max_steps = max(1, min(6, int(self.steps_var.get())))
        except:
            self.max_steps = 3
            self.steps_var.set("3")

    def full_build(self):
        self.get_steps()
        self.subdiv_step = self.max_steps
        self.redraw()

    def next_step(self):
        self.get_steps()
        if self.subdiv_step < self.max_steps:
            self.subdiv_step += 1
        self.redraw()

    def reset_steps(self):
        self.subdiv_step = 0
        self.redraw()

    def make_bezier_grid(self):
        try:
            r = max(2, min(6, int(self.rows_var.get())))
            c = max(2, min(6, int(self.cols_var.get())))
        except:
            r, c = 4, 4
        self.bezier_grid = (r, c)
        self.control_pts = []
        w, h = 650, 650
        mx = 50
        for i in range(r):
            for j in range(c):
                x = mx + j * (w - 2*mx) / max(1, c-1)
                y = mx + i * (h - 2*mx) / max(1, r-1)
                # slight noise for inner points
                if 0 < i < r-1 and 0 < j < c-1:
                    x += np.random.uniform(-20, 20)
                    y += np.random.uniform(-20, 20)
                self.control_pts.append((x, y))
        self.reset_steps()
        self.redraw()
        self.update_info()

    def update_info(self):
        self.info_txt.delete(1.0, tk.END)
        self.info_txt.insert(tk.END, f"Метод: {self.current_method}\n")
        self.info_txt.insert(tk.END, f"Точек: {len(self.control_pts)}\n")
        self.info_txt.insert(tk.END, f"Шаг: {self.subdiv_step}\n")
        if self.current_method == "Безье":
            r, c = self.bezier_grid
            self.info_txt.insert(tk.END, f"Сетка: {r}×{c}\n")
        self.info_txt.insert(tk.END, "\n")
        if self.control_pts:
            self.info_txt.insert(tk.END, "Точки:\n")
            for i, (x, y) in enumerate(self.control_pts[:8]):
                self.info_txt.insert(tk.END, f" {i}: ({x:.0f}, {y:.0f})\n")
            if len(self.control_pts) > 8:
                self.info_txt.insert(tk.END, " ...\n")

    def redraw(self):
        self.canvas.delete("all")
        if not self.control_pts:
            return

        # Draw control polygon
        if self.show_ctrl.get():
            for x, y in self.control_pts:
                self.canvas.create_oval(x-3, y-3, x+3, y+3, fill="red")
            if self.current_method == "Безье":
                r, c = self.bezier_grid
                if len(self.control_pts) >= r * c:
                    pts = self.control_pts
                    for i in range(r):
                        for j in range(c-1):
                            a = pts[i*c + j]
                            b = pts[i*c + j+1]
                            self.canvas.create_line(a, b, fill="red", dash=(2,2))
                    for j in range(c):
                        for i in range(r-1):
                            a = pts[i*c + j]
                            b = pts[(i+1)*c + j]
                            self.canvas.create_line(a, b, fill="red", dash=(2,2))
            else:
                n = len(self.control_pts)
                for i in range(n):
                    a = self.control_pts[i]
                    b = self.control_pts[(i+1) % n]
                    self.canvas.create_line(a, b, fill="red", dash=(3,2))

        # Draw surface
        if self.current_method == "Безье":
            self.render_bezier_surface()
        elif self.current_method == "Ду-Сабин":
            self.render_du_sabin()
        elif self.current_method == "Кэтмулл-Кларк":
            self.render_catmull_clark()

    # === BÉZIER SURFACE ===
    def bernstein(self, i, n, t):
        from math import comb
        return comb(n, i) * (t**i) * ((1-t)**(n-i))

    def eval_bezier(self, pts, rows, cols, u, v):
        n, m = rows - 1, cols - 1
        res = np.array([0.0, 0.0])
        for i in range(rows):
            for j in range(cols):
                idx = i * cols + j
                if idx < len(pts):
                    res += self.bernstein(i, n, u) * self.bernstein(j, m, v) * np.array(pts[idx])
        return tuple(res)

    def render_bezier_surface(self):
        if self.subdiv_step == 0 or len(self.control_pts) < 4:
            return
        r, c = self.bezier_grid
        if len(self.control_pts) < r * c:
            return
        res = min(25, 10 + self.subdiv_step * 5)
        surf = []
        for i in range(res):
            u = i / (res - 1)
            row = []
            for j in range(res):
                v = j / (res - 1)
                pt = self.eval_bezier(self.control_pts, r, c, u, v)
                row.append(pt)
            surf.append(row)
        if self.show_surface.get():
            for i in range(res):
                for j in range(res - 1):
                    self.canvas.create_line(surf[i][j], surf[i][j+1], fill="blue", width=1)
            for j in range(res):
                for i in range(res - 1):
                    self.canvas.create_line(surf[i][j], surf[i+1][j], fill="blue", width=1)
        if self.show_refined.get():
            for row in surf:
                for x, y in row:
                    self.canvas.create_oval(x-1.5, y-1.5, x+1.5, y+1.5, fill="lightblue")

    # === DU-SABIN ===
    def du_sabin_step(self, pts):
        if len(pts) < 3:
            return pts
        new_pts = []
        n = len(pts)
        for i in range(n):
            p0 = np.array(pts[(i-1) % n])
            p1 = np.array(pts[i])
            p2 = np.array(pts[(i+1) % n])
            new_pt = 0.25 * p0 + 0.5 * p1 + 0.25 * p2
            new_pts.append(tuple(new_pt))
        return new_pts

    def render_du_sabin(self):
        if self.subdiv_step == 0:
            return
        current = self.control_pts[:]
        for _ in range(self.subdiv_step):
            current = self.du_sabin_step(current)
            if not current:
                break
        n = len(current)
        if self.show_surface.get():
            for i in range(n):
                a = current[i]
                b = current[(i+1) % n]
                self.canvas.create_line(a, b, fill="purple", width=2)
        if self.show_refined.get():
            for x, y in current:
                self.canvas.create_oval(x-3, y-3, x+3, y+3, fill="magenta")

    # === CATMULL-CLARK ===
    def render_catmull_clark(self):
        if self.subdiv_step == 0 or len(self.control_pts) < 3:
            return

        # Предполагаем: одна грань = все точки в control_pts (замкнутый многоугольник)
        face = list(range(len(self.control_pts)))  # одна грань
        vertices = [np.array(p, dtype=float) for p in self.control_pts]
        faces = [face]

        for step in range(self.subdiv_step):
            vertices, faces = self.catmull_clark_subdivide(vertices, faces)

        # Визуализация: соединяем рёбра
        edge_set = set()
        for f in faces:
            nf = len(f)
            for i in range(nf):
                a, b = f[i], f[(i+1) % nf]
                edge = tuple(sorted((a, b)))
                edge_set.add(edge)

        if self.show_surface.get():
            for a, b in edge_set:
                x1, y1 = vertices[a]
                x2, y2 = vertices[b]
                self.canvas.create_line(x1, y1, x2, y2, fill="darkgreen", width=1)

        if self.show_refined.get():
            for x, y in vertices:
                self.canvas.create_oval(x-2, y-2, x+2, y+2, fill="lime")

    def catmull_clark_subdivide(self, vertices, faces):
        nV = len(vertices)
        face_points = []
        for f in faces:
            pts = [vertices[i] for i in f]
            centroid = np.mean(pts, axis=0)
            face_points.append(centroid)

        # Edge midpoints and edge points
        edge_to_face = defaultdict(list)
        for fi, f in enumerate(faces):
            nf = len(f)
            for i in range(nf):
                a, b = f[i], f[(i+1) % nf]
                key = tuple(sorted((a, b)))
                edge_to_face[key].append(fi)

        edge_points = {}
        edge_midpoints = {}
        for edge, face_list in edge_to_face.items():
            a, b = edge
            mid = (vertices[a] + vertices[b]) / 2.0
            edge_midpoints[edge] = mid
            if len(face_list) == 2:
                f1, f2 = face_list
                avg = (face_points[f1] + face_points[f2]) / 2.0
                edge_pt = (mid + avg) / 2.0
            else:
                edge_pt = mid
            edge_points[edge] = edge_pt

        # Vertex points
        vertex_faces = defaultdict(list)
        vertex_edges = defaultdict(list)
        for fi, f in enumerate(faces):
            for v in f:
                vertex_faces[v].append(fi)
            nf = len(f)
            for i in range(nf):
                a, b = f[i], f[(i+1) % nf]
                key = tuple(sorted((a, b)))
                vertex_edges[a].append(key)
                vertex_edges[b].append(key)

        new_vertices = []
        new_vertex_map = {}

        # Add face points
        for pt in face_points:
            new_vertices.append(pt)
        face_offset = 0
        edge_offset = len(face_points)
        vert_offset = edge_offset + len(edge_points)

        # Add edge points
        edge_index_map = {}
        for idx, (edge, pt) in enumerate(edge_points.items()):
            new_vertices.append(pt)
            edge_index_map[edge] = edge_offset + idx

        # Add vertex points
        for v_idx in range(nV):
            v = vertices[v_idx]
            F = np.mean([face_points[fi] for fi in vertex_faces[v_idx]], axis=0)
            R = np.mean([edge_midpoints[e] for e in vertex_edges[v_idx]], axis=0)
            n = len(vertex_faces[v_idx])
            if n >= 3:
                Q = (F + 2*R + (n - 3)*v) / n
            else:
                Q = v
            new_vertices.append(Q)
            new_vertex_map[v_idx] = vert_offset + len(new_vertex_map)

        # Build new faces
        new_faces = []
        for fi, f in enumerate(faces):
            nf = len(f)
            face_pt_idx = face_offset + fi
            for i in range(nf):
                v_curr = f[i]
                v_next = f[(i+1) % nf]
                edge_key = tuple(sorted((v_curr, v_next)))
                edge_idx = edge_index_map[edge_key]
                v_curr_new = new_vertex_map[v_curr]
                # Order: face_center → edge_i → vertex → edge_{i-1}
                new_face = [
                    face_pt_idx,
                    edge_idx,
                    v_curr_new,
                    edge_index_map[tuple(sorted((f[i-1], v_curr)))]
                ]
                new_faces.append(new_face)

        return new_vertices, new_faces

# === RUN ===
if __name__ == "__main__":
    root = tk.Tk()
    app = SurfaceLabApp(root)
    root.mainloop()