"""Controllo dei dati prima di ogni rendimento di variante (REGOLE.md). Scrive risultati/controllo_dati.md. Lancio: python3 -m stock.ricerca.prova_031.controllo_dati"""
import json
import numpy as np, pandas as pd
from pathlib import Path
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_018 import fabbrica as fb

RIS = Path(__file__).parent / "risultati"
DATI = Path(__file__).resolve().parents[1] / "dati"

def pannello_nuovo(pann, rango):
    storia = pd.DataFrame(pann.C).notna().cumsum().shift(1).fillna(0).to_numpy() >= fb.MIN_STORIA
    return rango >= 0, (rango >= 0) & storia, (rango >= 0) & (rango < 100)

def media_pesi_uguali(pann, mask):
    r = pann.r()
    x = np.where(mask & np.isfinite(r), r, np.nan)
    x = np.where(np.abs(x) > 1.0, np.nan, x)       # i salti sopra 100% fuori (errori di dati), come la sensibilita' della 18
    return pd.Series(np.nanmean(x, axis=1), index=pann.date)

if __name__ == "__main__":
    z = np.load(RIS / "universo.npz", allow_pickle=True)
    rango, valore = z["rango"], z["valore"]
    pann = fb.Pannello.da_dati()
    assert list(z["simboli"]) == list(pann.simboli)
    nuovo_grezzo, nuovo, top = pannello_nuovo(pann, rango)
    conti = pd.read_csv(RIS / "conti_universo.csv")
    out = ["# Controllo dei dati della prova 31 (prima di ogni rendimento di variante; con le correzioni di REGOLE.md)\n"]
    info = json.loads((RIS / "fatti_scartati.json").read_text())
    out.append(f"Fatti scartati dal filtro del rapporto (oltre 5 volte dalla mediana degli ultimi 3, senza frazionamento): {info['fatti_scartati_rapporto']}; "
               f"scartati per valore oltre 3.500 miliardi (conto per mese-simbolo): {int(conti.scartati_per_valore.sum())}. "
               f"Simboli con più scarti: {', '.join(f'{a} {b}' for a, b in info['elenco'][:15])}.")
    # (1) prime 20 alle tre date
    sc = json.loads((DATI / "p22_sec/simboli_cik.json").read_text())
    for mese in ("2016-02", "2020-01", "2024-01"):
        i = int(np.flatnonzero(pann.date.to_period("M").astype(str) == mese)[0])
        o = np.argsort(np.where(rango[i] >= 0, rango[i], 10**9))[:20]
        out.append(f"\n## Prime 20 per valore di borsa, {mese} (primo giorno {pann.date[i].date()}); in classifica {int((rango[i] >= 0).sum())}\n")
        out.append("rango | simbolo | valore (miliardi $)\n--- | --- | ---")
        for k, j in enumerate(o):
            if rango[i, j] >= 0:
                out.append(f"{k + 1} | {pann.simboli[j]} | {valore[i, j] / 1e9:.0f}")
    out.append("\nNota: 2016-01 non si calcola (nessun prezzo prima del 4 gennaio 2016), si guarda 2016-02. Mancano per costruzione i titoli senza il "
               "fatto delle azioni (per esempio GOOGL e META, con più classi) e quelli senza CIK.")
    # (2) esclusioni per motivo
    mot = ["senza_prezzo", "prezzo_sotto_5", "senza_cik", "senza_fatto", "fatto_vecchio", "senza_fattore_frazionamento"]
    c = conti.assign(anno=conti.mese.str[:4]).groupby("anno")[mot + ["con_valore", "in_classifica"]].mean().round(0).astype(int)
    out.append("\n## Esclusioni per motivo (media mensile per anno, su 1.472 simboli del bacino; il motivo è il primo che scatta nell'ordine della tabella)\n")
    out.append("```\n" + c.to_string() + "\n```")
    sotto = conti[conti.in_classifica < 500][["mese", "in_classifica"]]
    out.append(f"\nMesi con meno di 500 in classifica: {len(sotto)} su {len(conti)} ({', '.join(sotto.mese + ':' + sotto.in_classifica.astype(str))}); "
               f"con meno di 400: {int((conti.in_classifica < 400).sum())} su {len(conti)} ({(conti.in_classifica < 400).mean():.1%}; soglia di arresto 20%).")
    # senza CIK per anno
    V = pann.V
    senza = np.array([s not in sc for s in pann.simboli])
    out.append("\n## Società del bacino senza CIK, per anno\n")
    out.append("anno | simboli senza CIK (su 1.472) | quota degli scambi in dollari del bacino | quota degli scambi dei titoli ammessi nel vecchio universo\n--- | --- | --- | ---")
    anni = pann.date.year
    for a in sorted(set(anni)):
        m = anni == a
        tot = np.nansum(V[m]); s_ = np.nansum(V[m][:, senza])
        vv = np.where(pann.ammessi[m], V[m], np.nan)
        out.append(f"{a} | {int(senza.sum())} | {s_ / tot:.1%} | {np.nansum(vv[:, senza]) / np.nansum(vv):.1%}")
    # bacino: quante delle nuove 500 non erano fra le 500 per scambi
    # il vecchio universo senza il filtro dei 63 giorni: ricostruito dal pannello (ammessi = universo & storia): per il confronto uso 'ammessi'
    mese = pann.date.to_period("M")
    fuori = []
    for m in mese.unique():
        i = int(np.flatnonzero(mese == m)[0])
        n = int((rango[i] >= 0).sum())
        if n == 0:
            continue
        fuori.append((str(m), n, int(((rango[i] >= 0) & ~pann.ammessi[i]).sum())))
    f = pd.DataFrame(fuori, columns=["mese", "nuove", "non_nelle_500_per_scambi"])
    f["quota"] = f.non_nelle_500_per_scambi / f.nuove
    f.to_csv(RIS / "limite_bacino.csv", index=False)
    out.append(f"\n## Limite del bacino: delle 500 per valore, quante non sono fra le 500 per scambi del vecchio universo (pannello vecchio, con 63 giorni di storia)\n")
    out.append(f"media {f.quota.mean():.1%}, minimo {f.quota.min():.1%}, massimo {f.quota.max():.1%} (mesi dal 2016-03). Per anno: " +
               ", ".join(f"{a}: {g.quota.mean():.0%}" for a, g in f.assign(a=f.mese.str[:4]).groupby("a")))
    # salti residui del valore di borsa mese su mese (dopo il filtro)
    mm_ = pann.date.to_period("M"); ix = [int(np.flatnonzero(mm_ == m)[0]) for m in mm_.unique()]
    V_ = valore[ix]; rg_ = rango[ix]
    rap = V_[1:] / V_[:-1]
    salti = np.isfinite(rap) & ((rap > 15) | (rap < 1 / 15))
    senza_az = int((~np.isfinite(V_[:, np.array([s in sc for s in pann.simboli])])).all(axis=0).sum())
    out.append(f"\n## Dopo il filtro: valore massimo {np.nanmax(V_) / 1e9:.0f} miliardi; salti oltre 15 volte mese su mese: {int(salti.sum())} (di cui in classifica {int((salti & (rg_[1:] >= 0)).sum())}); "
               f"titoli con CIK che non hanno mai un valore di borsa: {senza_az}; senza fatto per mese (media 2017-2024, fra i titoli quotati): "
               f"{conti[conti.mese >= '2017-01'].senza_fatto.mean():.0f}; senza CIK (media): {conti[conti.mese >= '2017-01'].senza_cik.mean():.0f}.")
    # (3) correlazioni
    nv, vc = media_pesi_uguali(pann, nuovo), media_pesi_uguali(pann, pann.ammessi)
    try:
        rsp = dc.barre_alpaca("RSP", "1Day", "2016-01-01", "2024-12-31")
        rsp.index = rsp.index.tz_localize(None).normalize()
        rsp = rsp["Close"].reindex(pann.date).pct_change()
        rsp_ok = True
    except Exception as e:
        rsp, rsp_ok = pd.Series(np.nan, index=pann.date), False
        out.append(f"\nRSP non scaricabile: {str(e)[:150]}")
    d = pd.DataFrame({"nuovo": nv, "vecchio": vc, "RSP": rsp}).dropna(subset=["nuovo", "vecchio"])
    d.to_csv(RIS / "medie_universo_rsp.csv")
    out.append("\n## Media a pesi uguali (rendimenti aggiustati del pannello), per anno: rendimento composto e correlazione giornaliera\n")
    out.append("anno | nuovo | vecchio | RSP | corr nuovo-RSP | corr vecchio-RSP | corr nuovo-vecchio\n--- | --- | --- | --- | --- | --- | ---")
    for a, g in d.groupby(d.index.year):
        comp = lambda s: (1 + s.dropna()).prod() - 1
        gg = g.dropna()
        cr = (lambda x, y: f"{x.corr(y):.2f}") 
        out.append(f"{a} | {comp(g.nuovo):.1%} | {comp(g.vecchio):.1%} | {comp(g.RSP):.1%} | {cr(gg.nuovo, gg.RSP) if rsp_ok else '-'} | "
                   f"{cr(gg.vecchio, gg.RSP) if rsp_ok else '-'} | {cr(gg.nuovo, gg.vecchio)}")
    (RIS / "controllo_dati.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out)[:200]); print("RSP scaricato:", rsp_ok, "| scritto risultati/controllo_dati.md")
