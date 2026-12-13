"""Prova 37: la catena delle skill da trader rifatta sul passato (logica copiata da .claude/skills/trader-entry, -exit, -budget, -risk,
-timemachine; i controlli contro il loro codice stanno in test_prova037_motore.py). Funzioni pure: nessuna rete, nessun file.
Prezzi in centesimi interi dove la skill usa i Decimal."""
from __future__ import annotations

import math

import numpy as np

EPS = 1e-9
# --- config.example.json della skill (valori di serie, nessun ritocco)
BUDGET, BUFFER_PCT, POS_PCT, ORDINE_MAX, ORDINE_MIN = 5000.0, 10.0, 75.0, 4000.0, 5.0
RISCHIO_TRADE, PERDITA_GIORNO, TRADE_GIORNO, RR_MIN = 50.0, 150.0, 3, 1.0
SLOT_PRIMA, SLOT_ULTIMO = 3, 71          # intervallo d'apertura = barre 0,1,2 (09:30-09:44); ultima barra che chiude entro le 15:30 = quella delle 15:25
MIN_MINUTO_FLAT = 385                    # 15:55 = minuto 385 dall'apertura
# --- costi (regole: 0,02% per lato; tasse SEC e FINRA sulle vendite, come la prova 19)
SCARTO, SEC, FINRA = 0.0002, 0.0000206, 0.000166
# --- macchina del tempo
SOGLIA_PUNTI = 0.05
MIN_SEDUTE = 20
GIORNI_STORIA = 60


def r_cent(x: float) -> int:
    """Prezzo in centesimi, mezzo in su (size.round_cent)."""
    return int(math.floor(float(x) * 100 + 0.5 + EPS))


def piano(close_trigger: float, or_high: float, or_low: float, R: int = 2):
    """exit.compute con stop = metà intervallo e obiettivo = R volte il rischio, in centesimi interi.
    Ritorna (entrata, stop, obiettivo) in centesimi oppure (None, motivo)."""
    e = r_cent(close_trigger)
    oh, ol = r_cent(or_high), r_cent(or_low)
    if oh <= ol:
        return None, "intervallo d'apertura senza ampiezza"
    stop = (oh + ol) // 2               # metà arrotondata per difetto al centesimo
    if stop >= e:
        return None, "stop non sotto l'entrata"
    if stop <= 0:
        return None, "stop non positivo"
    rischio = e - stop
    if rischio * 10000 < e * 5:         # rischio sotto lo 0,05% del prezzo: rifiutato (exit.MIN_RISK_PCT)
        return None, "stop troppo stretto (sotto 0,05%)"
    return (e, stop, e + R * rischio), ""


def dimensiona(e: int, stop: int, target: int, cash: float | None = None):
    """size.size_trade con ordine a mercato, prezzo di riferimento = entrata del piano. Ritorna (azioni, motivo del rifiuto)."""
    risk_c, reward_c = e - stop, target - e
    if risk_c <= 0 or reward_c <= 0:
        return 0, "stop o obiettivo dal lato sbagliato"
    buf = round(BUDGET * BUFFER_PCT / 100.0, 2)
    disp = BUDGET - buf
    if cash is not None and cash - buf < disp - 0.005:
        disp = cash - buf
    disp = max(round(disp, 2), 0.0)

    def per(usd, p):
        u, pp = int(round(usd * 100)), int(p)
        return 0 if pp <= 0 or u <= 0 else u // pp

    limiti = {"rischio": per(RISCHIO_TRADE, risk_c), "posizione": per(round(BUDGET * POS_PCT / 100.0, 2), e),
              "ordine": per(ORDINE_MAX, e), "contanti": per(disp, e)}
    q = max(0, min(limiti.values()))
    if q == 0:
        return 0, "rifiutato: " + min(limiti, key=limiti.get)
    if reward_c < RR_MIN * risk_c - EPS:
        return 0, "guadagno/rischio sotto il minimo"
    if round(q * e / 100.0, 2) < ORDINE_MIN - 0.005:
        return 0, "ordine sotto il minimo"
    return q, ""


# ---------------------------------------------------------------- barre
def agg5(b: np.ndarray) -> np.ndarray:
    """(n, 390, >=5) barre al minuto -> (n, 78, 5) barre da 5 minuti Open High Low Close Volume. NaN dove nessun minuto ha scambi."""
    n = b.shape[0]
    x = b[:, :, :5].astype(np.float64).reshape(n, 78, 5, 5)
    ok = np.isfinite(x[:, :, :, 3])
    qualcuno = ok.any(2)
    primo = ok.argmax(2)
    ultimo = 4 - ok[:, :, ::-1].argmax(2)
    ii, jj = np.indices((n, 78))
    out = np.full((n, 78, 5), np.nan)
    out[:, :, 0] = x[ii, jj, primo, 0]
    with np.errstate(all="ignore"):
        out[:, :, 1] = np.where(ok, x[:, :, :, 1], -np.inf).max(2)
        out[:, :, 2] = np.where(ok, x[:, :, :, 2], np.inf).min(2)
        out[:, :, 3] = x[ii, jj, ultimo, 3]
        out[:, :, 4] = np.where(ok, x[:, :, :, 4], 0.0).sum(2)
    out[~qualcuno] = np.nan
    return out


