from inference import BayesianNetwork

def test_laborator():
    bn = BayesianNetwork.from_file("laborator.json")
    probs, _, alpha, _ = bn.enumeration_ask("Gripa", {"Oboseala": "Da", "Anorexie": "Da"})
    assert abs(probs["Da"] - 0.39628) < 1e-3, f"Eroare Gripa=Da: {probs['Da']}"
    assert abs(probs["Nu"] - 0.60372) < 1e-3, f"Eroare Gripa=Nu: {probs['Nu']}"
    print("[OK] Validare Laborator 11: Gripa=Da ->", round(probs["Da"] * 100, 2), "%")

def test_restanta():
    bn = BayesianNetwork.from_file("restanta.json")
    p_base, _, _, _ = bn.enumeration_ask("Promovare_Examen", {})
    p_risk, _, _, _ = bn.enumeration_ask(
        "Promovare_Examen",
        {"Job_PartTime": "Da", "Dificultate_Materie": "Grea", "Prezenta": "Scazuta"}
    )
    assert p_risk["Restanta"] > p_base["Restanta"]
    print(f"[OK] Retea Restanta: Risc baza = {p_base['Restanta']*100:.2f}%, Risc cu factori agravanti = {p_risk['Restanta']*100:.2f}%")

def test_securitate_explaining_away():
    bn = BayesianNetwork.from_file("securitate.json")
    p1, _, _, _ = bn.enumeration_ask("Infectie_Malware", {"Trafic_Neobisnuit": "Da"})
    p2, _, _, _ = bn.enumeration_ask("Infectie_Malware", {"Trafic_Neobisnuit": "Da", "Atac_DDoS": "Da"})
    assert p2["Da"] < p1["Da"]
    print(f"[OK] Retea Securitate (Explaining Away): P(Malware|Trafic) = {p1['Da']*100:.2f}% -> P(Malware|Trafic, DDoS) = {p2['Da']*100:.2f}%")

if __name__ == "__main__":
    test_laborator()
    test_restanta()
    test_securitate_explaining_away()
    print("\nToate testele au trecut cu succes!")
