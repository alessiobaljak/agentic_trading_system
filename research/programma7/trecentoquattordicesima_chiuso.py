"""Prova 314, periodo chiuso (TRECENTOQUATTORDICESIMA.md, sezione «Prima di aprire il periodo chiuso»): la sola variante B dal 1° gennaio
2025 al 27 dicembre 2026, con il conto che riparte da 1.

Usa le funzioni di `trecentoquattordicesima.py` senza modificarlo: qui cambiano solo le date, la lettura dei dati
(`vault.pannello_aperto(314)`, cartella research/data/p314_chiuso/, funding fino alla fine) e le uscite (file `vault_*`). In più: il conto
con l'uscita al livello dell'obiettivo, i conti «accanto» e il verdetto punto per punto.

Uso, dalla radice del repo:
  python3 -m research.programma7.trecentoquattordicesima_chiuso parita     # solo sviluppo, non serve l'apertura, non scarica niente
  python3 -m research.programma7.trecentoquattordicesima_chiuso scarico    # minuti (2 processi, riprende)
  python3 -m research.programma7.trecentoquattordicesima_chiuso funding    # funding dall'archivio e, dove manca, dall'interfaccia
  python3 -m research.programma7.trecentoquattordicesima_chiuso copertura  # solo conteggi sui dati, prima di calcolare
  python3 -m research.programma7.trecentoquattordicesima_chiuso calcola    # una volta: conti, verdetto, registro
Gli ultimi quattro si rifiutano di partire se l'apertura della 314 non è scritta in research/vault/aperture.json.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
import time
import types
import warnings
from functools import lru_cache

import numpy as np
import pandas as pd

from research.programma6 import funding_api as fa
from research.programma6 import seconda as sc
from research.programma7 import trecentoquattordicesima as t
from research.src import prove, vault
from research.src.dati import funding_da_zip

PROVA = 314
RIS = t.RIS
DATI_SVILUPPO = t.DATI
DATI_CHIUSO = sc.RADICE / "research" / "data" / "p314_chiuso"
D0, FINE = sc.giorno(2024, 12, 31), sc.giorno(2026, 12, 27)     # il 31 dicembre 2024 è la rincorsa
SETTIMANE = (sc.giorno(2025, 1, 6), sc.giorno(2026, 12, 21))    # lunedì della prima e dell'ultima settimana
ANNI = (2025, 2026)
# soglie scritte nelle regole
SHARPE_MINIMO, DISCESA_MASSIMA = 1.03, 0.101
K = t.VARIANTI["B"][0]
CONTI = {n: t.CONTI[n] for n in ("B", "B_libero", "B_coda", "B_ritardo")}


# ---------------------------------------------------------------- la sola cosa che cambia: date e lettura
@lru_cache(maxsize=None)
def _funding(s):
    """Come `t._funding` (minuto contato da D0, tasso, giorni con dato), ma fino alla fine: archivio in casa, interfaccia in casa, file
    mensili e interfaccia scaricati per questa prova. Stesso minuto: vince il primo di quest'ordine (prima l'archivio)."""
    arch, nuovi = sc._regolamenti(s, True)[:2]
    parti = [arch, nuovi]
    righe = []
    for p in sorted((t.DATI / s / "funding").glob("*.zip")):
        righe += funding_da_zip(p)
    if righe:
        parti.append(pd.DataFrame(righe, columns=["ts", "ore", "tasso"])[["ts", "tasso"]])
    parti.append(fa.leggi(t.DATI / s / fa.CARTELLA)[0])
    df = pd.concat([p for p in parti if len(p)] or [arch], ignore_index=True).astype({"ts": np.int64, "tasso": float})
    df["m"] = (df["ts"] + 30_000) // 60_000
    df = df.drop_duplicates("m", keep="first").sort_values("m")
    m = df["m"].to_numpy(np.int64)
    return m - t.D0 * 1440, df["tasso"].to_numpy(float), set((m // 1440).tolist())


def configura(d0, fine, pannello, dati, anni, settimane):
    """Cambia nel modulo della prova i limiti di data e le fonti; le funzioni restano quelle."""
    def settimane_di(g: pd.Series) -> pd.Series:
        lun = g.index - (g.index + 3) % 7
        s = (1 + g).groupby(lun).prod() - 1
        s = s[(s.index >= settimane[0]) & (s.index <= settimane[1])]
        s.index.name = "settimana"
        return s.rename("netto")

    def controlla_serie(serie, tipo="giorni"):
        i = np.asarray(serie.index, dtype=np.int64)
        assert i.min() >= d0 - 6 and i.max() + (6 if tipo == "settimane" else 0) <= fine, "serie fuori dal periodo"

    t.D0, t.FINE, t.N = d0, fine, (fine + 1 - d0) * 1440
    t.ANNI, t.DATI, t.CONTI = anni, dati, CONTI
    t.vault = types.SimpleNamespace(pannello_sviluppo=pannello, controlla_serie=controlla_serie, GIORNO_FINE=fine)
    t.settimane_di, t._funding = settimane_di, _funding
    _funding.cache_clear()
    t._carica.cache_clear()
    t._visti.clear()
    t._impronte.clear()
    t.INFO.update(file=0, byte=0, mensili_mancanti=[], giorni_uniti=0, senza_controllo=0)


def configura_chiuso():
    vault._deve_essere_aperto(PROVA)
    configura(D0, FINE, lambda: vault.pannello_aperto(PROVA), DATI_CHIUSO, ANNI, SETTIMANE)


# ---------------------------------------------------------------- scarico
def _fabbisogno(U):
    """{(moneta, mese): giorni di minuti che servono}, come in `t.scarico`."""
    per = {"BTCUSDT": set(range(t.D0, t.FINE + 1))}
    for g, cols in U.items():
        for n in cols:
            per.setdefault(sc.simbolo_base(n)[0], set()).update(x for x in range(g - 1, g + 3) if t.D0 <= x <= t.FINE)
    lav = {}
    for s, gg in per.items():
        for g in gg:
            lav.setdefault((s, sc.data(g)[:7]), set()).add(g)
    return lav


def _senza_giorni(lav) -> list:
    """I file mese-moneta che non ci sono o non hanno tutti i giorni richiesti."""
    out = []
    for (s, mese), gg in lav.items():
        p = t.DATI / s / f"{mese}.npz"
        if not p.exists() or not gg <= set(np.load(p)["giorni"].tolist()):
            out.append((s, mese))
    return out


def _pannello_completo():
    pan = vault.pannello_aperto(PROVA)
    ultimo = int(pan["t0"]) + len(pan["close"]) - 1
    if ultimo < FINE:
        raise SystemExit(f"il pannello giornaliero arriva al {sc.data(ultimo)}: serve fino al {sc.data(FINE)} (aggiornare i dati prima)")
    # un giorno mancante in mezzo svuota l'universo per i 30 giorni dopo (revisione del 30 dicembre): anche i 30 giorni prima del via
    buchi = [sc.data(g) for g, n in _con_candela(pan).items() if n < 100]
    if buchi:
        raise SystemExit(f"nel pannello giornaliero {len(buchi)} giorni hanno la candela per meno di 100 monete (per esempio {buchi[:5]}): "
                         "completare i dati prima")
    return pan


def _con_candela(pan) -> dict:
    """{giorno: monete con la candela giornaliera} dai 30 giorni prima del via alla fine (0 se il giorno non è nel pannello)."""
    V, t0 = pan["quote_volume"], int(pan["t0"])
    return {g: int(np.isfinite(V[g - t0]).sum()) if 0 <= g - t0 < len(V) else 0 for g in range(D0 - 29, FINE + 1)}


def scarico():
    configura_chiuso()
    _pannello_completo()
    U, _ = t.universo()
    for s, mese in _senza_giorni(_fabbisogno(U)):        # un file rimasto da un universo diverso si rifà
        (t.DATI / s / f"{mese}.npz").unlink(missing_ok=True)
    t.scarico()


def _giorni_senza_funding(U) -> dict:
    out = {}
    for g in range(t.D0 + 1, t.FINE + 1):
        for n in U[g]:
            s = sc.simbolo_base(n)[0]
            if g not in _funding(s)[2]:
                out.setdefault(s, []).append(g)
    return out


def funding():
    configura_chiuso()
    _pannello_completo()
    U, _ = t.universo()
    mesi = {}
    for g in range(t.D0 + 1, t.FINE + 1):
        for n in U[g]:
            mesi.setdefault(sc.simbolo_base(n)[0], set()).update(sc.data(x)[:7] for x in (g, min(g + 1, t.FINE)))
    info = {"senza_controllo": [], "impronte": {}}
    mancano, k = [], 0
    for s, mm in sorted(mesi.items()):
        for mese in sorted(mm):
            f = t.DATI / s / "funding" / f"{s}-fundingRate-{mese}.zip"
            if f.exists():
                continue
            c = t._prendi(f"data/futures/um/monthly/fundingRate/{s}/{f.name}", info)
            if c is None:
                mancano.append(f"{s} {mese}")
            else:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.with_suffix(".tmp").write_bytes(c)
                f.with_suffix(".tmp").replace(f)
            k += 1
            if k % 1000 == 0:
                print("funding mensile", k, flush=True)
    _funding.cache_clear()
    senza = _giorni_senza_funding(U)
    print("file mensili non pubblicati:", len(mancano), "| monete con giorni senza funding dopo l'archivio:", len(senza))
    da = {s: min(gg) - 1 for s, gg in senza.items()}     # interfaccia pubblica di Binance: i buchi ...
    for voce in mancano:                                 # ... e, per intero, i mesi senza file (dicembre 2026), anche se in casa c'è già
        s, mese = voce.split()                           #     un pezzo di quel mese
        g = sc.giorno(int(mese[:4]), int(mese[5:]), 1)
        da[s] = min(da.get(s, g), g)
    falliti = []
    for s, g in sorted(da.items()):
        try:
            righe, fino = fa.scarica_moneta(s, g * 86_400_000, int(time.time() * 1000))
        except fa.Bloccato as e:
            raise SystemExit(f"interfaccia del funding bloccata: {e}; rilanciare «funding» più tardi")
        if fino is None:
            falliti.append(s)
        else:
            fa.salva(t.DATI / s / fa.CARTELLA, s, righe, fino)
        time.sleep(fa.PAUSA)
    _funding.cache_clear()
    senza = _giorni_senza_funding(U)
    (t.DATI / "funding_esito.json").write_text(json.dumps(
        {"mensili_non_pubblicati": mancano, "richieste_fallite": falliti, "senza_controllo": info["senza_controllo"],
         "giorni_senza_funding": {s: [sc.data(g) for g in gg] for s, gg in senza.items()}}, indent=1))
    print("richieste fallite:", falliti[:10], "| moneta-giorni ancora senza funding:", sum(map(len, senza.values())), "in", len(senza), "monete")
    if falliti:
        raise SystemExit("ci sono richieste fallite: rilanciare «funding»")


# ---------------------------------------------------------------- calcolo (lo stesso per la parità e per il periodo chiuso)
def al_livello(op):
    """Le stesse operazioni, con le uscite all'apertura sopra l'obiettivo eseguite al livello G e spesa da ordine limite."""
    return [dict(z, X=z["P"] * (1 + K / 2), tipo="obiettivo") if z["tipo"] == "obiettivo a mercato" else dict(z) for z in op]


def esegui():
    """{conto: (operazioni, misure, giorni, valore al minuto)} per B, i tre controlli e B con l'uscita al livello."""
    stato, dati = t.operazioni()
    out = {}
    for nome, S in stato.items():
        S["op"].sort(key=lambda z: (z["t"], z["col"]))
    lavori = [(n, S["op"], S["persi"]) for n, S in stato.items()]
    lavori.append(("B_al_livello", al_livello(stato["B"]["op"]), stato["B"]["persi"]))
    for nome, op, persi in lavori:
        op = [dict(z) for z in op]
        vc, vm = t.conto(op)
        out[nome] = (op, t.misure(nome, op, persi, vc, vm), t.giorni_di(vc), vc)
    return out, dati


