"""5. Prestito con dati pubblici e gratuiti: corti aperti (FINRA, due volte al mese), mancate consegne (SEC) ed elenco delle consegne mancate a lungo (Nasdaq) attorno all'entrata di ogni evento.
Sola lettura, solo date fino al 31/12/2024. La copia di lavoro sta nel blocco note della sessione (primo argomento)."""
import io, json, sys, time, zipfile
from pathlib import Path
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd, requests
import motore as M

Q = Path(sys.argv[1]); Q.mkdir(exist_ok=True)
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
e, B, A, f, S = M.prepara()
r, info, ops = M.conto(f, S)
f["aperta"] = f.cik.isin(ops.cik)
sim = set(f.sim)


def prendi(nome, url, leggi, pausa):
    p = Q / nome
    if p.exists():
        return json.loads(p.read_text())
    time.sleep(pausa)
    x = requests.get(url, headers=UA, timeout=90)
    out = leggi(x.content) if x.status_code == 200 else dict(errore=x.status_code)
    p.write_text(json.dumps(out)); return out


def finra(b):
    t = pd.read_csv(io.BytesIO(b), sep="|", dtype=str, keep_default_na=False, encoding="latin-1")
    t = t[t.symbolCode.isin(sim)]
    return {x.symbolCode: [x.currentShortPositionQuantity, x.averageDailyVolumeQuantity, x.daysToCoverQuantity, x.issueName, x.marketClassCode] for x in t.itertuples()}


def sec(b):
    z = zipfile.ZipFile(io.BytesIO(b)); t = z.read(z.namelist()[0]).decode("latin-1").splitlines()
    R = {}
    for y in t[1:]:
        k = y.split("|")
        if len(k) >= 5 and k[2] in sim and k[3].isdigit():
            R.setdefault(k[2], []).append([k[0], int(k[3])])
    return R


def nasdaq(b):
    return [y.split("|")[0] for y in b.decode("latin-1").splitlines()[1:] if "|Y|" in y]


def regolamento(d):
    """prima data di rilevazione dei corti (metà e fine mese) da quel giorno in poi"""
    k = M.K[M.K >= d]
    cand = []
    for m in pd.period_range(d, periods=2, freq="M"):
        meta = M.K[(M.K <= pd.Timestamp(m.year, m.month, 15)) & (M.K >= pd.Timestamp(m.year, m.month, 1))]
        fine = M.K[(M.K.year == m.year) & (M.K.month == m.month)]
        cand += ([meta[-1]] if len(meta) else []) + ([fine[-1]] if len(fine) else [])
    cand = [c for c in cand if c >= d]
    return min(cand) if cand else None


R = []
for x in f.itertuples():
    d = M.K[x.i]; q = dict(sim=x.sim, anno=d.year, aperta=x.aperta, prezzo=x.prezzo)
    g = regolamento(d)
    if g is not None:
        j = prendi(f"finra_{g:%Y%m%d}.json", f"https://cdn.finra.org/equity/otcmarket/biweekly/shrt{g:%Y%m%d}.csv", finra, 1.0)
        q["finra"] = "errore" not in j
        if x.sim in j:
            q.update(corti=float(j[x.sim][0]), adv=float(j[x.sim][1] or 0))
    # mancate consegne: dalle 5 sedute prima dell'entrata alle 20 dopo
    fin = M.K[max(0, x.i - 5): x.i + 21]; tot = {}; buoni = True
    for (a, m, h) in sorted({(z.year, z.month, "a" if z.day <= 15 else "b") for z in fin}):
        base = "fails-deliver-data" if (a, m) >= (2017, 7) else "frequently-requested-foia-document-fails-deliver-data"
        j = prendi(f"sec_{a}{m:02d}{h}.json", f"https://www.sec.gov/files/data/{base}/cnsfails{a}{m:02d}{h}.zip", sec, 2.2)
        if "errore" in j:
            buoni = False; continue
        for gg, n in j.get(x.sim, []):
            tot[pd.Timestamp(gg)] = n
    q["ftd_ok"] = buoni
    s = pd.Series(tot, dtype=float).reindex(fin).fillna(0); vol = B[x.cik].v_raw.reindex(fin).fillna(0)
    q.update(ftd_max=float(s.max()), ftd_max_su_volume=float(s.max() / max(vol.median(), 1)), ftd_giorni_oltre_10mila=int((s >= 10000).sum()))
    lung = 0; cor = 0
    for v in s >= 10000:
        cor = cor + 1 if v else 0; lung = max(lung, cor)
    q["ftd_di_fila"] = lung
    g4 = M.K[x.i - 1]
    j = prendi(f"nq_{g4:%Y%m%d}.json", f"https://www.nasdaqtrader.com/dynamic/symdir/regsho/nasdaqth{g4:%Y%m%d}.txt", nasdaq, 1.0)
    q["elenco_nasdaq"] = x.sim in j if isinstance(j, list) else None
    R.append(q)
t = pd.DataFrame(R)
t.to_json(Q / "prestito.json", orient="records")
print("rilevazione FINRA trovata per il giorno", int(t.finra.fillna(False).sum()), "eventi; titolo presente", int(t.corti.notna().sum()), "| file SEC completi", int(t.ftd_ok.sum()))
for nome, z in (("tutti i 210", t), ("91 operazioni aperte", t[t.aperta])):
    w = z[z.corti.notna()]
    print(nome, "| corti aperti alla prima rilevazione: mediana", w.corti.median(), "quartili", w.corti.quantile([.1, .25, .75]).tolist(), "| sotto 50.000 azioni", int((w.corti < 5e4).sum()), "su", len(w))
    print("    mancate consegne almeno 10.000 azioni per 5 regolamenti di fila (26 sedute attorno):", int((z.ftd_di_fila >= 5).sum()), "su", len(z), "| massimo oltre il 10% del volume mediano:", int((z.ftd_max_su_volume > .1).sum()),
          "| nell'elenco Nasdaq delle consegne mancate alla decisione:", int(z.elenco_nasdaq.fillna(False).sum()), "su", int(z.elenco_nasdaq.notna().sum()))
    print("    per anno, quota con 5 di fila:", z.groupby("anno").ftd_di_fila.apply(lambda q: f"{int((q >= 5).sum())}/{len(q)}").to_dict())
