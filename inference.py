import json
from itertools import product


class BayesianNetwork:
    def __init__(self, data):
        self.name = data.get("name", "Retea bayesiana")
        self.nodes = data["nodes"]
        self.check_parents_exist()
        self.check_tables()
        self.sorted_vars = self.sort_parents_first()

    @classmethod
    def from_file(cls, path):
        with open(path, "r", encoding="utf-8") as file:
            return cls(json.load(file))

    def check_parents_exist(self):
        for node in self.nodes:
            for parent in self.nodes[node]["parents"]:
                if parent not in self.nodes:
                    raise ValueError(f"Nodul '{node}': parintele '{parent}' nu exista.")

    def check_tables(self):
       
        for node in self.nodes:
            values = self.nodes[node]["values"]
            table = self.nodes[node]["cpt"]

            parent_values = []
            for parent in self.nodes[node]["parents"]:
                parent_values.append(self.nodes[parent]["values"])

            expected_keys = set()
            for combination in product(*parent_values):
                expected_keys.add(",".join(combination))

            if set(table) != expected_keys:
                raise ValueError(f"Nodul '{node}': tabelul trebuie sa aiba liniile {sorted(expected_keys)}.")

            for key in table:
                row = table[key]
                if len(row) != len(values):
                    raise ValueError(f"Nodul '{node}', linia '{key}': trebuie {len(values)} probabilitati.")
                if min(row) < 0 or abs(sum(row) - 1) > 0.0001:
                    raise ValueError(f"Nodul '{node}', linia '{key}': valori pozitive cu suma 1.")


    def sort_parents_first(self):
        ordered = []
        while len(ordered) < len(self.nodes):
            added_something = False
            for node in self.nodes:
                if node not in ordered and self.all_parents_in(node, ordered):
                    ordered.append(node)
                    added_something = True
            if not added_something:
                raise ValueError("Reteaua contine un ciclu !")

        return ordered

    def all_parents_in(self, node, ordered):
        for parent in self.nodes[node]["parents"]:
            if parent not in ordered:
                return False
        return True

    def probability(self, node, value, known):
      
        parent_values = []
        for parent in self.nodes[node]["parents"]:
            parent_values.append(known[parent])

        key = ",".join(parent_values) 
        position = self.nodes[node]["values"].index(value)
        return self.nodes[node]["cpt"][key][position]

    def relevant_nodes(self, start_nodes):
        relevant = set()
        to_visit = list(start_nodes)
        while to_visit:
            node = to_visit.pop()
            if node not in relevant:
                relevant.add(node)
                to_visit.extend(self.nodes[node]["parents"])
        return [node for node in self.sorted_vars if node in relevant]

    def enumerate_all(self, remaining, known):
       
        if not remaining:
            return 1.0

        node = remaining[0]
        rest = remaining[1:]

        
        if node in known:
            p = self.probability(node, known[node], known)
            return p * self.enumerate_all(rest, known)

        total = 0.0
        for value in self.nodes[node]["values"]:
            extended = dict(known)
            extended[node] = value
            p = self.probability(node, value, extended)
            total += p * self.enumerate_all(rest, extended)
        return total

    def evidence_probability(self, evidence):
        return self.enumerate_all(self.relevant_nodes(evidence), evidence)

    def enumeration_ask(self, query, evidence):
        values = self.nodes[query]["values"]
        if query in evidence:
            certain = {value: float(value == evidence[query]) for value in values}
            return certain, dict(certain), 1.0, [query]

        relevant = self.relevant_nodes([query] + list(evidence))
        raw = {}
        for value in values:
            known = dict(evidence)
            known[query] = value
            raw[value] = self.enumerate_all(relevant, known)

        total = sum(raw.values())
        if total == 0:
            raise ValueError("Evidenta este imposibila: P(e) = 0.")
        alpha = 1 / total

        result = {}
        for value in values:
            result[value] = alpha * raw[value]
        return result, raw, alpha, relevant