def tabella(op) -> pd.DataFrame:
    """Le stesse colonne dei file `operazioni_*` della prova."""
    return pd.DataFrame([{"giorno": t.D0 + z["t"] // 1440, "entrata_utc_minuto": t.D0 * 1440 + z["t"],
                          "uscita_utc_minuto": t.D0 * 1440 + z["x"], "moneta": z["simbolo"], "prezzo_entrata": z["P"],
                          "prezzo_uscita": z["X"], "uscita": z["tipo"], "valore": z["val"], "lordo": z["lordo"], "spese": z["spese"],
                          "funding": z["funding"], "netto": z["netto"]} for z in op])


def verdetto(m: dict, livello: dict) -> dict:
    """Il criterio scritto prima, punto per punto."""
    netto, netto_g = m["finale"] - 1, livello["finale"] - 1
    sharpe, discesa = m["settimane"]["sharpe"], m["prezzi_peggiori"]["discesa_massima"]
    minimo = m["prezzi_peggiori"]["minimo_conto"]
    punti = {"netto_positivo": {"valore": netto, "soglia": 0.0, "passa": bool(netto > 0)},
             "sharpe_settimanale": {"valore": sharpe, "soglia": SHARPE_MINIMO, "passa": bool(sharpe >= SHARPE_MINIMO)},
             "discesa_ai_minimi": {"valore": discesa, "soglia": DISCESA_MASSIMA, "passa": bool(discesa <= DISCESA_MASSIMA)},
             "conto_mai_sotto_zero": {"valore": minimo, "soglia": 0.0, "passa": bool(minimo > 0)},
             "netto_con_uscita_al_livello_positivo": {"valore": netto_g, "soglia": 0.0, "passa": bool(netto_g > 0)}}
    return {"punti": punti, "esito": "PASSA" if all(p["passa"] for p in punti.values()) else "NON PASSA"}


