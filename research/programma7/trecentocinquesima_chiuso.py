"""Prova 305, periodo aperto (TRECENTOCINQUESIMA.md, sezione «Il periodo chiuso, per richiesta del proprietario», commit b756697): OA-B e
OA-C dal 30 dicembre 2024 al 27 dicembre 2026. Usa le funzioni di trecentocinquesima.py senza cambiarle: qui cambiano solo i limiti di data
e le fonti (pannello_aperto, ore_aperte, funding anche dall'interfaccia pubblica per i mesi senza file). Capitale che riparte da 1.

Le ore (e il funding che resta mancante dopo l'aggiornamento del mattino) si scaricano dall'archivio di Binance con i caricatori di sempre
in research/data/p7_305_chiuso/ (cartella solo di questa prova: nessun file usato da altri cambia) e si aggiungono solo dove
`ore_aperte` non ha l'ora.

Uso (dalla radice del repo):  python3 -m research.programma7.trecentocinquesima_chiuso {sviluppo|ore|funding|calcola}
"""
from __future__ import annotations

import json
import sys
import time
import traceback
import types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.src import prove, vault

PROVA = 305
vault._deve_essere_aperto(PROVA)          # prima di tutto: senza apertura scritta non si legge niente

from research.programma5.strumenti import motore5 as m5  # noqa: E402
from research.programma6 import funding_api as fa, scarico_giorni as sg, seconda as sc, terza as te  # noqa: E402
from research.programma7 import trecentocinquesima as m  # noqa: E402
from research.programma7.duecentoventiquattresima import comp, disc, sharpe  # noqa: E402
from research.src.dati import funding_da_zip  # noqa: E402

QUI = Path(__file__).resolve().parent
RIS = m.RIS
ID = m.ID
EXTRA = QUI.parent / "data" / "p7_305_chiuso"
VAR = ("OA-B", "OA-C")
INIZIO, FINE = sc.giorno(2024, 12, 30), sc.giorno(2026, 12, 27)
DA_SIGMA = sc.giorno(2024, 11, 1)
SCALA = m.SCALA + ", periodo aperto 2024-12-30..2026-12-27"
F5 = QUI / "risultati_duecentottantaduesima_chiuso" / "giorni_F5_R_chiuso.csv.gz"
mese = lambda g: sc.data(g)[:7]


def _universo(pan: dict) -> tuple:
    """Le settimane di `pannello_settimane`, più il lunedì dell'ultima settimana se il pannello non l'ha intera (stessa `universo_lunedi`)."""
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun, U = [int(x) for x in ps["lunedi"]], list(ps["U"])
    for g in range(lun[-1] + 7, FINE + 1, 7):
        U.append(te.universo_lunedi(pan, g - int(pan["t0"]))[0])
        lun.append(g)
    return np.array(lun), np.array(U)


def _extra_ore(base: str) -> pd.DataFrame:
    file = sorted((EXTRA / base / "ore").glob("*.zip"))
    if not file:
        return pd.DataFrame()
    df = pd.concat([m5._csv_da_zip(p, m5.KLINE) for p in file], ignore_index=True)
    df["ora"] = m5._ms(df["open_time"]) // 3_600_000
    df = df.drop_duplicates("ora", keep="last").set_index("ora").sort_index()
    return df[["open", "high", "low", "close"]].astype(float)


_ORE = {}


def ore(simbolo: str) -> pd.DataFrame:
    """`vault.ore_aperte`, completata con le ore scaricate solo dove non ha l'ora; fino alle 23 del 27 dicembre 2026."""
    if simbolo not in _ORE:
        o = vault.ore_aperte(PROVA, simbolo)
        base, _, al = sc.simbolo_base(simbolo)
        x = _extra_ore(base)
        if al is not None and len(x):
            x = x[x.index < al * 24]
        if len(x):
            o = o[["open", "high", "low", "close"]].combine_first(x).sort_index() if len(o) else x
        _ORE[simbolo] = o[o.index < (FINE + 1) * 24] if len(o) else o
    return _ORE[simbolo]


