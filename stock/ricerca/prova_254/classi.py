"""Prova 254: numero di azioni per le società con più classi (i loro numeri stanno solo nelle righe con segmento, che `dati/conti` non tiene).
Uno zip trimestrale SEC alla volta, in memoria. Uso: python3 -m stock.ricerca.prova_254.classi  ->  dati/p254/classi.parquet"""
import io, time, zipfile
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.scarica_conti import UA, URL, trimestri
from stock.ricerca.prova_254 import liste as l

P = l.P
TAG = set(l.TAG) | {"EarningsPerShareBasic", "NetIncomeLoss", "EntityCommonStockSharesOutstanding"}


def mancanti():
    """Società con 10-K/10-Q fra le 900 serie più scambiate di un segnale, senza un numero di azioni consolidato negli ultimi 400 giorni."""
    T, simbolo, cal = l.pannello(); M, _ = l.ciks(T, simbolo); az, soc = l.conti()
    dol = T["dollari"].rolling(63, min_periods=1).mean(); C = T["c_a"]; mesi = pd.DatetimeIndex(sorted(M.g.unique())); per = {c: x.accettato for c, x in az.groupby("cik")}; fuori = set()
    for e in l.calendario_eventi(cal):
        s = e["segnale"]; top = dol.loc[s].where(C.loc[s].notna()).nlargest(900).index; m = M[M.g == mesi[mesi <= s][-1]].set_index("k").cik
        for c in m.reindex(top).dropna():
            a = per.get(c); a = a[a < s] if a is not None else []
            if not len(a) or (s - a.iloc[-1]).days > 400: fuori.add(int(c))
    return fuori


def main():
    f = P / "classi.parquet"
    if f.exists(): return
    cik = mancanti(); print("società da cercare", len(cik), flush=True); R = []
    for t in trimestri("2016q1", "2024q4"):
        for k in range(4):
            r = requests.get(URL.format(t), headers=UA, timeout=300)
            if r.ok: break
            time.sleep(5 * (k + 1))
        r.raise_for_status(); z = zipfile.ZipFile(io.BytesIO(r.content))
        s = pd.read_csv(z.open("sub.txt"), sep="\t", dtype=str, keep_default_na=False, usecols=["adsh", "cik", "form", "accepted"], quoting=3, encoding="utf-8", encoding_errors="replace")
        s = s[s.cik.astype("int64").isin(cik) & s.form.str.match(r"10-[KQ]")]; si = set(s.adsh); righe = []
        with z.open("num.txt") as h:
            nomi = h.readline().decode().rstrip("\r\n").split("\t"); i = [nomi.index(c) for c in ("adsh", "tag", "ddate", "qtrs", "segments", "coreg", "value")]
            for riga in h:
                x = riga.decode("utf-8", "replace").split("\t", len(nomi) - 1)
                if x[0] in si and x[1] in TAG: righe.append([x[j] for j in i])
        n = pd.DataFrame(righe, columns=["adsh", "tag", "ddate", "qtrs", "segments", "coreg", "value"]).merge(s, on="adsh"); R.append(n[n.accepted < "2025-01-01"])
        print(t, len(n), flush=True); time.sleep(2)
    d = pd.concat(R); d["value"] = pd.to_numeric(d.value, errors="coerce"); d["qtrs"] = pd.to_numeric(d.qtrs, errors="coerce"); d["cik"] = d.cik.astype("int64"); d.dropna(subset=["value"]).to_parquet(f)


if __name__ == "__main__": main()