def segnali(b5: np.ndarray, soglia_volume: float | None = None, ultimo_slot: int = SLOT_ULTIMO):
    """trader-entry.evaluate per tutti i titoli di un giorno. b5 (n,78,5). Ritorna per titolo: slot del segnale (-1 = nessuno),
    massimo e minimo dell'intervallo d'apertura, chiusura della barra del segnale."""
    n = b5.shape[0]
    orb = b5[:, :SLOT_PRIMA, :]
    pres = np.isfinite(orb[:, :, 3])
    nor = pres.sum(1)
    with np.errstate(all="ignore"):
        oh = np.where(pres, orb[:, :, 1], -np.inf).max(1)
        ol = np.where(pres, orb[:, :, 2], np.inf).min(1)
        vol_medio = np.where(pres, orb[:, :, 4], 0.0).sum(1) / np.maximum(nor, 1)
    C, V = b5[:, :, 3], b5[:, :, 4]
    slot = np.full(n, -1)
    with np.errstate(invalid="ignore"):
        cond = np.isfinite(C) & (C > oh[:, None])
        if soglia_volume:
            cond &= V >= soglia_volume * vol_medio[:, None] - 1e-12
    cond[:, :SLOT_PRIMA] = False
    cond[:, ultimo_slot + 1:] = False
    cond[nor == 0] = False
    for i in range(n):
        w = np.flatnonzero(cond[i])
        if len(w):
            slot[i] = w[0]
    return slot, oh, ol, np.where(slot >= 0, C[np.arange(n), np.maximum(slot, 0)], np.nan)


# ---------------------------------------------------------------- macchina del tempo (parte «storia»)
def storia_seduta(s: np.ndarray, ultimo: int = 76, R: int = 2):
    """timemachine.history_replay su UNA seduta s (78,4) Open High Low Close (tutte e 78 le barre presenti).
    Ritorna 'T' (obiettivo prima), 'S' (stop prima), 'C' (nessuno dei due), None (nessuna entrata o rischio non positivo)."""
    oh = float(np.max(s[:SLOT_PRIMA, 1]))
    ol = float(np.min(s[:SLOT_PRIMA, 2]))
    kk = None
    for i in range(SLOT_PRIMA, ultimo + 1):
        if s[i, 3] > oh:
            kk = i
            break
    if kk is None:
        return None
    e = round(float(s[kk, 3]), 2)
    c = round(((oh + ol) / 2) * 100, 4)
    st = math.floor(c) / 100.0
    rischio = e - st
    if rischio <= 0:
        return None
    t = round(e + R * rischio, 2)
    for i in range(kk + 1, ultimo + 1):
        if s[i, 2] <= st:
            return "S"
        if s[i, 1] >= t:
            return "T"
    return "C"


def verdetto(esiti: list, R: int = 2):
    """Da una lista di esiti ('T','S','C',None) delle sedute complete: (prende, quota, pareggio, n_T, n_S) oppure prende=None se la skill rifiuta
    (meno di 20 sedute complete) o nessuna seduta tocca un lato."""
    if len(esiti) < MIN_SEDUTE:
        return None, None, None, 0, 0
    t, s = esiti.count("T"), esiti.count("S")
    if t + s == 0:
        return None, None, None, t, s
    quota, pari = t / (t + s), 1.0 / (1.0 + R)
    return bool(quota - pari >= SOGLIA_PUNTI - 1e-12), quota, pari, t, s


# ---------------------------------------------------------------- l'operazione
def operazione(O, H, L, C, f: int, stop: int, target: int, chiusura: int = 390, flat: int = MIN_MINUTO_FLAT):
    """Esegue UNA operazione sulle barre al minuto di un titolo (vettori di 390, NaN = senza scambi).
    Entrata all'apertura del primo minuto con scambi da f in poi (prima del minuto flat). Stop e obiettivo sulle barre dal minuto d'entrata
    al minuto flat-1; se nella stessa barra si toccano entrambi vale lo stop; apertura oltre lo stop = uscita all'apertura.
    Uscita di fine giornata: apertura del minuto flat (o del primo minuto dopo con scambi, o l'ultima chiusura).
    Ritorna dict (prezzo_in, minuto_in, prezzo_out, minuto_out, esito) oppure None se non c'e' modo di entrare."""
    stop_p, tg_p = stop / 100.0, target / 100.0
    idx = np.flatnonzero(np.isfinite(O[f:flat])) + f
    if len(idx) == 0:
        return None
    mi = int(idx[0])
    p_in = float(O[mi])
    gap = O[idx] <= stop_p + EPS
    sotto = L[idx] <= stop_p + EPS
    sopra = H[idx] >= tg_p - EPS
    ev = gap | sotto | sopra
    if ev.any():
        j = int(ev.argmax())
        m = int(idx[j])
        if gap[j]:
            return {"prezzo_in": p_in, "minuto_in": mi, "prezzo_out": float(O[m]), "minuto_out": m, "esito": "stop"}
        if sotto[j]:
            return {"prezzo_in": p_in, "minuto_in": mi, "prezzo_out": stop_p, "minuto_out": m, "esito": "stop"}
        return {"prezzo_in": p_in, "minuto_in": mi, "prezzo_out": max(tg_p, float(O[m])), "minuto_out": m, "esito": "obiettivo"}
    fine = np.flatnonzero(np.isfinite(O[flat:chiusura])) + flat
    if len(fine):
        return {"prezzo_in": p_in, "minuto_in": mi, "prezzo_out": float(O[int(fine[0])]), "minuto_out": int(fine[0]), "esito": "nessuno"}
    ok = np.flatnonzero(np.isfinite(C[:chiusura]))
    return {"prezzo_in": p_in, "minuto_in": mi, "prezzo_out": float(C[int(ok[-1])]), "minuto_out": int(ok[-1]), "esito": "nessuno"}


def costi(q: int, p_in: float, p_out: float):
    """(spese di scarto per lato, tasse sulla vendita) in dollari."""
    spese = SCARTO * q * p_in + SCARTO * q * p_out
    tassa = SEC * q * p_out + FINRA * q
    return spese, tassa
