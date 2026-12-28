"""Secondo demo: ricostruzione dalla foto del conto e confronto con la ricerca alle chiusure. Uso: python3 demo.py DATI"""
import sys, json, datetime as dt, pandas as pd
D = sys.argv[1]; R = "/home/user/agentic_trading_system/stock"
f = json.load(open(f"{R}/ricerca/dati/demo2_foto_20261228.json"))
S = pd.read_csv(f"{D}/y_SPY.csv", index_col="d", parse_dates=True)
C = {d: float(S.Close[d]) for d in ("2026-12-18", "2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24")}
for t, e in zip(f["storia"]["timestamp"][-5:], f["storia"]["equity"][-5:]): print("conto", dt.datetime.utcfromtimestamp(t), e)
q = cassa = 0.0; eseg = 0.0
print("\nordini: eseguito, chiusura, scarto pb (positivo = costo), $ ; minuto")
for o in f["ordini"]:
    g = o["client_order_id"][6:16]; lato = 1 if o["side"] == "buy" else -1
    n, p = float(o["filled_qty"]), float(o["filled_avg_price"]); c = C[g]
    m = pd.read_csv(f"{D}/min_{g}.csv").iloc[0]
    print(g, o["side"], n, p, c, f"{1e4*lato*(p-c)/c:+.1f} pb {lato*(p-c)*n:+.2f}$ | barra del minuto apre {m.o} chiude {m.c} -> {1e4*lato*(p-m.o)/m.o:+.2f} pb",
          "| secondi", round((pd.Timestamp(o['filled_at'])-pd.Timestamp(o['submitted_at'])).total_seconds(), 1))
    q += lato * n; cassa -= lato * n * p; eseg += lato * (p - c) * n
fee = sum(float(a["net_amount"]) for a in f["attivita"] if a["activity_type"] == "FEE")
print(f"scarto totale {eseg:+.2f}$ | spese FEE {fee:.2f}$ | quote {q:.4f} contanti ricostruiti {100000+cassa+fee:,.2f} (conto {f['conto']['cash']})")
print(f"valore alla chiusura 24/12 ricostruito {100000+cassa+fee+q*C['2026-12-24']:,.2f} (conto {f['conto']['last_equity']})")
# parti del demo
P = {k: [10000.0, 0.0] for k in ("20", "50", "56")}
P["20"] = [-9957.046184666666, 27.359033333333333]; P["50"] = P["20"][:]; P["56"] = P["20"][:]
i23 = max(0, -(sum(v[0] for v in P.values()) + 20000)) * .0675 / 360
for v in P.values(): v[0] -= i23 / 3
c, n = P["56"]; P["56"] = [c + n * 732.95, 0.0]
for k in ("20", "50"):
    d = (55.0917 - 54.718066666666666) / 2 if False else 55.0917 / 2 - P[k][1]; P[k][0] -= d * 732.95; P[k][1] += d
i24 = max(0, -(P["20"][0] + P["50"][0] + 20000)) * .0675 / 360
for k in ("20", "50"):
    P[k][0] -= i24 / 2 + 0.5192 / 2 * 739.918; P[k][1] += 0.5192 / 2
val = {k: v[0] + v[1] * C["2026-12-24"] for k, v in P.items()}
print("interessi 23/12", round(i23, 2), "24/12", round(i24, 2), "| parti al 24/12:", {k: (round(x, 1), f"{x/100-100:+.2f}%") for k, x in val.items()})
tot4 = val["20"] + val["50"] + 20000; tot5 = tot4 + val["56"]
print(f"gruppo aperto (20,50,88,96) {tot4/400-100:+.2f}% | con la 56 {tot5/500-100:+.2f}% | parti + interessi non addebitati + spese = {tot5-50000+i23+i24+fee:.2f}$")
# ricerca alle chiusure: gruppo 20,50,(56 fino al 23) + 88,96 in contanti
G = ["2026-12-18", "2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24"]
def ideale(inizio, leve):
    P = {k: [10000.0, 0.0] for k in ("20", "50", "56")}; prima = None
    for d in G[G.index(inizio):]:
        if prima:
            deb = max(0, -(sum(v[0] for k, v in P.items() if not (k == "56" and v[1] == 0)) + 20000))
            neg = {k: -v[0] for k, v in P.items() if v[0] < 0 and v[1] > 0}
            i = deb * .0675 / 360 * (pd.Timestamp(d) - pd.Timestamp(prima)).days
            for k in neg: P[k][0] -= i * neg[k] / sum(neg.values())
        for k, v in P.items():
            val = v[0] + v[1] * C[d]
            w = 0 if (k == "56" and d >= "2026-12-23") else leve(d)
            n = w * val / C[d]; dn = n - v[1]; v[0] -= dn * C[d] + abs(dn) * C[d] * 0.0 + max(-dn, 0) * C[d] * 20.6e-6; v[1] = n
        prima = d
    return {k: v[0] + v[1] * C["2026-12-24"] for k, v in P.items()}
casi = {"A leva 2 dal 18/12 (ricerca come il demo di oggi)": ("2026-12-18", lambda d: 2),
        "B leva 2 ma entrata alla chiusura del 21/12": ("2026-12-21", lambda d: 2),
        "C entrata 21/12 a leva 1, leva 2 dal 22/12": ("2026-12-21", lambda d: 1 if d < "2026-12-22" else 2),
        "D entrata 18/12 a leva 1, leva 2 dal 22/12": ("2026-12-18", lambda d: 1 if d < "2026-12-22" else 2),
        "E leva 1 dal 18/12 (come il paper)": ("2026-12-18", lambda d: 1)}
for n, a in casi.items():
    x = ideale(*a); print(f"{n}: 20 {x['20']/100-100:+.3f}% 50 {x['50']/100-100:+.3f}% 56 {x['56']/100-100:+.3f}% | gruppo4 {(x['20']+x['50']+20000)/400-100:+.3f}% gruppo5 {(x['20']+x['50']+x['56']+20000)/500-100:+.3f}%")