def accanto(op, giorni, pan) -> dict:
    """Le entrate con il Bitcoin sotto -10% in 30 giorni (chiusure fino al giorno prima) e i giorni con più di 25 posizioni."""
    btc = pd.Series(pan["close"][:, pan["simboli"].index("BTCUSDT")], index=np.arange(pan["t0"], pan["t0"] + len(pan["close"])))
    m30 = (btc / btc.shift(30) - 1).shift(1)
    T = tabella(op)
    usd = T.valore * T.netto
    giu = (m30.reindex(T.giorno).to_numpy() < -0.10)
    aperte = np.zeros(t.N + 2, np.int64)
    np.add.at(aperte, [z["t"] for z in op], 1)
    np.add.at(aperte, [z["x"] + 1 for z in op], -1)
    oltre = sorted({int(t.D0 + i // 1440) for i in np.flatnonzero(np.cumsum(aperte)[:t.N] > t.POSTI)})
    return {"bitcoin_sotto_meno_10_in_30_giorni": {"entrate": int(giu.sum()), "netto_entrata": float(T.netto[giu].mean()) if giu.any() else 0.0,
                                                   "netto_somma_conto": float(usd[giu].sum())},
            "giorni_con_piu_di_25_posizioni": {sc.data(g): {"netto_del_giorno": float(giorni[g]),
                                                            "entrate": int((T.giorno == g).sum())} for g in oltre}}


def _copertura(U) -> dict:
    """I minuti che mancano nelle coppie moneta-giorno dell'universo (elencati, non riempiti)."""
    interi, parziali, per_giorno = [], {}, {}
    per = {}
    for g in range(t.D0 + 1, t.FINE + 1):
        for n in U[g]:
            per.setdefault(sc.simbolo_base(n)[0], []).append(g)
    for s, gg in sorted(per.items()):
        for g in gg:
            z = t._carica(s, sc.data(g)[:7])
            n = 0
            if z is not None:
                i = np.flatnonzero(z[0] == g)
                n = int(np.isfinite(z[1][i[0], :, 3]).sum()) if len(i) else 0
            if n == 0:
                interi.append(f"{s} {sc.data(g)}")
            elif n < 1440:
                parziali[f"{s} {sc.data(g)}"] = 1440 - n
            per_giorno.setdefault(g, [0, 0])
            per_giorno[g][0] += 1
            per_giorno[g][1] += n == 0
    return {"moneta_giorni": sum(v[0] for v in per_giorno.values()), "moneta_giorni_senza_minuti": interi,
            "moneta_giorni_con_minuti_mancanti": parziali,
            "giorni_senza_minuti_per_piu_di_meta": [sc.data(g) for g, v in sorted(per_giorno.items()) if v[1] > v[0] / 2],
            "giorni_con_meno_di_100_monete": [sc.data(g) for g in range(t.D0 + 1, t.FINE + 1) if len(U[g]) < 100]}


def _controlla_copertura(cop: dict) -> None:
    """Si ferma prima di calcolare se l'universo o i minuti hanno un buco (il solo giorno noto è il 28 ottobre 2026)."""
    if cop["giorni_con_meno_di_100_monete"]:
        g = cop["giorni_con_meno_di_100_monete"]
        raise SystemExit(f"{len(g)} giorni con meno di 100 monete nell'universo (per esempio {g[:5]}): non si calcola")
    g = [x for x in cop["giorni_senza_minuti_per_piu_di_meta"] if x != "2026-10-28"]
    if g:
        raise SystemExit(f"{len(g)} giorni senza minuti per più di metà delle monete (per esempio {g[:5]}): rilanciare «scarico»")


def copertura():
    """Solo conteggi sui dati, nessun rendimento: da lanciare prima di `calcola`."""
    configura_chiuso()
    pan = t.vault.pannello_sviluppo()                    # il pannello che legge `configura` (periodo chiuso: `pannello_aperto`)
    U, _ = t.universo()
    n = [len(U[g]) for g in range(t.D0 + 1, t.FINE + 1)]
    cop = _copertura(U)
    senza = _giorni_senza_funding(U)
    candele = _con_candela(pan)
    print(f"monete per giorno nell'universo: minimo {min(n)}, mediana {int(np.median(n))}, massimo {max(n)}, giorni {len(n)}")
    print(f"giorni con meno di 100 monete: {len(cop['giorni_con_meno_di_100_monete'])} {cop['giorni_con_meno_di_100_monete'][:5]}")
    buchi = [sc.data(g) for g, v in candele.items() if v < 100]
    print(f"giorni senza candela giornaliera nel pannello (meno di 100 monete): {len(buchi)} {buchi[:5]}; monete con candela, "
          f"minimo in un giorno: {min(candele.values())}")
    print(f"moneta-giorni {cop['moneta_giorni']}: senza minuti {len(cop['moneta_giorni_senza_minuti'])}, con minuti mancanti "
          f"{len(cop['moneta_giorni_con_minuti_mancanti'])}; giorni senza minuti per più di metà delle monete: "
          f"{cop['giorni_senza_minuti_per_piu_di_meta'][:5]} ({len(cop['giorni_senza_minuti_per_piu_di_meta'])})")
    print(f"moneta-giorni senza funding: {sum(map(len, senza.values()))} in {len(senza)} monete; giorni diversi "
          f"{len({g for v in senza.values() for g in v})}")
    _controlla_copertura(cop)
    print("copertura: niente che fermi il calcolo")


def _impronte_ingressi(U, testo_u: bytes) -> dict:
    """Impronte di ciò che entra nel calcolo: universo, contenuto dei minuti, regolamenti del funding nella finestra."""
    minuti = hashlib.sha256()
    for (s, mese), gg in sorted(_fabbisogno(U).items()):
        z = np.load(t.DATI / s / f"{mese}.npz")
        sel = np.isin(z["giorni"], sorted(gg))
        minuti.update(f"{s} {mese}".encode() + z["giorni"][sel].tobytes() + z["ohlc"][sel].tobytes())
    fun = hashlib.sha256()
    for s in sorted({sc.simbolo_base(n)[0] for v in U.values() for n in v}):
        m, r, _ = _funding(s)
        sel = (m >= 0) & (m <= t.N)                      # l'interfaccia di casa si allunga ogni mattina: conta solo la finestra
        fun.update(s.encode() + m[sel].tobytes() + r[sel].tobytes())
    return {"universo": hashlib.sha256(testo_u).hexdigest(), "minuti": minuti.hexdigest(), "funding": fun.hexdigest()}


def _scrivi_intero(percorso, testo: str) -> None:
    """File provvisorio e rinomina: mai un file a metà."""
    tmp = percorso.with_name(percorso.name + ".provvisorio")
    tmp.write_text(testo)
    tmp.replace(percorso)


def calcola():
    warnings.filterwarnings("ignore")
    configura_chiuso()
    if (RIS / "vault_esito.json").exists():
        raise SystemExit("il periodo chiuso è già stato calcolato (vault_esito.json c'è): si apre una volta sola")
    pan = _pannello_completo()
    U, _ = t.universo()
    mancano = _senza_giorni(_fabbisogno(U))
    if mancano:
        raise SystemExit(f"mancano i minuti di {len(mancano)} file mese-moneta (per esempio {mancano[:3]}): rilanciare «scarico»")
    if not (t.DATI / "funding_esito.json").exists():
        raise SystemExit("prima si lancia «funding»")
    fe = json.loads((t.DATI / "funding_esito.json").read_text())
    if fe["richieste_fallite"]:
        raise SystemExit(f"il funding non è finito ({len(fe['richieste_fallite'])} richieste fallite): rilanciare «funding»")
    btc = t._carica("BTCUSDT", sc.data(FINE)[:7])
    assert np.isfinite(btc[1][np.flatnonzero(btc[0] == FINE)[0], -1, 3]), "manca l'ultimo minuto del Bitcoin"
    pos = {n: j for j, n in enumerate(pan["simboli"])}
    for g, cols in U.items():                            # contratti che non sono monete: fuori dal giorno in cui lo sono
        for n in cols:
            assert n not in pan["non_monete"] or sc.data(g) < pan["non_monete"][n], (n, sc.data(g))
    cop = _copertura(U)
    _controlla_copertura(cop)
    senza = _giorni_senza_funding(U)                     # sull'universo di adesso, non su quello del passo «funding»
    fe["giorni_senza_funding"] = {s: [sc.data(g) for g in gg] for s, gg in senza.items()}
    testo_u = json.dumps({sc.data(g): v for g, v in U.items()}, sort_keys=True).encode()
    ingressi = _impronte_ingressi(U, testo_u)
    inizio = RIS / "vault_inizio.json"
    if inizio.exists():
        prima = json.loads(inizio.read_text())
        diversi = [k for k, v in ingressi.items() if prima.get(k) != v]
        if diversi:
            raise SystemExit(f"una corsa è già cominciata con dati diversi ({', '.join(diversi)}): non si ricalcola senza la sessione principale")
    else:
        _scrivi_intero(inizio, json.dumps(ingressi, indent=1))
    ris, dati = esegui()
    op, m, giorni, _ = ris["B"]
    esito = verdetto(m, ris["B_al_livello"][1])
    fuori = {sc.data(int(g)): float(giorni[g]) for g in giorni.index if g < SETTIMANE[0] or g > SETTIMANE[1] + 6}
    for n in ris:
        ris[n][1]["fuori_dalle_settimane"] = fuori if n == "B" else None
    gz = {"method": "gzip", "mtime": 0}
    giorni.to_frame().to_csv(RIS / "vault_giorni_B.csv.gz", index_label="giorno", compression=gz)
    t.settimane_di(giorni).to_frame().to_csv(RIS / "vault_settimane_B.csv.gz", compression=gz)
    for n, (o, _, _, _) in ris.items():
        tabella(o).to_csv(RIS / f"vault_operazioni_{n}.csv.gz", index=False, compression=gz)
    for nome, corpo in (("vault_universo.json.gz", testo_u), ("vault_impronte.json.gz", json.dumps(t._impronte, sort_keys=True).encode())):
        with gzip.GzipFile(RIS / nome, "wb", mtime=0) as z:
            z.write(corpo)
    non_monete = {n: d for n, d in pan["non_monete"].items() if d <= sc.data(FINE)}
    _scrivi_intero(RIS / "vault_esito.json", json.dumps(
        {"verdetto": esito, "conti": {n: v[1] for n, v in ris.items()}, "accanto": accanto(op, giorni, pan), "copertura": cop,
         "funding": fe, "non_monete": non_monete, "dati": dati | t.INFO | {"universo_sha256": hashlib.sha256(testo_u).hexdigest()}},
        indent=1, ensure_ascii=False))
    prove.registra(
        "trecentoquattordicesima", "B_chiuso",
        dict(k=K, riferimento="simili", media_minuti=60, obiettivo=K / 2, stop=K, tempo_minuti=t.DURATA, quota=t.QUOTA, posti=t.POSTI,
             blocco_minuti=t.BLOCCO_24H, periodo="2025-01-01..2026-12-27"),
        "1 minuto", m["anni"]["tutto"]["entrate"],
        dict(netto=m["finale"] - 1, sharpe=m["settimane"]["sharpe"], discesa_ai_minimi=m["prezzi_peggiori"]["discesa_massima"],
             minimo_conto=m["prezzi_peggiori"]["minimo_conto"], netto_al_livello=ris["B_al_livello"][1]["finale"] - 1),
        esito["esito"], "periodo chiuso, apertura della prova 314")
    for n, v in esito["punti"].items():
        print(f"{n}: {v['valore']:.4f} (soglia {v['soglia']}) {'passa' if v['passa'] else 'NON PASSA'}")
    for n, v in ris.items():
        a = v[1]["anni"]
        print(n, "netto", {k: round(a[k]["netto_conto"], 4) for k in a}, "entrate", a["tutto"]["entrate"])
    print("ESITO:", esito["esito"])


# ---------------------------------------------------------------- parità (solo sviluppo)
def parita():
    warnings.filterwarnings("ignore")
    inizio, fine = sc.giorno(2020, 12, 31), vault.GIORNO_FINE
    # 1) le date dello sviluppo: identico a quanto salvato dalla prova
    configura(inizio, fine, vault.pannello_sviluppo, DATI_SVILUPPO, (2021, 2022, 2023, 2024),
              (sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 23)))
    ris, _ = esegui()
    prima = json.loads((RIS / "conti.json").read_text())["conti"]
    leggi = lambda f: pd.read_csv(RIS / f, float_precision="round_trip")
    ok = True
    for n in CONTI:
        op, m, giorni, _ = ris[n]
        a, b = leggi(f"operazioni_{n}.csv.gz"), tabella(op)
        stesse = len(a) == len(b) and all((a[c].to_numpy() == b[c].to_numpy()).all()
                                          for c in ("entrata_utc_minuto", "uscita_utc_minuto", "moneta", "uscita"))
        scarto = max(float(np.abs(a[c].to_numpy() - b[c].to_numpy()).max()) for c in
                     ("prezzo_entrata", "prezzo_uscita", "valore", "lordo", "spese", "funding", "netto")) if stesse else float("nan")
        d = m["prezzi_peggiori"]["discesa_massima"], prima[n]["prezzi_peggiori"]["discesa_massima"]
        print(f"parità 1 {n}: entrate {len(b)}/{len(a)} stesse {stesse}, scarto massimo nei numeri {scarto:.1e}, finale "
              f"{m['finale']:.6f}/{prima[n]['finale']:.6f}, discesa {d[0]:.6f}/{d[1]:.6f}")
        ok &= stesse and scarto < 1e-12 and abs(m["finale"] - prima[n]["finale"]) < 1e-12 and abs(d[0] - d[1]) < 1e-12
    g = leggi("giorni_B.csv.gz")
    scarto = float(np.abs(g.netto.to_numpy() - ris["B"][2].to_numpy()).max())
    ok &= len(g) == len(ris["B"][2]) and bool((g.giorno.to_numpy() == ris["B"][2].index.to_numpy()).all()) and scarto < 1e-12
    w = leggi("settimane_B.csv.gz")
    mie = t.settimane_di(ris["B"][2])
    ok &= len(w) == len(mie) and float(np.abs(w.netto.to_numpy() - mie.to_numpy()).max()) < 1e-12
    print(f"parità 1 serie giornaliera B: {len(g)} giorni, scarto massimo {scarto:.1e}; con uscita al livello: netto "
          f"{ris['B_al_livello'][1]['finale'] - 1:+.4f}")
    print("PARITÀ 1:", "identico" if ok else "DIVERSO")
    piena = tabella(ris["B"][0])

    # 2) un pezzo dello sviluppo trattato come il periodo chiuso: rincorsa il 31 dicembre 2022 (il taglio chiesto) e il 19 maggio 2021, un
    # giorno di crollo con molte entrate, perché il confine blocchi davvero qualcosa
    for rincorsa, primo_lunedi in ((sc.giorno(2022, 12, 31), sc.giorno(2023, 1, 2)), (sc.giorno(2021, 5, 19), sc.giorno(2021, 5, 24))):
        _pezzo(piena, rincorsa, primo_lunedi, fine)


def _pezzo(piena, d0, primo_lunedi, fine):
    configura(d0, fine, vault.pannello_sviluppo, DATI_SVILUPPO, tuple(range(int(sc.data(d0 + 1)[:4]), 2025)),
              (primo_lunedi, sc.giorno(2024, 12, 23)))
    ris2, _ = esegui()
    pezzo = tabella(ris2["B"][0])
    via = (d0 + 1) * 1440
    prima_del_via = piena[(piena.entrata_utc_minuto >= via - t.BLOCCO_24H) & (piena.entrata_utc_minuto < via)]
    del_taglio = piena[piena.entrata_utc_minuto >= via]
    A = set(zip(del_taglio.entrata_utc_minuto, del_taglio.moneta))
    B = set(zip(pezzo.entrata_utc_minuto, pezzo.moneta))
    print(f"parità 2, dal {sc.data(d0 + 1)}: entrate nella prova {len(A)}, nel pezzo {len(B)}, comuni {len(A & B)}, solo nella prova "
          f"{len(A - B)}, solo nel pezzo {len(B - A)}; entrate della prova nelle 24 ore prima del via: {len(prima_del_via)}")

    def quando(m):
        return str(pd.Timestamp(int(m) * 60, unit="s"))[:16]

    def blocco_24h(T, m, s):
        x = T[(T.moneta == s) & (T.entrata_utc_minuto < m) & (T.entrata_utc_minuto > m - t.BLOCCO_24H)]
        return None if x.empty else int(x.entrata_utc_minuto.iloc[-1])

    def pieni(T, m):
        return int(((T.entrata_utc_minuto < m) & (T.uscita_utc_minuto >= m)).sum())

    spiegate = 0
    diverse = sorted([(m, s, "pezzo") for m, s in B - A] + [(m, s, "prova") for m, s in A - B])
    for m, s, dove in diverse:
        altra = piena if dove == "pezzo" else pezzo          # il conto in cui l'entrata NON c'è: là si cerca il blocco
        b24, n = blocco_24h(altra, m, s), pieni(altra, m)
        if b24 is not None and (b24 < via or (b24, s) in (A ^ B)):
            origine = "entrata di prima del via" if b24 < via else "entrata anch'essa diversa, a catena"
            perche = f"bloccata dalle 24 ore nell'altro conto ({origine}, del {quando(b24)})"
            spiegate += 1
        elif n >= t.POSTI:
            perche = f"nell'altro conto i {t.POSTI} posti erano pieni ({n})"
            spiegate += 1
        else:
            perche = "NON SPIEGATA"
        print(f"  solo {'nel pezzo' if dove == 'pezzo' else 'nella prova'}: {s} {quando(m)} -> {perche}")
    print(f"parità 2, dal {sc.data(d0 + 1)}: diverse {len(diverse)}, spiegate {spiegate}")


if __name__ == "__main__":
    comando = {"parita": parita, "scarico": scarico, "funding": funding, "copertura": copertura, "calcola": calcola}[sys.argv[1]]
    comando()
