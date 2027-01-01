"""Prova 332: prezzi d'asta di chiusura (Alpaca, /v2/stocks/auctions) dei giorni di entrata e uscita. Si tengono solo i giorni che servono. Nessun rendimento.
Si può interrompere e riprendere. Al massimo 40 richieste al minuto (dati.chiedi). Uso: python3 -m stock.ricerca.prova_332.aste"""
import time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, requests
from stock.ricerca.prova_332.casi import D, scelte
from stock.ricerca.prova_332.dati import chiedi
from stock.ricerca.scarica_aste import scegli

A = D / "aste"


def servono():
    e5, e10 = pd.read_parquet(D / "eventi_x5.parquet"), pd.read_parquet(D / "eventi_x10.parquet")
    parti = [e5[(e5.gruppo == "azioni")], scelte(e10, "V2"), scelte(e5, "immobiliari_credito")]
    t = pd.concat([p[["simbolo", c]].rename(columns={c: "g"}) for p in parti for c in ("entrata", "uscita")])
    return t.drop_duplicates().sort_values(["simbolo", "g"]).reset_index(drop=True)


def blocco(S, t):
    """Righe (sim, g, ch) dei giorni voluti per i simboli S; se un simbolo non è accettato si divide il blocco."""
    voluti = set(zip(t.simbolo, t.g.dt.strftime("%Y-%m-%d"))); R, tok = [], None
    try:
        while True:
            p = dict(symbols=",".join(S), start=str(t.g.min().date()), end=str(t.g.max().date()) + "T23:59:00Z", limit=10000, feed="sip")
            if tok: p["page_token"] = tok
            j = chiedi("v2/stocks/auctions", p)
            for s, L in (j.get("auctions") or {}).items():
                for r in L:
                    if (s, r["d"]) in voluti: R.append((s, r["d"], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
            tok = j.get("next_page_token")
            if not tok: return R
    except requests.HTTPError as e:
        if e.response.status_code not in (400, 422): raise
        if len(S) == 1: print("simbolo rifiutato", S[0], flush=True); return []
        m = len(S) // 2
        return blocco(S[:m], t[t.simbolo.isin(S[:m])]) + blocco(S[m:], t[t.simbolo.isin(S[m:])])


def main():
    A.mkdir(exist_ok=True); t = servono(); S = sorted(t.simbolo.unique()); t0 = time.time()
    print("simboli", len(S), "coppie simbolo-giorno", len(t), flush=True)
    def uno(k):
        f = A / f"b_{k:05d}.parquet"
        if f.exists(): return
        s = S[k:k + 50]; R = blocco(s, t[t.simbolo.isin(s)])
        d = pd.DataFrame(R, columns=["sim", "g", "ch"]); d["g"] = pd.to_datetime(d.g); d["ch"] = d.ch.astype(float)
        assert d.empty or d.g.max() <= pd.Timestamp("2024-12-31")
        d.to_parquet(f, index=False)
        print(k, len(d), round(time.time() - t0), flush=True)
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(uno, range(0, len(S), 50)))
    print("fatto", flush=True)


if __name__ == "__main__":
    main()
