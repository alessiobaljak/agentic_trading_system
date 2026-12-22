"""Confronta ogni copia di GEX con il file di oggi (20/12, lo stesso della prova 116): la storia e' stata riscritta?
La data di una copia e' la sua ultima riga (il file non puo' essere stato preso prima)."""
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
COPIE = QUI / "dati" / "copie"


def leggi(f):
    d = pd.read_csv(f, sep=None, engine="python")
    d.columns = [str(c).strip().lower() for c in d.columns]
    data = next((c for c in d.columns if c in ("date", "data", "datetime", "time", "")), d.columns[0])
    gex = next((c for c in d.columns if "gex" in c), None)
    if gex is None:
        return None
    px = next((c for c in d.columns if "price" in c or c in ("close", "spx", "sp500")), None)
    dix = next((c for c in d.columns if c.startswith("dix")), None)
    out = pd.DataFrame({"gex": pd.to_numeric(d[gex], errors="coerce")})
    out["price"] = pd.to_numeric(d[px], errors="coerce") if px else np.nan
    out["dix"] = pd.to_numeric(d[dix], errors="coerce") if dix else np.nan
    testo = d[data].astype(str)
    formato = "%Y%m%d" if testo.str.fullmatch(r"\d{8}").all() else "mixed"
    out.index = pd.to_datetime(testo, errors="coerce", format=formato).dt.normalize()
    out = out[out.index.notna() & out.gex.notna()]
    return out[~out.index.duplicated(keep="last")].sort_index()


def bassa(g, q=0.20):
    s = g.shift(1)
    soglia = s.rolling(252, min_periods=252).quantile(q)
    return (s < soglia)[soglia.notna()]


def confronta(c, o):
    j = c.join(o, rsuffix="_o", how="inner")
    rel = (j.gex - j.gex_o).abs() / j.gex_o.abs().clip(lower=1e8)
    r = {"comuni": len(j), "gex_diversi_oltre_1e-6": int((rel > 1e-6).sum()), "gex_oltre_1%": int((rel > 0.01).sum()),
         "gex_oltre_10%": int((rel > 0.10).sum()), "segno_diverso": int((np.sign(j.gex) != np.sign(j.gex_o)).sum()),
         "scarto_mediano": float(rel.median()) if len(j) else None,
         "correlazione": float(j.gex.corr(j.gex_o)) if len(j) > 2 else None,
         "rapporto_mediano": float((j.gex / j.gex_o.replace(0, np.nan)).median()) if len(j) else None,
         "prezzo_oltre_0.1%": int(((j.price / j.price_o - 1).abs() > 0.001).sum()),
         "dix_oltre_0.005": int(((j.dix - j.dix_o).abs() > 0.005).sum()),
         "giorni_solo_nella_copia": int(len(c.index.difference(o.index))),
         "giorni_mancanti_nella_copia": int(len(o[c.index.min():c.index.max()].index.difference(c.index)))}
    a, b = bassa(c.gex), bassa(o.gex.reindex(c.index).dropna())
    i = a.index.intersection(b.index)
    i = i[i <= "2024-12-31"]
    r["segnale_V1_giorni"] = len(i)
    r["segnale_V1_diversi"] = int((a[i] != b[i]).sum())
    r["segnale_V1_bassi_oggi"] = int(b[i].sum())
    return r


oggi = leggi(QUI.parent / "prova_116" / "dati" / "DIX_raw.csv")
indice = json.loads((COPIE / "indice.json").read_text())
righe, visti = [], {}
for v in indice:
    f = COPIE / v["file"]
    try:
        c = leggi(f)
    except Exception as e:
        righe.append({**v, "errore": str(e)[:80]}); continue
    if c is None or not len(c):
        righe.append({**v, "errore": "senza GEX"}); continue
    h = hashlib.md5(f.read_bytes()).hexdigest()[:8]
    righe.append({"repo": v["repo"], "path": v["path"], "md5": h, "prima": str(c.index.min().date()), "ultima": str(c.index.max().date()),
                  **confronta(c, oggi)})
t = pd.DataFrame(righe).sort_values("ultima")
t.to_csv(QUI / "confronto_copie.csv", index=False)
pd.set_option("display.width", 220)
col = ["repo", "ultima", "comuni", "gex_oltre_1%", "segno_diverso", "scarto_mediano", "correlazione", "segnale_V1_diversi", "prezzo_oltre_0.1%"]
t2 = t[[c for c in col if c in t]].copy(); t2["repo"] = t2.repo.str.split("/").str[0].str[:14]
print(t2.to_string(index=False))
