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
