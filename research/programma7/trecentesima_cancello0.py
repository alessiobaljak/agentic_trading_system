"""Prova 300 (TRECENTESIMA.md, regole 3009ef2), modalità verifica: scarico dei soli mesi a pronti fino a dicembre 2024 e conteggi del
cancello 0. Nessun rendimento della strategia e nessun rendimento dopo il segnale.

Uso (dalla radice del repo):
    python3 -m research.programma7.trecentesima_cancello0 --scarica
    python3 -m research.programma7.trecentesima_cancello0
"""
from __future__ import annotations

import json
import re
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma5.strumenti.scarico import elenca
from research.programma6 import scarico_giorni as sg
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ottava as ot
from research.programma6 import ventiquattresima as vq
from research.src import vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentesima"
NOMI_SPOT = QUI.parent / "programma6" / "scarico_spot.json"
ULTIMO_MESE = "2024-12"
D0 = sc.giorno(2017, 1, 1)
ND = vault.GIORNO_FINE - D0 + 1
PRIMO, ULTIMO_LUN = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 23)


def contesto():
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    imp = json.loads(NOMI_SPOT.read_text())
    return pan, ps, imp


def usate(pan, ps):
    k = (ps["lunedi"] >= PRIMO) & (ps["lunedi"] <= ULTIMO_LUN)
    return np.flatnonzero(ps["U"][k].any(axis=0))


def mese(chiave: str) -> str:
    return re.search(r"-(\d{4}-\d{2})\.zip$", chiave).group(1)


def scarica() -> None:
    pan, ps, imp = contesto()
    lavori = sorted({sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))[0] for j in usate(pan, ps)})
    lavori = [b for b in lavori if imp.get(b, {}).get("nome")]
    t, errori = time.time(), []

    def una(b):
        try:
            nome = imp[b]["nome"]
            ch = [k for k in elenca(f"data/spot/monthly/klines/{nome}/1d/") if k.endswith(".zip") and mese(k) <= ULTIMO_MESE]
            for k in ch:
                sg._scarica(k, sg.DATI / b / "spot")
            return b, len(ch)
        except Exception as e:
            return b, repr(e)

    with ThreadPoolExecutor(max_workers=16) as ex:
        for n, (b, r) in enumerate(ex.map(una, lavori), 1):
            if isinstance(r, str):
                errori.append((b, r))
            if n % 50 == 0:
                print(f"{n}/{len(lavori)} {time.time() - t:.0f}s", flush=True)
    print(f"finito {len(lavori)} monete in {time.time() - t:.0f}s, errori {len(errori)} {errori[:3]}")


def a_pronti(pan, imp, colonne):
    """(giorni da D0, colonne del pannello) volume, acquisti aggressivi e chiusura a pronti fino al 31 dicembre 2024."""
    S = len(pan["simboli"])
    V, B, C = (np.full((ND, S), np.nan) for _ in range(3))
    for j in colonne:
        b, dal, al = sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))
        if not imp.get(b, {}).get("nome"):
            continue
        for f in sorted((sc.DATI / b / "spot").glob("*.zip")):
            if mese(f.name) > ULTIMO_MESE or not f.with_suffix(".zip.ok").exists():
                continue
            df = m5._csv_da_zip(f, m5.KLINE)
            g = m5._ms(df["open_time"]).to_numpy(np.int64) // 86_400_000
            ok = (g >= D0) & (g <= vault.GIORNO_FINE)
            if dal is not None:
                ok &= g >= dal
            if al is not None:
                ok &= g < al
            V[g[ok] - D0, j] = df["quote_volume"].to_numpy(float)[ok]
            B[g[ok] - D0, j] = df["taker_buy_quote_volume"].to_numpy(float)[ok]
            C[g[ok] - D0, j] = df["close"].to_numpy(float)[ok]
    return V, B, C


def flusso(V, B, lun_i):
    """f dei 7 giorni prima di ogni lunedì (indice di riga lun_i), con almeno 6 giorni con volume."""
    out = np.full((len(lun_i), V.shape[1]), np.nan)
    for k, m in enumerate(lun_i):
        if m < 7 or m > len(V):
            continue
        v, b = V[m - 7:m], B[m - 7:m]
        ok = np.isfinite(v) & np.isfinite(b) & (v > 0)
        sv, sb = np.where(ok, v, 0).sum(0), np.where(ok, b, 0).sum(0)
        with np.errstate(all="ignore"):
            out[k] = np.where((ok.sum(0) >= 6) & (sb > 0) & (sv - sb > 0), np.log(sb) - np.log(sv - sb), np.nan)
    return out


