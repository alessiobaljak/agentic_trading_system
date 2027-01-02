"""Prova 079: le regole di `forex/ricerca/prova_079/REGOLE.md`, con le letture di `forex/ricerca/prova_079/AMBIGUITA.md`. Una coppia alla volta in memoria.

  python3 -m forex.ricerca.prova_079.controllo_mano     prima: tre operazioni a mano
  python3 -m forex.ricerca.prova_079.prova              poi il calcolo intero
"""
from __future__ import annotations
import json, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame, spese
from forex.ricerca.prova_079 import dati_merci

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_079")
NY, LONDRA, FRANCOFORTE = "America/New_York", "Europe/London", "Europe/Berlin"
GRUPPO = {"AUDUSD": "AUD", "NZDUSD": "NZD", "USDCAD": "CAD", "USDNOK": "NOK", "USDZAR": "ZAR", "USDMXN": "MXN"}
INCROCI = {"AUDCAD": ("AUD", "CAD"), "AUDNZD": ("AUD", "NZD"), "NZDCAD": ("NZD", "CAD")}
FUSI = {"FED": NY, "BCE": FRANCOFORTE, "BOE": LONDRA, "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney", "SNB": "Europe/Zurich",
        "NORGES": "Europe/Oslo", "RIKSBANK": "Europe/Stockholm"}
CONTO = 10_000.0
MESI = pd.date_range("2016-01-01", "2024-12-01", freq="MS")
UN_MINUTO = pd.Timedelta(minutes=1)
FINE = pd.Timestamp("2024-12-31")


def utc(giorno, ora: str, fuso: str) -> pd.Timestamp:
    return pd.Timestamp(f"{pd.Timestamp(giorno).date()} {ora}").tz_localize(fuso).tz_convert("UTC").tz_localize(None)


def quinto(mese) -> pd.Timestamp:
    return pd.bdate_range(mese, periods=5)[-1]


