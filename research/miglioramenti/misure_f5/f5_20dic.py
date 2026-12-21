"""Perché F5 nel paper ha perso circa il 4,5% domenica 20 dicembre 2026 (domanda del proprietario del 21 dicembre).

I pesi di F5 del lunedì 14 dicembre (research/programma6/paper/paper.json, uguali a quelli del bot: gate2 del 21 dicembre), portati
alla chiusura del 19 dicembre con i rendimenti del pannello (come gate2/exports/confronto_21dic.py), al 300% (1,5 volte i pesi del 200%).
I prezzi del 20 dicembre, ora per ora, da Hyperliquid (le candele dei suoi perpetui, gli stessi nomi; i prezzi di Binance del 20 dicembre
non sono ancora nell'archivio pubblico e la sua interfaccia non risponde da qui): stima, i prezzi di due borse diverse si muovono quasi
uguali ma non identici. Uso: python3 -m research.miglioramenti.misure_f5.f5_20dic
"""
import json
import time
from pathlib import Path

import numpy as np
import requests

from research.programma6 import seconda as sc
from research.programma6.paper import aggiorna as ag

QUI = Path(__file__).resolve().parent
INIZIO = 1797724800000          # 2026-12-20 00:00 UTC in millisecondi
FINE = INIZIO + 24 * 3600 * 1000


def nome_hl(s: str) -> str:
    b = s[:-4]
    return "k" + b[4:] if b.startswith("1000") else b


def candele(coin: str):
    r = requests.post("https://api.hyperliquid.xyz/info", json={"type": "candleSnapshot", "req": {
        "coin": coin, "interval": "1h", "startTime": INIZIO, "endTime": FINE - 1}}, timeout=20)
    r.raise_for_status()
    return [c for c in r.json() if INIZIO <= int(c["t"]) < FINE]


def main():
    pan = sc.pannello(); ag.applica_stima(pan); t0 = pan["t0"]; T = pan["close"].shape[0]
    from research.programma7.revisione_g1n import nucleo as n
    R = n.ritorni_tenuta(pan["open"], pan["close"]); F = pan["funding"]
    pj = json.load(open(QUI.parents[1] / "programma6" / "paper" / "paper.json"))["adesso"]["F5"]
    sim = pan["simboli"]; x = np.zeros(len(sim))
    for lato in ("long", "short"):
        for s, v in pj[lato].items():
            x[sim.index(s)] = v
    a = int(sc.giorno(2026, 12, 14) - t0)
    ultimo = sc.data(int(t0 + T - 1))
    for g in range(a, T):                                   # dal 14 al 19 dicembre: i pesi si muovono con i prezzi
        net = float(x @ R[g]) - float(x @ F[g])
        x = x * (1 + R[g]) / (1 + net)
    w = {sim[j]: 1.5 * float(x[j]) for j in np.flatnonzero(x)}   # al 300%, alla chiusura del 19 dicembre
    righe, ore = [], np.zeros(24)
    for s, peso in sorted(w.items(), key=lambda t: -abs(t[1])):
        try:
            c = candele(nome_hl(s))
        except Exception as e:  # noqa: BLE001
            righe.append({"moneta": s, "peso": peso, "errore": str(e)[:80]}); continue
        if len(c) < 20:
            righe.append({"moneta": s, "peso": peso, "errore": f"{len(c)} candele"}); continue
        o, cl = float(c[0]["o"]), float(c[-1]["c"])
        r = cl / o - 1
        for k in c:
            h = int((int(k["t"]) - INIZIO) // 3600000)
            ore[h] += peso * (float(k["c"]) / float(k["o"]) - 1)
        righe.append({"moneta": s, "peso": peso, "rendimento": r, "contributo": peso * r,
                      "minimo": min(float(k["l"]) for k in c) / o - 1, "massimo": max(float(k["h"]) for k in c) / o - 1})
        time.sleep(0.15)
    ok = [r for r in righe if "contributo" in r]
    tot = sum(r["contributo"] for r in ok)
    lunghi = sum(r["contributo"] for r in ok if r["peso"] > 0); corti = sum(r["contributo"] for r in ok if r["peso"] < 0)
    peso_ok = sum(abs(r["peso"]) for r in ok); peso_tot = sum(abs(v) for v in w.values())
    out = {"pannello_fino_al": ultimo, "somma_pesi": peso_tot, "peso_coperto": peso_ok, "totale": tot, "lunghi": lunghi, "corti": corti,
           "ore": ore.tolist(), "righe": righe}
    (QUI / "f5_20dic.json").write_text(json.dumps(out, indent=1))
    print(f"pannello fino al {ultimo}; pesi {peso_tot:.2f}, coperti {peso_ok:.2f}; stima del giorno {tot*100:+.2f}% "
          f"(comprate {lunghi*100:+.2f}, vendute {corti*100:+.2f})")
    for r in sorted(ok, key=lambda r: r["contributo"])[:12]:
        print(f"  {r['moneta']:14s} peso {r['peso']*100:+6.2f}%  prezzo {r['rendimento']*100:+6.2f}%  contributo {r['contributo']*100:+.2f}")
    print("  ... le migliori:")
    for r in sorted(ok, key=lambda r: -r["contributo"])[:5]:
        print(f"  {r['moneta']:14s} peso {r['peso']*100:+6.2f}%  prezzo {r['rendimento']*100:+6.2f}%  contributo {r['contributo']*100:+.2f}")
    print("  mancanti:", [(r["moneta"], r.get("errore")) for r in righe if "contributo" not in r])
    print("  ore (UTC) peggiori:", sorted(((round(v*100, 2), h) for h, v in enumerate(ore)))[:5])


if __name__ == "__main__":
    main()