def regolamenti(base: str, api: bool = False) -> tuple:
    """Archivio mensile + interfaccia pubblica (`seconda._regolamenti`) + i file scaricati per questa prova; stesso minuto: vince l'archivio."""
    arch, nuovi, _, _ = sc._regolamenti(base, True)
    parti = [arch, nuovi]
    righe = []
    for p in sorted((EXTRA / base / "funding").glob("*.zip")):
        righe += funding_da_zip(p)
    if righe:
        parti.append(pd.DataFrame(righe, columns=["ts", "ore", "tasso"])[["ts", "tasso"]])
    x, _ = fa.leggi(EXTRA / base / fa.CARTELLA)
    if len(x):
        parti.append(x)
    df = pd.concat([p for p in parti if len(p)] or [arch], ignore_index=True).astype({"ts": np.int64, "tasso": float})
    df = df[~(df["ts"] // 60_000).duplicated()]
    return (df,)


def mancanti(pan: dict, funding: bool = True) -> dict:
    """{colonna: {"ore": [giorni con ore mancanti], "funding": [giorni con prezzo e senza un regolamento]}} per le monete dell'universo."""
    lun, U = _universo(pan)
    T0, C = int(pan["t0"]), pan["close"]
    cols = np.flatnonzero(U[lun >= INIZIO].any(axis=0))
    idx = np.arange(DA_SIGMA * 24, (FINE + 1) * 24)
    out = {}
    for j in cols:
        s = pan["simboli"][j]
        o = ore(s)
        h = o["close"].reindex(idx).notna().to_numpy() if len(o) else np.zeros(len(idx), bool)
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        if dal is not None:
            h = h & (idx // 24 >= dal)
        per = pd.Series(h).groupby(idx // 24).sum()
        per.index = idx[::24] // 24
        # giorni con scambi (volume > 0): dopo la rimozione il pannello tiene candele ferme a volume zero, che non sono buchi
        vivo = np.isfinite(C[:, j]) & (np.nan_to_num(pan["quote_volume"][:, j]) > 0)
        ha = pd.Series(vivo.astype(int), index=np.arange(len(C)) + T0).reindex(per.index, fill_value=0).astype(bool)
        # i giorni che il pannello non ha ancora: la moneta viva nell'ultimo giorno del pannello si aspetta anche quelli
        ultimo = T0 + len(C) - 1
        if ultimo < FINE and ha.get(ultimo, False):
            ha.loc[ultimo + 1:FINE] = True
        ha = ha & (ha.index >= sc.giorno(2024, 11, 30))
        if dal is not None:
            ha = ha & (ha.index >= dal)
        buchi = [int(g) for g in per.index[ha & (per < 24)]]
        nf = []
        if funding:
            f = regolamenti(base)[0]
            tenuta = set(((f["ts"].to_numpy(np.int64) // 60_000 - 1) // 1440).tolist())
            nf = [int(g) for g in per.index[ha] if g >= INIZIO and int(g) not in tenuta]
        out[s] = {"base": base, "ore": buchi, "ore_mancanti": int((24 - per[ha & (per < 24)]).sum()), "funding": nf}
    return out


def _prendi_tutte(lavori: list, etichetta: str) -> None:
    def uno(a):
        try:
            return sg._scarica(a[0], a[1])[1] is not None
        except Exception:  # noqa: BLE001 - si conta e si riprende rilanciando
            return "errore"
    with ThreadPoolExecutor(max_workers=16) as ex:
        esiti = list(ex.map(uno, lavori))
    print(f"[{etichetta}] richiesti {len(lavori)}, scaricati {sum(e is True for e in esiti)}, non esistono {sum(e is False for e in esiti)}, "
          f"errori {sum(e == 'errore' for e in esiti)}", flush=True)


def _riassunto(man: dict) -> str:
    return (f"ore mancanti {sum(x['ore_mancanti'] for x in man.values())}, moneta-giorni con buchi {sum(len(x['ore']) for x in man.values())}, "
            f"moneta-giorni senza funding {sum(len(x['funding']) for x in man.values())}")


def scarico_ore() -> int:
    """Solo candele a 1 ora (l'aggiornamento del mattino scarica le giornaliere e il funding: non si toccano)."""
    t = time.time()
    pan = vault.pannello_aperto(PROVA)
    man = mancanti(pan, funding=False)
    print("prima: " + _riassunto(man))
    k = "data/futures/um/{}/klines/{s}/1h/{s}-1h-{d}.zip"
    lavori = sorted({(k.format("monthly", s=x["base"], d=mese(g)), EXTRA / x["base"] / "ore")
                     for x in man.values() for g in x["ore"] if mese(g) < "2026-12"})
    _prendi_tutte(lavori, "ore mensili")
    _ORE.clear()
    man = mancanti(pan, funding=False)
    lavori = sorted({(k.format("daily", s=x["base"], d=sc.data(g)), EXTRA / x["base"] / "ore") for x in man.values() for g in x["ore"]})
    _prendi_tutte(lavori, "ore giornaliere")
    _ORE.clear()
    print("dopo: " + _riassunto(mancanti(pan, funding=False)) + f"; {time.time() - t:.0f}s")
    return 0


def scarico_funding() -> int:
    """Dopo l'aggiornamento del mattino: solo il funding che manca ancora."""
    pan = vault.pannello_aperto(PROVA)
    man = mancanti(pan)
    print(f"pannello fino a {sc.data(int(pan['t0']) + len(pan['close']) - 1)}; prima: " + _riassunto(man))
    fm = "data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{d}.zip"
    lavori = sorted({(fm.format(s=x["base"], d=mese(g)), EXTRA / x["base"] / "funding")
                     for x in man.values() for g in x["funding"] if mese(g) < "2026-12"})
    _prendi_tutte(lavori, "funding mensile")
    man = mancanti(pan)
    dal = sc.giorno(2026, 12, 1) * 86_400_000
    fatti = vuoti = 0
    for base in sorted({x["base"] for x in man.values() if any(mese(g) == "2026-12" for g in x["funding"])}):
        try:
            righe, fino = fa.scarica_moneta(base, dal, int(time.time() * 1000))
        except fa.Bloccato as e:
            print(f"[funding api] bloccato: {e}", flush=True)
            break
        if fino is None:
            vuoti += 1
        else:
            d = EXTRA / base / fa.CARTELLA
            d.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(righe, columns=fa.COLONNE).to_csv(d / fa.nome_file(base, fino), index=False)
            fatti += 1
        time.sleep(fa.PAUSA)
    print(f"[funding api] monete chieste e salvate {fatti}, richiesta non riuscita {vuoti}")
    print("dopo: " + _riassunto(mancanti(pan)))
    return 0


def controllo_sviluppo() -> dict:
    """Lo stesso programma, senza nessuna sostituzione, rifà lo sviluppo di OA-B e OA-C: stessi eseguiti e stesso composto."""
    d = m.Dati()
    prima = json.loads((RIS / "risultati.json").read_text())["varianti"]
    out = {}
    for v in VAR:
        k, H = m.VARIANTI[v]
        ops = [m.operazione(d, t, j, L, H) for t, j, L in m.eseguiti(d, k, H)]
        c = m.conto(ops, H)
        el = pd.read_csv(RIS / f"elenco_eseguiti_{v}.csv.gz")
        df = m.tabella(d, ops)
        ora = pd.to_datetime(df["ora"] * 3600, unit="s").astype(str)
        stessi = len(el) == len(df) and bool((el["ora"].to_numpy() == ora.to_numpy()).all() and (el["moneta"].to_numpy() == df["moneta"].to_numpy()).all())
        out[v] = {"eseguiti": len(ops), "eseguiti_prova": prima[v]["eseguiti"], "stesso_elenco": stessi, "composto": c["finale"],
                  "composto_prova": prima[v]["composto"]}
        print(f"sviluppo rifatto {v}: eseguiti {len(ops)}/{prima[v]['eseguiti']} composto {100 * c['finale']:+.2f}%/{100 * prima[v]['composto']:+.2f}% "
              f"stesso elenco {stessi}", flush=True)
        assert stessi and abs(c["finale"] - prima[v]["composto"]) < 1e-6 * max(1, abs(prima[v]["composto"])), f"sviluppo non rifatto: {v}"
    return out


def limiti_aperti():
    """Sostituisce nel modulo della prova solo i limiti di data e le fonti; le funzioni restano quelle."""
    m.PRIMO, m.ULTIMO = INIZIO, FINE
    m.H0 = DA_SIGMA * 24
    m.IDX = np.arange(m.H0, (FINE + 1) * 24)
    m.N = len(m.IDX)
    m.A0, m.B0 = INIZIO * 24 - m.H0, (FINE + 1) * 24 - m.H0
    m.ANNO = pd.to_datetime(m.IDX * 3600, unit="s").year.to_numpy()
    m.ANNI = (2024, 2025, 2026)
    m.LUNEDI = np.arange(INIZIO, FINE + 1, 7)
    m.vault = types.SimpleNamespace(pannello_sviluppo=lambda: vault.pannello_aperto(PROVA), ore_sviluppo=ore, GIORNO_FINE=FINE + 1)

    def settimane(pan, log=None, indicatori_si=False):
        lun, U = _universo(pan)
        return {"lunedi": lun, "U": U}

    m.te = types.SimpleNamespace(pannello_settimane=settimane)
    m.sc = types.SimpleNamespace(simbolo_base=sc.simbolo_base, m5=sc.m5, _regolamenti=regolamenti, giorno=sc.giorno, data=sc.data)


def periodo(r: pd.Series) -> dict:
    w = (1 + r).groupby(m.ast._lunedi(r.index)).prod() - 1
    return {"composto": comp(r), "discesa_giornaliera": disc(r), "discesa_settimanale": disc(w), "sharpe_52": sharpe(w)}


def calcola() -> int:
    t_inizio = time.time()
    cm = prove._commit()
    ctrl = controllo_sviluppo()
    dev = json.loads((RIS / "risultati.json").read_text())["varianti"]
    pan = vault.pannello_aperto(PROVA)
    ultimo_pan = int(pan["t0"]) + len(pan["close"]) - 1
    man = mancanti(pan)
    limiti_aperti()
    d = m.Dati()
    uni = d.uni
    fine_min = (int(m.IDX[-1]) + 1) * 60
    attive = np.flatnonzero(uni[-1] & np.isfinite(d.C[-1]))
    copertura = {"pannello_fino_a": sc.data(ultimo_pan), "monete": len(d.nomi), "ore_moneta_in_universo": int(uni.sum()),
                 "senza_minimo": int((uni & ~np.isfinite(d.LOW)).sum()),
                 "senza_minimo_con_chiusura_precedente": int((uni & ~np.isfinite(d.LOW) & np.isfinite(d.CPREV)).sum()),
                 "moneta_giorni_con_buchi": sum(len(x["ore"]) for x in man.values()),
                 "ore_mancanti_sui_giorni_con_prezzo": sum(x["ore_mancanti"] for x in man.values()),
                 "buchi_per_moneta": {s: x["ore_mancanti"] for s, x in man.items() if x["ore_mancanti"]},
                 "giorni_con_buchi_per_moneta": {s: [sc.data(g) for g in x["ore"]][:40] for s, x in man.items() if x["ore"]},
                 "moneta_giorni_senza_funding": sum(len(x["funding"]) for x in man.values()),
                 "senza_funding_per_moneta": {s: len(x["funding"]) for s, x in man.items() if x["funding"]},
                 "monete_vive_alla_fine": int(len(attive)),
                 "monete_vive_alla_fine_senza_funding_alle_00_del_28": int(sum(fine_min not in set(d.F[j][0].tolist()) for j in attive))}
    f5 = pd.read_csv(F5).set_index("giorno")["rendimento"]
    ris = {}
    for v in VAR:
        k, H = m.VARIANTI[v]
        ops = [m.operazione(d, t, j, L, H) for t, j, L in m.eseguiti(d, k, H)]
        c = m.conto(ops, H)
        df = m.tabella(d, ops)
        r = c["giorni"]
        assert len(r) == FINE - INIZIO + 1 and r.index[-1] == FINE and not r.isna().any()
        pd.DataFrame({"giorno": r.index, "netto": r.to_numpy()}).to_csv(RIS / f"vault_giorni_{v}.csv.gz", index=False)
        out = df[["moneta", "L", "lordo", "spese", "funding", "netto", "nella_stessa_ora"]].copy()
        out.insert(0, "ora", pd.to_datetime(df["ora"] * 3600, unit="s").astype(str))
        out.to_csv(RIS / f"vault_elenco_eseguiti_{v}.csv.gz", index=False, float_format="%.10g")
        date = pd.to_datetime(r.index * 86400, unit="s")
        mesi = (1 + r).groupby(np.asarray(date.strftime("%Y-%m"))).prod() - 1
        anni = {int(a): float(x) for a, x in ((1 + r).groupby(np.maximum(date.year.to_numpy(), 2025)).prod() - 1).items()}  # 30-31 dic 2024 nel 2025
        ope_anno = np.maximum(pd.to_datetime(df["ora"] * 3600, unit="s").dt.year.to_numpy(), 2025)
        x = m.misure_op(df)
        x |= {"composto": c["finale"], "per_anno": {a: m.misure_op(df[ope_anno == a]) | {"composto": anni[a]} for a in (2025, 2026)},
              "mesi": {k_: float(val) for k_, val in mesi.items()}, "sharpe_52": sharpe(c["w"]), "discesa_oraria": c["discesa_oraria"],
              "discesa_pessimistica": c["discesa_pessimistica"], "discesa_settimanale": disc(c["w"]), "esposizione_max": c["esposizione_max"],
              "esposizione_media": c["esposizione_media"],
              "ore_con_piu_di_20": m.misure_op(df[df.nella_stessa_ora > 20]) if (df.nella_stessa_ora > 20).any() else None,
              "altre_ore": m.misure_op(df[df.nella_stessa_ora <= 20])}
        S = dev[v]["sharpe_52"]
        crit = {"netto": c["finale"], "netto_positivo": bool(c["finale"] > 0), "sharpe": x["sharpe_52"], "sharpe_sviluppo": S, "sharpe_minimo": S / 2,
                "sharpe_ok": bool(x["sharpe_52"] >= S / 2), "discesa_oraria": c["discesa_oraria"], "discesa_sviluppo": dev[v]["discesa_oraria"],
                "discesa_limite": 1.5 * dev[v]["discesa_oraria"], "discesa_ok": bool(c["discesa_oraria"] >= 1.5 * dev[v]["discesa_oraria"]),
                "discesa_settimanale": x["discesa_settimanale"], "discesa_settimanale_limite": 1.5 * dev[v]["discesa_settimanale"],
                "discesa_settimanale_ok": bool(x["discesa_settimanale"] >= 1.5 * dev[v]["discesa_settimanale"])}
        crit["passa"] = bool(crit["netto_positivo"] and crit["sharpe_ok"] and crit["discesa_ok"])
        x["criterio"] = crit
        com = r.index.intersection(f5.index)
        b, z = f5.loc[com], r.loc[com]
        wk = lambda s: (1 + s).groupby(m.ast._lunedi(s.index)).prod() - 1
        bw, zw = wk(b), wk(z)
        mw = 0.8 * bw + 0.2 * zw
        x["confronto_F5"] = {"giorni": [sc.data(int(com[0])), sc.data(int(com[-1]))], "settimane": int(len(bw)), "F5": periodo(b), "variante": periodo(z),
                             "miscela_80_20_settimanale": {"composto": comp(mw), "discesa_settimanale": disc(mw), "sharpe_52": sharpe(mw)},
                             "correlazione_settimanale": float(np.corrcoef(bw, zw)[0, 1])}
        ris[v] = x
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    puro = lambda o: json.loads(json.dumps(o, default=dj))
    (RIS / "vault_risultati.json").write_text(json.dumps(puro({"commit": cm, "periodo": [sc.data(INIZIO), sc.data(FINE)], "controllo_sviluppo": ctrl,
                                                              "copertura": copertura, "F5": str(F5.relative_to(QUI)), "varianti": ris}), indent=1))
    for v in VAR:
        x = ris[v]
        kk, H = m.VARIANTI[v]
        prove.registra(ID, f"vault_{v}", {"variante": v, "scarti": kk, "ore": H, "periodo": "2024-12-30..2026-12-27"}, SCALA, x["eseguiti"],
                       puro({y: x[y] for y in ("media_netta", "composto", "sharpe_52", "discesa_oraria", "criterio")}),
                       "criterio del periodo aperto: " + ("passa" if x["criterio"]["passa"] else "non passa"),
                       note="periodo aperto una volta per richiesta del proprietario; codice non committato", seme=m.SEME, commit=cm)
    for v in VAR:
        x = ris[v]
        print(f"{v}: ev {x['eseguiti']} giorni {x['giorni']} netta {100 * x['media_netta']:+.2f}% comp {100 * x['composto']:+.1f}% "
              f"sh {x['sharpe_52']:.2f} disc {100 * x['discesa_oraria']:.1f}% passa {x['criterio']['passa']}")
    print(f"tempo {time.time() - t_inizio:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit({"sviluppo": lambda: controllo_sviluppo() and 0, "ore": scarico_ore, "funding": scarico_funding, "calcola": calcola}[sys.argv[1]]())
    except Exception:
        prove.registra(ID, "vault_errore", {"variante": "OA-B, OA-C", "passo": sys.argv[1] if len(sys.argv) > 1 else ""}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=m.SEME)
        raise