def giorno_scambio(t) -> pd.Timestamp:
    return (pd.Timestamp(t).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()


def _riunioni() -> pd.DatetimeIndex:
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    return pd.DatetimeIndex(sorted(utc(r.data, r.ora_locale, FUSI[r.banca]) for r in b.itertuples()))


def forte(t: pd.Timestamp, riunioni=None) -> bool:
    riunioni = _riunioni() if riunioni is None else riunioni
    g = t.normalize()
    orari = [utc(g, x, NY) for x in ("08:30", "10:00", "14:00")]
    orari += [utc(g, "07:00" if g.year >= 2020 else "09:30", LONDRA), utc(g, "12:00", LONDRA),
              utc(g, "13:45" if g < pd.Timestamp("2022-07-01") else "14:15", FRANCOFORTE)]
    cinque = pd.Timedelta(minutes=5)
    return any(abs(t - x) <= cinque for x in orari) or bool((np.abs(riunioni - t) <= cinque).any())


def _minuti(coppia: str) -> pd.DataFrame:
    d = dati.minuti(coppia); d.index = d.index.as_unit("ns"); return d


def esecuzioni(coppia: str) -> dict:
    """Per ogni mese: dove si chiuderebbe e dove si aprirebbe (istante, prezzo di vendita). L'ultima riga è la chiusura del 31 dicembre 2024."""
    d = _minuti(coppia); i = d.index; o = d["o"].to_numpy(); c = d["c"].to_numpy(); chiudi, apri = [], []
    for g in [quinto(m) for m in MESI] + [FINE]:
        t = utc(g, "11:00", NY); k = i.searchsorted(t)
        chiudi.append((i[k], float(o[k])) if k < len(i) else (i[-1] + UN_MINUTO, float(c[-1])))
    for m in MESI:
        g = quinto(m)
        while True:
            t = utc(g, "11:00", NY); k = i.searchsorted(t)
            if k >= len(i) or g > FINE: apri.append(None); break
            if i[k] - t <= pd.Timedelta(minutes=5): apri.append((i[k], float(o[k]))); break
            g = g + pd.offsets.BDay(1)
    return {"chiudi": chiudi, "apri": apri}


def prezzi_a(coppia: str, istanti: list) -> pd.Series:
    """Il prezzo di vendita a ogni istante: l'apertura del minuto se c'è, altrimenti l'ultima chiusura prima."""
    d = _minuti(coppia); i = d.index; o = d["o"].to_numpy(); c = d["c"].to_numpy(); t = pd.DatetimeIndex(istanti).as_unit("ns")
    k = i.searchsorted(t); esatto = (k < len(i)) & (i[np.minimum(k, len(i) - 1)] == t)
    return pd.Series(np.where(esatto, o[np.minimum(k, len(i) - 1)], c[np.maximum(k - 1, 0)]).astype(float), index=t)


class Mercato:
    def __init__(self, coppie: list):
        self.cal = dati.calendario(); self.sera = pd.DatetimeIndex([utc(g, "17:00", NY) for g in self.cal]).as_unit("ns")
        self.fill = {c: esecuzioni(c) for c in coppie}
        tutti = set(self.sera)
        for f in self.fill.values():
            tutti |= {x[0] for x in f["chiudi"]} | {x[0] for x in f["apri"] if x is not None}
        self.istanti = pd.DatetimeIndex(sorted(tutti)).as_unit("ns")
        self.p = {c: prezzi_a(c, self.istanti) for c in coppie}
        self.riunioni = _riunioni()
        self._notte, self._spesa = {}, {}

    def cambio(self, coppia: str, t) -> float:
        """Dollari per un'unità della seconda valuta."""
        s = coppia[3:]
        if s == "USD": return 1.0
        if s + "USD" in self.p: return float(self.p[s + "USD"][t])
        return 1 / float(self.p["USD" + s][t])

    def cambi_sera(self, coppia: str) -> np.ndarray:
        s = coppia[3:]
        if s == "USD": return np.ones(len(self.cal))
        if s + "USD" in self.p: return self.p[s + "USD"].reindex(self.sera).to_numpy()
        return 1 / self.p["USD" + s].reindex(self.sera).to_numpy()

    def notti(self, coppia: str, lato: int) -> tuple:
        """(totale, margine) per ogni giorno del calendario, in frazione del valore."""
        k = (coppia, lato)
        if k not in self._notte:
            tot = spese.notte(coppia, self.cal, lato)
            m = max(spese.MARGINE.get(coppia[:3], spese.MARGINE_BASE), spese.MARGINE.get(coppia[3:], spese.MARGINE_BASE))
            molt = np.where(self.cal.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
            self._notte[k] = (tot, -m / 360 * molt)
        return self._notte[k]

    def spesa(self, coppia: str, t) -> tuple:
        """(differenza, scarto) di un ordine all'istante t."""
        k = (coppia, t)
        if k not in self._spesa:
            f = forte(t, self.riunioni)
            self._spesa[k] = (float(spese.differenza(coppia, [t], [f])[0]), spese.scarto(coppia) * (3 if f else 1), f)
        return self._spesa[k]


def obiettivi(versione: str, coppie: list, z: pd.DataFrame, paura: pd.Series) -> pd.DataFrame:
    """Il lato voluto (+1 comprata, -1 venduta, 0 niente) per ogni mese di entrata e coppia."""
    out = {}
    if versione == "B":
        ordine = z.rank(axis=1, method="first"); verso = pd.DataFrame(np.where(ordine > 3, 1, -1), index=z.index, columns=z.columns)
    else:
        verso = np.sign(z)
    for c in coppie:
        if c in GRUPPO: s = verso[GRUPPO[c]] * (1 if c.endswith("USD") else -1)
        else: s = np.sign(z[INCROCI[c][0]] - z[INCROCI[c][1]])
        if versione == "C": s = s.where(paura.reindex(z.index).to_numpy(), 0)
        out[c] = s.astype(int).to_numpy()
    return pd.DataFrame(out, index=MESI)


def simula(m: Mercato, voluti: pd.DataFrame, quota: float, molt_diff=1.0, molt_scarto=1.0, molt_margine=1.0, molt_tassi=1.0) -> dict:
    coppie = list(voluti.columns); eventi = []
    for c in coppie:
        lato, aperta = 0, None
        for k in range(len(MESI) + 1):
            nuovo = int(voluti[c].iloc[k]) if k < len(MESI) else 0
            if k < len(MESI) and m.fill[c]["apri"][k] is None: nuovo = 0
            if nuovo == lato: continue
            if lato:
                t, p = m.fill[c]["chiudi"][k]; aperta["tu"], aperta["pu"] = t, p; eventi.append((t, 0, coppie.index(c), aperta))
            if nuovo:
                t, p = m.fill[c]["apri"][k]; aperta = {"c": c, "lato": nuovo, "te": t, "pe": p, "mese": k}; eventi.append((t, 1, coppie.index(c), aperta))
            lato = nuovo
    eventi.sort(key=lambda e: e[:3])
    cassa, aperte, chiuse = CONTO, [], []
    serali = {c: m.p[c].reindex(m.sera).to_numpy() for c in coppie}; cambi = {c: m.cambi_sera(c) for c in coppie}
    giorni_di = m.cal

    def interessi(q, fino) -> float:
        a, b = giorni_di.searchsorted(q["g0"]), giorni_di.searchsorted(fino)
        return float(q["int"][a:b].sum())

    def segna(q, t) -> float:
        p = float(m.p[q["c"]][t]); return q["V"] * float(dati.guadagno(q["c"], q["ee"], p, q["lato"], q["ce"], m.cambio(q["c"], t)))

    n = 0
    while n < len(eventi):
        t = eventi[n][0]; gruppo = []
        while n < len(eventi) and eventi[n][0] == t: gruppo.append(eventi[n]); n += 1
        for _, tipo, _, q in gruppo:
            if tipo: continue
            d, s, f = m.spesa(q["c"], t); d, s = d * molt_diff, s * molt_scarto; L = q["lato"]; cu = m.cambio(q["c"], t)
            q["xx"] = q["pu"] * (1 + d) * (1 + s) if L < 0 else q["pu"] * (1 - s)          # prezzo di uscita con le spese
            q["xs"] = q["pu"] * (1 + d) if L < 0 else q["pu"]                               # solo la differenza, senza scarto
            q["cu"] = cu; q["g1"] = giorno_scambio(t); q["forte_u"] = f
            q["netto"] = q["V"] * float(dati.guadagno(q["c"], q["ee"], q["xx"], L, q["ce"], cu))
            cassa += q["netto"] + interessi(q, q["g1"]); aperte.remove(q); chiuse.append(q)
        aperture = [q for _, tipo, _, q in gruppo if tipo]
        if not aperture: continue
        oggi = giorno_scambio(t)
        valore = cassa + sum(segna(q, t) + interessi(q, oggi) for q in aperte)
        for q in aperture:
            d, s, f = m.spesa(q["c"], t); d, s = d * molt_diff, s * molt_scarto; L = q["lato"]
            q["ee"] = q["pe"] * (1 + d) * (1 + s) if L > 0 else q["pe"] * (1 - s)
            q["es"] = q["pe"] * (1 + d) if L > 0 else q["pe"]
            q["ce"] = m.cambio(q["c"], t); q["V"] = quota * valore; q["g0"] = oggi; q["forte_e"] = f
            tot, marg = m.notti(q["c"], L)
            diff = (tot - marg) * molt_tassi; marg = marg * molt_margine
            corrente = (serali[q["c"]] / q["pe"]) * (cambi[q["c"]] / q["ce"])             # valore della sera diviso il valore di apertura
            q["int_diff"] = q["V"] * diff * corrente; q["int_marg"] = q["V"] * marg * corrente
            q["int"] = q["int_diff"] + q["int_marg"]; aperte.append(q)
    assert not aperte
    # conto giorno per giorno, per coppia e per voce
    N = len(m.cal); voci = ("prezzo", "differenza", "scarto", "incassati", "pagati", "margine")
    cum = {c: {v: np.zeros(N) for v in voci} for c in coppie}; valore_aperto = np.zeros(N)
    for q in chiuse:
        c, L = q["c"], q["lato"]; a, b = m.cal.searchsorted(q["g0"]), m.cal.searchsorted(q["g1"])     # aperta nei giorni a..b-1, chiusa da b
        segn = serali[c][a:b]; ca = cambi[c][a:b]
        def g(e, x, cu): return q["V"] * dati.guadagno(c, e, x, L, q["ce"], cu)
        lordo, senza, netto = g(q["pe"], segn, ca), g(q["es"], segn, ca), g(q["ee"], segn, ca)
        fl, fs, fn = g(q["pe"], q["pu"], q["cu"]), g(q["es"], q["xs"], q["cu"]), g(q["ee"], q["xx"], q["cu"])
        x = cum[c]
        for nome, dentro, dopo in (("prezzo", lordo, fl), ("differenza", senza - lordo, fs - fl), ("scarto", netto - senza, fn - fs)):
            x[nome][a:b] += dentro; x[nome][b:] += dopo
        inc = np.where(q["int_diff"][a:b] > 0, q["int_diff"][a:b], 0.0); pag = q["int_diff"][a:b] - inc
        for nome, v in (("incassati", inc), ("pagati", pag), ("margine", q["int_marg"][a:b])):
            x[nome][a:b] += np.cumsum(v); x[nome][b:] += v.sum()
        valore_aperto[a:b] += q["V"] * (segn / q["pe"]) * (ca / q["ce"])
        q["incassati"] = float(inc.sum() / q["V"]); q["pagati"] = float(pag.sum() / q["V"]); q["margine"] = float(q["int_marg"][a:b].sum() / q["V"])
        q["lordo"] = float(fl / q["V"]); q["spesa_diff"] = float((fs - fl) / q["V"]); q["spesa_scarto"] = float((fn - fs) / q["V"])
        q["tot"] = q["lordo"] + q["spesa_diff"] + q["spesa_scarto"] + q["incassati"] + q["pagati"] + q["margine"]
    E = CONTO + sum(cum[c][v] for c in coppie for v in voci); prima = np.concatenate([[CONTO], E[:-1]])
    serie = pd.Series(E / prima - 1, index=m.cal)
    parti = {c: {v: pd.Series(np.diff(np.concatenate([[0.0], cum[c][v]])) / prima, index=m.cal) for v in voci} for c in coppie}
    assert abs(E[-1] - cassa) < 1e-6, (E[-1], cassa)
    return {"serie": serie, "parti": parti, "ops": chiuse, "E": pd.Series(E, index=m.cal), "leva": float((valore_aperto / E).max()),
            "dollari": {c: float(sum(cum[c][v][-1] for v in voci)) for c in coppie}}


def dentro_il_giorno(m: Mercato, r: dict) -> tuple:
    """La perdita peggiore dentro il giorno, minuto per minuto, contro il conto delle 17:00 del giorno prima."""
    coppie = sorted({q["c"] for q in r["ops"]}); griglia = None
    for c in coppie:
        i = _minuti(c).index; griglia = i if griglia is None else griglia.union(i)
    conto = np.full(len(griglia), CONTO)
    g = (griglia.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    notte_k = m.cal.searchsorted(g)                                  # quante sere del calendario sono già passate
    for c in coppie:
        prezzo = _minuti(c)["c"].reindex(griglia).ffill().bfill().to_numpy(float)
        cambio = np.ones(len(griglia)) if c.endswith("USD") else 1 / prezzo
        for q in (q for q in r["ops"] if q["c"] == c):
            a, b = griglia.searchsorted(q["te"]), griglia.searchsorted(q["tu"])
            conto[a:b] += q["V"] * dati.guadagno(c, q["ee"], prezzo[a:b], q["lato"], q["ce"], cambio[a:b])
            conto[b:] += q["netto"]
            ini = m.cal.searchsorted(q["g0"]); cumulo = np.concatenate([[0.0], np.cumsum(q["int"][ini:m.cal.searchsorted(q["g1"])])])
            conto[a:] += cumulo[np.clip(notte_k[a:] - ini, 0, len(cumulo) - 1)]
    minimo = pd.Series(conto, index=g).groupby(level=0).min()
    minimo = minimo.reindex(m.cal).dropna()
    rapporto = minimo / r["E"].shift(1).fillna(CONTO).reindex(minimo.index) - 1
    return float(rapporto.min()), str(rapporto.idxmin().date())


def riassunto(nome: str, r: dict, sharpe_versioni: list) -> dict:
    s = r["serie"]; e = esame.esame(s, sharpe_versioni)
    voci = {v: sum(r["parti"][c][v] for c in r["parti"]) for v in ("prezzo", "differenza", "scarto", "incassati", "pagati", "margine")}
    anni = len(s) / 260
    return {"nome": nome, "esame": e, "operazioni": len(r["ops"]), "leva_massima": r["leva"],
            "voci_annue": {v: float(x.sum() / anni) for v, x in voci.items()},
            "voci_per_anno": {v: {int(a): float(y) for a, y in x.groupby(x.index.year).sum().items()} for v, x in voci.items()},
            "giorni_speciali": {g: float(s[g]) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
            "dollari_per_coppia": r["dollari"], "forti": int(sum(q["forte_e"] + q["forte_u"] for q in r["ops"])),
            "notti_oltre_mese": int(sum(q["tu"] - q["te"] > pd.Timedelta(days=45) for q in r["ops"]))}


def registra(nome: str, cosa: str, ris=None, errore: str = "") -> None:
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with open(f, "a", encoding="utf-8") as h:
        if nuovo: h.write("ora_utc,nome,tipo,operazioni,rendimento_annuo,discesa_max,sharpe,t_robusto,probabilita,anni_in_perdita,esame,errore\n")
        ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S")
        if ris is None: h.write(f"{ora},{nome},{cosa},,,,,,,,,\"{errore}\"\n"); return
        e = ris["esame"]
        h.write(f"{ora},{nome},{cosa},{ris['operazioni']},{e['rendimento_annuo']:.5f},{e['discesa_max']:.5f},{e['sharpe']:.4f},{e['t_robusto']:.4f},"
                f"{e['probabilita']:.4f},{' '.join(map(str, e['anni_in_perdita']))},{'passa' if e['passa'] else 'no'},\n")


def scrivi_operazioni(nome: str, r: dict) -> None:
    righe = [{"apertura_utc": q["te"], "chiusura_utc": q["tu"], "coppia": q["c"], "lato": q["lato"], "prezzo_movimento": q["lordo"], "differenza": q["spesa_diff"],
              "scarto": q["spesa_scarto"], "interessi_incassati": q["incassati"], "interessi_pagati": q["pagati"], "margine": q["margine"], "netto": q["tot"]}
             for q in sorted(r["ops"], key=lambda q: (q["te"], q["c"]))]
    pd.DataFrame(righe).to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.7f")


def main() -> None:
    z, _, _ = dati_merci.segnali(); paura = dati_merci.paura()
    assert len(z) == len(MESI) and z.notna().all().all() and len(paura) == len(MESI)
    m = Mercato(list(GRUPPO) + list(INCROCI))
    voluti = {v: obiettivi(v, list(GRUPPO), z, paura) for v in "ABC"}
    corse = {v: simula(m, voluti[v], 1 / 3) for v in "ABC"}
    sh = [esame.sharpe(corse[v]["serie"]) for v in "ABC"]
    out = {"versioni": {}, "accanto": {}}; per_coppia = []
    for v in "ABC":
        r = corse[v]; ris = riassunto(v, r, sh); ris["dentro_il_giorno"] = dentro_il_giorno(m, r)
        out["versioni"][v] = ris; registra(v, "versione", ris)
        r["serie"].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f"); scrivi_operazioni(v, r)
        for c in GRUPPO:
            ops = [q for q in r["ops"] if q["c"] == c]
            per_coppia.append({"versione": v, "modo": "nel gruppo", "coppia": c, "operazioni": len(ops), "dollari": r["dollari"][c],
                               **{k: float(x.sum() / (len(m.cal) / 260)) for k, x in r["parti"][c].items()}})
    A = corse["A"]
    pd.DataFrame({c: sum(A["parti"][c].values()) for c in GRUPPO}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
    for nome, k in (("spese_doppie", dict(molt_diff=2, molt_scarto=2)), ("spese_e_margine_doppi", dict(molt_diff=2, molt_scarto=2, molt_margine=2)),
                    ("senza_spese", dict(molt_diff=0, molt_scarto=0, molt_margine=0)), ("solo_movimento", dict(molt_diff=0, molt_scarto=0, molt_margine=0, molt_tassi=0))):
        out["accanto"][nome] = riassunto(nome, simula(m, voluti["A"], 1 / 3, **k), sh)
        registra(f"A_{nome}", "lettura accanto", out["accanto"][nome])
    sole = {c: simula(m, obiettivi("A", [c], z, paura), 1.0) for c in list(GRUPPO) + list(INCROCI)}
    shs = [esame.sharpe(r["serie"]) for r in sole.values()]
    for c, r in sole.items():
        ris = riassunto(f"A_sola_{c}", r, shs); out["accanto"][f"sola_{c}"] = ris; registra(f"A_sola_{c}", "lettura accanto", ris)
        e = ris["esame"]
        per_coppia.append({"versione": "A", "modo": "da sola", "coppia": c, "operazioni": len(r["ops"]), "dollari": r["dollari"][c], **ris["voci_annue"],
                           "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                           "probabilita": e["probabilita"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"]))})
    pd.DataFrame(per_coppia).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    (QUI / "riassunto.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    print("fatto")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:                                                             # noqa: BLE001  anche il giro fallito va nel registro
        registra("giro", "interrotto", errore=repr(e)[:200].replace('"', "'")); traceback.print_exc()
