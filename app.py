import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from inference import BayesianNetwork

UNKNOWN = "necunoscut"


class BayesApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Retele bayesiene - inferenta prin enumerare")
        self.geometry("1000x620")
        self.network = None
        self.evidence_boxes = {}
        self.query = tk.StringVar()
        self.build_window()

        start_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "laborator.json")
        if os.path.exists(start_file):
            self.load(start_file)

    def build_window(self):
        left = ttk.Frame(self, padding=10)
        left.pack(side="left", fill="y")

        ttk.Button(left, text="Incarca retea (.json)", command=self.choose_file).pack(fill="x")

        self.node_panel = ttk.Frame(left)
        self.node_panel.pack(fill="x", pady=10)

        ttk.Button(left, text="Reseteaza", command=self.reset).pack(fill="x")

        self.result_label = ttk.Label(left, font=("Consolas", 11), justify="left", wraplength=330)
        self.result_label.pack(anchor="w", pady=10)

        self.canvas = tk.Canvas(self, bg="white")
        self.canvas.pack(side="right", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw())

    def choose_file(self):
        path = filedialog.askopenfilename(filetypes=[("Retea JSON", "*.json")])
        if path:
            self.load(path)

    def load(self, path):
        try:
            self.network = BayesianNetwork.from_file(path)
        except Exception as error:
            messagebox.showerror("Fisier invalid", str(error))
            return

        for widget in self.node_panel.winfo_children():
            widget.destroy()
        self.evidence_boxes = {}

        ttk.Label(self.node_panel, text="Interogheaza").grid(row=0, column=0, sticky="w")
        ttk.Label(self.node_panel, text="Observat").grid(row=0, column=1, sticky="w")

        for row, node in enumerate(self.network.sorted_vars, start=1):
            ttk.Radiobutton(self.node_panel, text=node, value=node, variable=self.query,
                            command=self.update_result).grid(row=row, column=0, sticky="w", pady=2)

            values = [UNKNOWN] + self.network.nodes[node]["values"]
            box = ttk.Combobox(self.node_panel, values=values, state="readonly", width=13)
            box.set(UNKNOWN)
            box.grid(row=row, column=1, padx=(10, 0))
            box.bind("<<ComboboxSelected>>", lambda event: self.update_result())
            self.evidence_boxes[node] = box

        self.query.set(self.network.sorted_vars[0])
        self.update_result()

    def read_evidence(self):
        evidence = {}
        for node, box in self.evidence_boxes.items():
            if box.get() != UNKNOWN:
                evidence[node] = box.get()
        return evidence

    def reset(self):
        for box in self.evidence_boxes.values():
            box.set(UNKNOWN)
        self.update_result()

    def update_result(self):
        if self.network is None:
            return
        query = self.query.get()
        evidence = self.read_evidence()

        try:
            result = self.network.enumeration_ask(query, evidence)[0]
            p_evidence = self.network.evidence_probability(evidence)
            if p_evidence == 0:
                raise ValueError("Evidenta este imposibila: P(e) = 0.")
            lines = [f"Probabilitati pentru {query}:"]
            for value, p in result.items():
                lines.append(f"  {value}: {p * 100:.2f}%")
            lines.append(f"\nP(e) = {p_evidence:.6f}")
            text = "\n".join(lines)
        except ValueError as error:
            text = str(error)

        self.result_label.config(text=text)
        self.draw()

    def node_positions(self):
        """Parintii stau deasupra copiilor."""
        level = {}
        rows = {}
        for node in self.network.sorted_vars:
            parents = self.network.nodes[node]["parents"]
            level[node] = 1 + max([level[p] for p in parents], default=-1)
            rows.setdefault(level[node], []).append(node)

        width = max(self.canvas.winfo_width(), 500)
        height = max(self.canvas.winfo_height(), 500)
        positions = {}
        for row, nodes in rows.items():
            for index, node in enumerate(nodes):
                x = width * (index + 1) / (len(nodes) + 1)
                y = height * (row + 1) / (len(rows) + 1)
                positions[node] = (x, y)
        return positions

    def draw(self):
        if self.network is None:
            return
        self.canvas.delete("all")
        positions = self.node_positions()
        evidence = self.read_evidence()

        for node, (x, y) in positions.items():
            for parent in self.network.nodes[node]["parents"]:
                px, py = positions[parent]
                self.canvas.create_line(px, py + 25, x, y - 25, arrow="last")

        for node, (x, y) in positions.items():
            color, label = "white", node
            if node in evidence:
                color, label = "#cfe2ff", f"{node}\n= {evidence[node]}"
            elif node == self.query.get():
                color, label = "#d1f2d9", f"{node}\n?"
            self.canvas.create_oval(x - 75, y - 25, x + 75, y + 25, fill=color)
            self.canvas.create_text(x, y, text=label, justify="center")


if __name__ == "__main__":
    BayesApp().mainloop()
