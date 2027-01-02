"""Mesi con guasti a caso dal 4/1/2027, tutte chiuse: si vende soltanto, mai sotto zero, mai piu' di quanto c'e', e dal primo giorno senza guasti il conto e' vuoto e non si ordina piu'. python3 -W ignore caso_lungo.py [semi]"""
import random
import sys
from casi import DOPO, E, V, Mondo, prezzi_giu

GUASTI = ["rifiuta", "perso", "mai", "scartato", "aperto", ("parziale_chiuso", 0.37), ("parziale_aperto", 0.6), ("parziale_chiuso", 0.999)]
GIORNI = ["2027-01-04"] + DOPO
tot = {"giri": 0, "ordini": 0, "giorni_per_vuotare": []}
for seme in range(int(sys.argv[1]) if len(sys.argv) > 1 else 60):
    r = random.Random(seme); inizio = seme % 3
    if inizio == 0: m = Mondo()
    elif inizio == 1: m = Mondo(parti={"20-vigilia": {"quote": 0.0, "contanti": 9.8, "fermi": 81.6712}}, pos={"SPY": 0, "BOXX": "81.6712"})
    else: m = Mondo(parti={"20-vigilia": {"quote": 11.1111, "contanti": 9.8, "fermi": 20.5}, "50-VIX9D": {"quote": 3.3333}, "88-IEF-fine-mese": {"quote": 50.1234}}, pos={"BOXX": "20.5"})
    fino = r.randint(3, 15); vero = m.s.get; yahoo = {"errori": {}}; E.scarica_dati = V.E.scarica_dati = lambda: dict(yahoo); pulito = vuoto = None
    for i, g in enumerate(GIORNI):
        guasto = i < fino
        m.s.fine_giorno(r.choice(["expired", "filled", None, "canceled"]) if guasto else "expired")
        m.s.come = {(g, s): r.choice(GUASTI) for s in E.SIMBOLI if guasto and r.random() < 0.6}
        m.s.get = vero
        if guasto and r.random() < 0.3: prezzi_giu(r.choice(E.SIMBOLI), vecchi=r.random() < 0.5)(m)
        yahoo["errori"] = {"SPY": "giu'", "IEF": "giu'"} if r.random() < 0.3 else {}
        prima = dict(m.s.pos)
        for ora in ("15:33:00", "15:43:00"):
            usc, es, post = m.giro(g, ora); tot["giri"] += 1; tot["ordini"] += len(post)
            for sim, lato, q, _ in post: assert lato == "sell" and float(q) <= float(prima[sim]) + 1e-9, (seme, g, post)
            if vuoto: assert not post, (seme, g, post)
        assert all(v >= 0 for v in m.s.pos.values()), (seme, g, m.s.pos)
        st = m.stato()
        for sim in E.SIMBOLI:
            if sim not in st["in_volo"]: assert abs(E.quote_delle_parti(st["parti"], sim) - float(m.s.pos.get(sim, 0))) < 1e-6, (seme, g, sim)
        if all(v == 0 for v in m.s.pos.values()) and not st["in_volo"] and not vuoto: vuoto = g
        if not guasto and pulito is None:
            pulito = g; assert vuoto and vuoto <= g, (seme, g, es, m.s.pos, st["in_volo"])
        if vuoto and not guasto and i > fino + 1: assert usc == 0 and m.fb.get("allarmi/demo2") is None, (seme, g, m.fb.get("allarmi/demo2"))
    assert m.fb["demo2"]["conto"]["quante"] == 0 and m.fb["demo2"]["conto"]["debito_parti"] == 0
    tot["giorni_per_vuotare"].append(GIORNI.index(vuoto))
x = tot.pop("giorni_per_vuotare"); print(tot, "semi", len(x), "giorno in cui si svuota: media", sum(x) / len(x), "massimo", max(x))
