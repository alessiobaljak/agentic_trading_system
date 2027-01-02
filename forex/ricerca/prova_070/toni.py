"""Tono di ogni discorso delle dieci banche (regole della prova 070). Scrive in dati/p070/tmp/toni.csv e punti_estratti.json (non nel repository)."""
from __future__ import annotations
import json, re
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

D = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p070/tmp")
BANCHE = {"USD": "Board of Governors|Federal Reserve", "EUR": "European Central Bank", "GBP": "Bank of England", "JPY": "Bank of Japan",
          "CHF": "Swiss National", "AUD": "Reserve Bank of Australia", "NZD": "Reserve Bank of New Zealand", "CAD": "Bank of Canada",
          "SEK": "Riksbank", "NOK": "Norges|Bank of Norway"}
NOMI = {w: 1 for w in "inflation price prices wage wages costs demand growth activity economy employment rate rates".split()}
NOMI.update({"unemployment": -1, "slack": -1})
SU = set("increase increases increased increasing rise rises rose risen rising higher high stronger strong strengthen strengthened strengthening accelerate accelerated accelerating elevated upward tighten tightened tightening tighter raise raised raising hike hikes pickup firm firmer".split())
GIU = set("decrease decreases decreased decreasing decline declines declined declining fall falls fell fallen falling lower lowered lowering low weak weaker weaken weakened weakening slow slower slowed slowing slowdown subdued downward moderate moderated moderating soft softer ease eased easing cut cuts reduce reduced reducing reduction".split())


def punti(testo: str) -> list:
    """(frase, indice del nome, indice della parola di verso, punto) per ogni punto."""
    out = []
    for f in re.split(r"[.;!?]", testo.lower()):
        w = re.findall(r"[a-z]+", f)
        for i, x in enumerate(w):
            if x not in NOMI or (x in ("rate", "rates") and i and w[i - 1] in ("exchange", "unemployment")): continue
            trovato = None
            for k in range(1, 5):
                for j in (i - k, i + k):                      # prima quella che precede
                    if 0 <= j < len(w) and (w[j] in SU or w[j] in GIU): trovato = j; break
                if trovato is not None: break
            if trovato is not None: out.append((f, i, trovato, (1 if w[trovato] in SU else -1) * NOMI[x]))
    return out


def pubblicato(u: str):
    m = re.search(r"/r(\d{6})[a-z]*\.", str(u))
    if not m: return pd.NaT
    s = m.group(1)
    return pd.to_datetime(("19" if s[0] in "789" else "20") + s, format="%Y%m%d", errors="coerce")


def discorsi(colonne=("url", "date", "affiliation", "full_text")):
    visti = set()
    for b in pq.ParquetFile(D / "discorsi_bis.parquet").iter_batches(batch_size=500, columns=list(colonne)):
        for r in b.to_pylist():
            if r["url"] in visti: continue
            visti.add(r["url"])
            d = pd.to_datetime(str(r["date"])[:10], errors="coerce")
            if pd.isna(d) or d < pd.Timestamp("2013-06-01") or d > pd.Timestamp("2024-12-31"): continue
            a = str(r["affiliation"] or ""); v = [k for k, x in BANCHE.items() if re.search(x, a, re.I)]
            if not v: continue
            p = pubblicato(r["url"]); disp = max(d, p) if pd.notna(p) else d + pd.Timedelta(days=14)
            if disp > pd.Timestamp("2024-12-31"): continue
            yield r["url"], v, d, p, disp, str(r["full_text"] or "")


if __name__ == "__main__":
    righe = []
    for url, v, d, p, disp, testo in discorsi():
        pt = punti(testo); n = len(pt)
        righe.append((url, v[0], len(v), d, disp, pd.notna(p), n, float(np.mean([x[3] for x in pt])) if n else np.nan, len(testo)))
    t = pd.DataFrame(righe, columns=["url", "valuta", "banche", "data", "disp", "ha_data", "punti", "tono", "lettere"])
    t.to_csv(D / "toni.csv", index=False)
    x = t[t["data"].dt.year >= 2015].sort_values("url")
    print("discorsi 2015-2024:", len(x), "| con due banche:", int((x.banche > 1).sum()))
    print("controllo 1, data nell'indirizzo:", round(x.ha_data.mean() * 100, 3), "%")
    print("controllo 2, almeno 3 punti:", round((x.punti >= 3).mean() * 100, 2), "%")
    y = x[x.punti >= 3].groupby(["valuta", x.data.dt.year]).tono.mean()
    for v in ("USD", "EUR", "GBP"):
        print("controllo 4", v, "2020:", round(y[(v, 2020)], 4), "2022:", round(y[(v, 2022)], 4), "passa:", bool(y[(v, 2022)] > y[(v, 2020)]))
    # controllo 5: 20 punti a caso fra tutti, ordine per indirizzo e posizione
    tot = int(x.punti.sum()); scelti = np.sort(np.random.default_rng(70).choice(tot, 20, replace=False))
    inizio = np.concatenate([[0], np.cumsum(x.punti.to_numpy())]); dove = {}
    for g in scelti:
        k = int(np.searchsorted(inizio, g, side="right") - 1); dove.setdefault(x.url.iloc[k], []).append(int(g - inizio[k]))
    estratti = []
    for url, v, d, p, disp, testo in discorsi():
        if url in dove:
            pt = punti(testo)
            for i in dove[url]:
                f, a, b, s = pt[i]; w = re.findall(r"[a-z]+", f)
                estratti.append({"url": url, "nome": w[a], "verso": w[b], "punto": s, "frase": " ".join(f.split())})
    (D / "punti_estratti.json").write_text(json.dumps(sorted(estratti, key=lambda e: e["url"]), indent=1), encoding="utf-8")
    print("punti totali:", tot, "| estratti:", len(estratti))