def standardizza(f):
    """S = f / dev. std. (ddof 1) degli ultimi 30 lunedì di calendario, oggi compreso, almeno 20; e la storia di f."""
    d = pd.DataFrame(f)
    sd = d.rolling(30, min_periods=20).std(ddof=1).to_numpy()
    with np.errstate(all="ignore"):
        S = np.where(np.isfinite(f) & (sd > 0), f / sd, np.nan)
    tutta = np.cumsum(np.isfinite(f), axis=0)
    ultime30 = d.notna().rolling(30, min_periods=1).sum().to_numpy()
    return S, tutta, ultime30


def quintili(S, U):
    """+1 il quinto con S più alto, -1 il più basso (terza.pesi_portafoglio, pesi uguali)."""
    return te.pesi_portafoglio(np.where(np.isfinite(S), S, np.nan), U, np.ones_like(S), False)


def rango_medio(a, b, U, righe):
    out = []
    for k in righe:
        i = np.flatnonzero(U[k] & np.isfinite(a[k]) & np.isfinite(b[k]))
        if len(i) >= 10:
            out.append(pd.Series(a[k, i]).corr(pd.Series(b[k, i]), method="spearman"))
    return (float(np.mean(out)), float(np.min(out)), float(np.max(out)), len(out))


def cancello() -> None:
    RIS.mkdir(exist_ok=True)
    pan, ps, imp = contesto()
    col = usate(pan, ps)
    V, B, Cs = a_pronti(pan, imp, col)
    lunedi, t0 = ps["lunedi"], int(pan["t0"])
    # flusso a pronti su tutti i lunedì dal 2017, poi riportato sui lunedì del pannello
    tutti = np.arange(sc.giorno(2017, 1, 2), ULTIMO_LUN + 1, 7)
    S_t, H_t, U30_t = standardizza(flusso(V, B, tutti - D0))
    pos = np.searchsorted(tutti, lunedi)
    dentro = (pos < len(tutti)) & (tutti[np.minimum(pos, len(tutti) - 1)] == lunedi)
    S, H, H30 = (np.full((len(lunedi), V.shape[1]), np.nan) for _ in range(3))
    S[dentro], H[dentro], H30[dentro] = S_t[pos[dentro]], H_t[pos[dentro]], U30_t[pos[dentro]]
    righe = np.flatnonzero((lunedi >= PRIMO) & (lunedi <= ULTIMO_LUN))
    assert len(righe) == 208
    U = ps["U"]
    Ss = np.where(U & (H >= 25), S, np.nan)
    S30 = np.where(U & (H30 >= 25), S, np.nan)
    lun_i = lunedi - t0
    # F5
    sig = ot.sigma_30(pan, lun_i)
    f5 = np.where(np.isfinite(sig), -se.funding_7(pan, lun_i), np.nan)
    W5 = vq.pesi_banda(f5, U, sig)
    W = quintili(Ss, U)
    # perpetuo: stessa formula
    Sp, _, _ = standardizza(flusso(pan["quote_volume"], pan["taker_buy_quote_volume"], lun_i))
    Sp = np.where(np.isfinite(Ss), Sp, np.nan)
    Wp = quintili(Sp, U)
    from research.programma6 import nona
    q = nona.g1(pan, lun_i)
    C = pan["close"]
    with np.errstate(all="ignore"):
        r7 = np.array([C[m - 1] / C[m - 8] - 1 if 8 <= m <= len(C) else np.full(C.shape[1], np.nan) for m in lun_i])
    n = np.isfinite(Ss[righe]).sum(1)
    n30 = np.isfinite(S30[righe]).sum(1)
    anni = pd.to_datetime(lunedi[righe] * 86400, unit="s").year.to_numpy()
    lug = lunedi[righe] >= sc.giorno(2021, 7, 1)
    quanti = np.isfinite(Ss[righe][lug]).sum(0)
    nl = int(lug.sum())
    stesso, stesso_f5, qp = [], [], []
    for k in righe:
        m = W[k] != 0
        if not m.any():
            continue
        s = int(((W[k] > 0) & (W5[k] > 0)).sum() + ((W[k] < 0) & (W5[k] < 0)).sum())
        stesso.append(s / m.sum())
        stesso_f5.append(s / max((W5[k] != 0).sum(), 1))
        qp.append(int(((W[k] != 0) & (Wp[k] == W[k])).sum()) / m.sum())
    pareggi = sum(int(len(x) - len(np.unique(x))) for x in (Ss[k][np.isfinite(Ss[k])] for k in righe))
    # controllo dei nomi: chiusura a pronti / chiusura del perpetuo, divisa per il multiplo, mediana dei 7 giorni prima
    mult = np.ones(len(pan["simboli"]))
    for j in col:
        b = sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))[0]
        nome = imp.get(b, {}).get("nome")
        if nome and nome != b:
            p = re.match(r"(1000000|10000|1000|1M)", b).group(1)
            mult[j] = 1_000_000 if p == "1M" else int(p)
    scostate = {}
    for k in righe:
        m = lun_i[k]
        a = m + t0 - D0
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            rap = np.nanmedian(Cs[a - 7:a] * mult[None, :] / C[m - 7:m], axis=0)
        for j in np.flatnonzero(np.isfinite(Ss[k]) & np.isfinite(rap) & (np.abs(rap - 1) > 0.05)):
            scostate.setdefault(pan["simboli"][j], []).append((sc.data(int(lunedi[k])), round(float(rap[j]), 4)))
    nu = U[righe].sum(1)
    senza_coppia = np.array([sum(1 for j in np.flatnonzero(U[k]) if not imp.get(sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))[0], {}).get("nome")) for k in righe])
    out = {
        "monete_usate_2021_2024": int(len(col)),
        "senza_coppia_a_pronti": [pan["simboli"][j] for j in col if not imp.get(sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))[0], {}).get("nome")],
        "con_coppia_senza_file": [pan["simboli"][j] for j in col if imp.get(sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))[0], {}).get("nome") and not np.isfinite(V[:, j]).any()],
        "universo_F5": {"min": int(nu.min()), "mediana": float(np.median(nu)), "max": int(nu.max()), "senza_coppia_media": float(senza_coppia.mean())},
        "con_segnale": {"min": int(n.min()), "mediana": float(np.median(n)), "max": int(n.max()), "prima_settimana": int(n[0]),
                        "settimane_sotto_20": int((n < 20).sum()), "settimane_sotto_60": int((n < 60).sum()),
                        "media_per_anno": {int(a): float(n[anni == a].mean()) for a in range(2021, 2025)},
                        "min_per_anno": {int(a): int(n[anni == a].min()) for a in range(2021, 2025)},
                        "monete_universo_con_coppia_senza_segnale_medie": float((nu - senza_coppia - n).mean())},
        "con_segnale_25_nelle_ultime_30": {"min": int(n30.min()), "mediana": float(np.median(n30)), "differenza_media": float((n - n30).mean())},
        "cancello_60_90": {"settimane_dal_luglio_2021": nl,
                           "lettura_A_monete_presenti_in_90_su_100_settimane": int((quanti >= 0.9 * nl).sum()),
                           "lettura_B_quota_settimane_con_almeno_60_monete": float((n[lug] >= 60).mean())},
        "stesso_lato_F5": {"quota_delle_monete_di_FP_media": float(np.mean(stesso)), "massimo": float(np.max(stesso)), "quota_delle_monete_di_F5_media": float(np.mean(stesso_f5))},
        "rango_con_F5": rango_medio(Ss, f5, U, righe),
        "rango_con_quota_perpetuo": rango_medio(Ss, q, U, righe),
        "rango_con_rendimento_7": rango_medio(Ss, r7, U, righe),
        "rango_con_flusso_perpetuo_stessa_formula": rango_medio(Ss, Sp, U, righe),
        "stesso_lato_col_controllo_perpetuo": float(np.mean(qp)),
        "monete_senza_flusso_perpetuo": int((np.isfinite(Ss[righe]) & ~np.isfinite(Sp[righe])).sum()),
        "monete_per_lato": {"min": int((W[righe] > 0).sum(1).min()), "media": float((W[righe] > 0).sum(1).mean())},
        "pareggi_di_S": int(pareggi),
        "nomi_scostati_oltre_5_per_cento": {s: {"settimane": len(v), "prima": v[0], "ultima": v[-1], "rapporto_mediano": float(np.median([x[1] for x in v]))} for s, v in scostate.items()},
    }
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, default=str))


if __name__ == "__main__":
    scarica() if "--scarica" in sys.argv else cancello()
