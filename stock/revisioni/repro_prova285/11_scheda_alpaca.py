"""5 bis. Solo conteggio: quanti dei titoli della prova ancora quotati oggi risultano prestabili sulla scheda di Alpaca. Una richiesta sola (GET), nessun ordine, nessun prezzo del 2025-2026."""
import re, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import pandas as pd, requests
import motore as M

e, B, A, f, S = M.prepara(); r, info, ops = M.conto(f, S)
x = requests.get("https://paper-api.alpaca.markets/v2/assets", params=dict(status="active", asset_class="us_equity"), timeout=120)
print("risposta", x.status_code)
a = pd.DataFrame(x.json())
a = a[a.exchange.isin(["NYSE", "NASDAQ", "AMEX", "ARCA", "BATS"])].drop_duplicates("symbol").set_index("symbol")
print("campi", [c for c in a.columns if re.search("short|borrow|margin", c)])
st = a["borrow_status"] if "borrow_status" in a else a.easy_to_borrow.map({True: "easy_to_borrow", False: "non facile"})
print("tutti i titoli attivi:", len(a), "prestabili (shortable)", int(a.shortable.sum()), "facili", int(a.easy_to_borrow.sum()), "|", st.fillna("vuoto").value_counts().to_dict())
tick = e.set_index("cik").tickers.fillna("")
R = []
for z in f.itertuples():
    oggi = [t for t in str(tick.get(z.cik, "")).split("|") if t in a.index and not (len(t) == 5 and t[-1] in "WUR")]
    t = oggi[0] if oggi else None
    R.append(dict(sim=z.sim, anno=M.K[z.i].year, aperta=z.cik in set(ops.cik), oggi=t, short=bool(a.shortable[t]) if t else None, facile=bool(a.easy_to_borrow[t]) if t else None, stato=st[t] if t else None))
t = pd.DataFrame(R)
for nome, q in (("210 eventi", t), ("91 operazioni", t[t.aperta]), ("entrate 2023-2024", t[t.anno >= 2023]), ("entrate 2021-2022", t[t.anno.isin([2021, 2022])])):
    v = q[q.oggi.notna()]
    print(f"{nome}: {len(q)}, ancora in borsa oggi {len(v)}, shortable {int(v.short.astype(bool).sum())}, facili {int(v.facile.astype(bool).sum())}, stati {v.stato.fillna('vuoto').value_counts().to_dict()}")
print("non facili oggi:", t[(t.oggi.notna()) & (t.facile == False)].oggi.tolist())
