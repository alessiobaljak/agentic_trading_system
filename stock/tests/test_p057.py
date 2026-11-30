"""Le parti nuove della prova 57 (il rimbalzo solo senza notizie): la finestra delle notizie delle 5 sedute (bordi al secondo, ora legale
di New York, chiusure anticipate, una finestra per titolo), le notizie con molti simboli e i non membri, il rendimento della settimana
della prova 11, la scelta dei 20 senza notizie e con notizie (parità, meno di 40), le decisioni settimanali, e il programma intero su dati
finti piccoli (senza le chiavi di Alpaca, senza prezzi e senza notizie vere)."""
import shutil
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from stock.prove import p001, p057

NY = ZoneInfo("America/New_York")


def notizie(*righe) -> pd.DataFrame:
    """Notizie finte: (istante, simboli)."""
    return pd.DataFrame({"creata": pd.to_datetime([t for t, _ in righe], utc=True), "simboli": [list(s) for _, s in righe]})


def utc(*x) -> datetime:
    return datetime(*x, tzinfo=UTC)


# --- la finestra delle notizie ---------------------------------------------------------------------------------------------------------
def test_la_chiusura_con_l_ora_legale_e_le_chiusure_anticipate():
    assert p057.chiusura(date(2016, 3, 11)).astimezone(UTC) == utc(2016, 3, 11, 21)      # d'inverno le 16:00 sono le 21:00 UTC
    assert p057.chiusura(date(2016, 3, 18)).astimezone(UTC) == utc(2016, 3, 18, 20)      # dopo il 13 marzo 2016: le 20:00
    assert p057.chiusura(date(2016, 11, 4)).astimezone(UTC) == utc(2016, 11, 4, 20)      # prima del 6 novembre: ancora le 20:00
    venerdi_nero = {date(2016, 11, 25): pd.Timestamp("2016-11-25 13:00", tz=NY)}
    assert p057.chiusura(date(2016, 11, 25), venerdi_nero).astimezone(UTC) == utc(2016, 11, 25, 18)   # chiusura anticipata
    assert p057.chiusura(date(2016, 11, 25)).astimezone(UTC) == utc(2016, 11, 25, 21)    # senza calendario: le 16:00
    with pytest.raises(ValueError):
        p057._ns(datetime(2016, 1, 4, 16))  # noqa: DTZ001 — un istante senza fuso orario: errore


def test_i_bordi_della_finestra_al_secondo_con_l_ora_legale():
    # decisione venerdì 18 marzo 2016 (ora legale), sesta seduta prima venerdì 11 marzo (ora solare): il cambio è il 13 marzo
    righe = [(utc(2016, 3, 11, 20, 59, 59), ["A"]),         # prima della chiusura dell'11: fuori
             (utc(2016, 3, 11, 21), ["B"]),                 # la chiusura dell'11: esclusa
             (utc(2016, 3, 11, 21, 0, 1), ["C"]),           # un secondo dopo: dentro
             (utc(2016, 3, 18, 20), ["D"]),                 # la chiusura della decisione: compresa
             (utc(2016, 3, 18, 20, 0, 1), ["E"]),           # un secondo dopo: futuro
             (utc(2016, 3, 18, 20, 30), ["F"]),             # le 15:30 dell'ora solare, ma è ora legale: dopo la chiusura, futuro
             (utc(2016, 3, 14, 2), ["G"]),                  # la notte fra domenica e lunedì: dentro
             (utc(2016, 3, 11, 20, 30), ["H"])]             # le 15:30 di New York dell'11: prima della chiusura, fuori
    tempi = p057.indice_notizie(notizie(*righe))
    inizio, fine = p057.chiusura(date(2016, 3, 11)), p057.chiusura(date(2016, 3, 18))
    assert p057.con_notizie(tempi, "ABCDEFGH", inizio, fine) == {"C", "D", "G"}
    # la chiusura anticipata del venerdì dopo il Ringraziamento: 13:00 di New York = 18:00 UTC
    cal = {date(2016, 11, 25): pd.Timestamp("2016-11-25 13:00", tz=NY)}
    t = p057.indice_notizie(notizie((utc(2016, 11, 25, 18), ["A"]), (utc(2016, 11, 25, 18, 0, 1), ["B"])))
    i0, f0 = p057.chiusura(date(2016, 11, 18), cal), p057.chiusura(date(2016, 11, 25), cal)
    assert p057.con_notizie(t, ["A", "B"], i0, f0) == {"A"}
    assert p057.con_notizie(t, ["A", "B"], i0, p057.chiusura(date(2016, 11, 25))) == {"A", "B"}   # con le 16:00 entrerebbe anche B


def test_il_calendario_di_alpaca_da_l_ora_di_chiusura(monkeypatch):
    from stock.dati import alpaca
    j = pd.DataFrame({"date": ["2016-11-23", "2016-11-25", "2016-11-28", "2025-01-02"], "open": ["09:30"] * 4,
                      "close": ["16:00", "13:00", "16:00", "16:00"]})

    def calendario(inizio, fine):                    # come `alpaca.calendario`, senza la rete
        df = j[(j["date"] >= inizio) & (j["date"] <= fine)].copy()
        df["data"] = pd.to_datetime(df["date"]).dt.date
        df["apertura"] = pd.to_datetime(df["date"] + " " + df["open"]).dt.tz_localize(NY)
        df["chiusura"] = pd.to_datetime(df["date"] + " " + df["close"]).dt.tz_localize(NY)
        return df.set_index("data")[["apertura", "chiusura"]]

    monkeypatch.setattr(alpaca, "calendario", calendario)
    giorni, chiusure, fonte = p057.giorni_di_borsa(False)
    assert giorni == [date(2016, 11, 23), date(2016, 11, 25), date(2016, 11, 28)] and fonte == "il calendario di Alpaca"
    assert p057.chiusura(date(2016, 11, 25), chiusure).astimezone(UTC) == utc(2016, 11, 25, 18)
    assert p057.chiusura(date(2016, 11, 28), chiusure).astimezone(UTC) == utc(2016, 11, 28, 21)


def test_una_finestra_per_titolo():
    # B ha un buco nei prezzi: la sua sesta chiusura è il 10 marzo, e la notizia del 10 sera conta solo per lui
    tempi = p057.indice_notizie(notizie((utc(2016, 3, 10, 22), ["A", "B"])))
    inizi = {"A": p057.chiusura(date(2016, 3, 11)), "B": p057.chiusura(date(2016, 3, 10))}
    assert p057.con_notizie(tempi, ["A", "B"], inizi, p057.chiusura(date(2016, 3, 18))) == {"B"}


def test_notizie_con_molti_simboli_e_i_non_membri():
    tanti = ["A", "B"] + [f"X{i:02d}" for i in range(28)]                       # 30 simboli, 2 soli membri
    righe = [(utc(2017, 6, 7, 15), tanti), (utc(2017, 6, 7, 15), ["FUORI"]), (utc(2017, 6, 8, 15), ["C", "C", "FUORI"]),
             (utc(2017, 6, 8, 16), []), (utc(2017, 6, 8, 17), ["D"])]
    tempi = p057.indice_notizie(notizie(*righe))
    assert set(tempi) == {"A", "B", "C", "D", "FUORI"} | {f"X{i:02d}" for i in range(28)}
    assert len(tempi["C"]) == 2 and list(tempi["C"]) == sorted(tempi["C"])     # il simbolo ripetuto: una riga in più, nessun danno
    membri = ["A", "B", "C", "E"]
    i, f = p057.chiusura(date(2017, 6, 2)), p057.chiusura(date(2017, 6, 9))
    assert p057.con_notizie(tempi, membri, i, f) == {"A", "B", "C"}            # tutti i membri di una notizia con 30 simboli
    assert "FUORI" not in p057.con_notizie(tempi, membri, i, f)                # un non membro non entra mai
    assert set(p057.indice_notizie(notizie(*righe), universo=membri)) == {"A", "B", "C"}   # l'universo serve solo alla memoria


# --- il rendimento e la scelta ---------------------------------------------------------------------------------------------------------
def test_il_rendimento_della_settimana_come_la_prova_11():
    giorni = [d.date() for d in pd.bdate_range("2017-05-01", "2017-05-19")]
    rett = pd.Series(np.arange(100.0, 100.0 + len(giorni)), index=pd.Index(giorni))
    r, d0 = p057.rendimento_della_settimana(rett, date(2017, 5, 12))
    assert d0 == date(2017, 5, 5) and r == pytest.approx(109 / 104 - 1)          # 6 chiusure: dal venerdì prima
    assert p057.rendimento_della_settimana(rett, date(2017, 5, 5)) is None       # 5 chiusure soltanto
    assert p057.rendimento_della_settimana(rett, date(2017, 5, 13)) is None      # niente barra il giorno della decisione
    buco = rett.drop(date(2017, 5, 10))
    r, d0 = p057.rendimento_della_settimana(buco, date(2017, 5, 12))
    assert d0 == date(2017, 5, 4) and r == pytest.approx(109 / 103 - 1)          # le ultime 6 chiusure del titolo
    assert p057.rendimento_della_settimana(rett.astype(float).where(rett != 104, np.nan), date(2017, 5, 12)) is None
    doppio = pd.concat([rett, rett.iloc[[11]] + 1]).sort_index(kind="stable")    # il 16 maggio due volte: nessun errore, e come
    x = rett.loc[:date(2017, 5, 16)]                                             # `loc[:giorno]` della prova 11 (l'ultima barra, 6
    x = pd.concat([x, x.iloc[[-1]] + 1])                                         # righe all'indietro)
    assert p057.rendimento_della_settimana(doppio, date(2017, 5, 16)) == (pytest.approx(x.iloc[-1] / x.iloc[-6] - 1), x.index[-6])


def test_la_scelta_dei_20_senza_e_con_notizie():
    nomi = [f"T{i:03d}" for i in range(100)]
    r = {s: -0.001 * i for i, s in enumerate(nomi)}                             # T099 il più sceso
    con = set(nomi[50:])                                                         # la metà più scesa ha le notizie
    senza = p057.scelta_senza_notizie(r, nomi, con)
    assert senza == sorted(nomi[30:50])                                          # i 20 più scesi fra quelli senza notizie
    assert p057.scelta_con_notizie(r, nomi, con) == sorted(nomi[80:])            # i 20 più scesi fra quelli con notizie
    # i non membri non si scelgono anche se sono scesi di più; i membri senza il rendimento non si contano
    r2 = {**r, "FUORI": -1.0}
    assert p057.scelta_senza_notizie(r2, nomi, con) == senza
    assert "FUORI" not in p057.scelta_senza_notizie(r2, nomi + ["SENZA"], con)


def test_meno_di_40_niente_e_le_parita():
    nomi = [f"T{i:03d}" for i in range(60)]
    r = {s: float(i) for i, s in enumerate(nomi)}
    assert p057.scelta_senza_notizie(r, nomi, nomi[:21]) == []                  # 39 senza notizie: niente
    assert p057.scelta_senza_notizie(r, nomi, nomi[:20]) == nomi[20:40]          # 40: i 20 più bassi
    assert p057.scelta_con_notizie(r, nomi, nomi[:39]) == []                     # 39 con notizie: niente
    assert len(p057.scelta_con_notizie(r, nomi, nomi[:40])) == 20
    # chi non ha il rendimento non conta fra i 40: 41 membri senza notizie, uno senza il rendimento
    r3 = {s: v for s, v in r.items() if s != "T059"}
    assert p057.scelta_senza_notizie(r3, nomi, nomi[:19]) == nomi[19:39]
    assert p057.scelta_senza_notizie(r3, nomi, nomi[:20]) == []
    # parità proprio sul bordo dei 20: vale l'ordine alfabetico
    v = {s: float(i) for i, s in enumerate(nomi)}
    v.update({"T019": 18.5, "T045": 18.5})
    assert p057.piu_scesi(v, nomi) == sorted(nomi[:19] + ["T019"]) and "T045" not in p057.piu_scesi(v, nomi)
    v2 = {s: 0.0 for s in nomi}                                                  # tutti uguali: i primi 20 in ordine alfabetico
    assert p057.piu_scesi(v2, nomi) == nomi[:20]
    assert p057.piu_scesi({**v2, "T005": float("nan")}, nomi) == [s for s in nomi[:21] if s != "T005"]


def test_le_decisioni_settimanali():
    giorni = [d.date() for d in pd.bdate_range("2016-03-14", "2016-04-05") if d.date() != date(2016, 3, 25)]   # venerdì santo
    dec = p057.decisioni_settimanali(giorni, date(2016, 3, 1), date(2016, 12, 31))
    assert dec == [date(2016, 3, 18), date(2016, 3, 24), date(2016, 4, 1)]       # giovedì prima del venerdì santo; l'ultima settimana no
    assert p057.decisioni_settimanali(giorni, date(2016, 3, 19), date(2016, 3, 31)) == [date(2016, 3, 24)]
    # fine 2024: la settimana del 30-31 dicembre continua nel 2025, nessuna decisione lì
    fine = [d.date() for d in pd.bdate_range("2024-12-16", "2024-12-31") if d.date() != date(2024, 12, 25)]
    assert p057.decisioni_settimanali(fine, date(2024, 1, 1))[-1] == date(2024, 12, 27)


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
GIORNI = [d.date() for d in pd.bdate_range("2015-11-02", "2024-12-31")]
FINI = sorted({max(d for d in GIORNI if (d.year, d.month) == (y, m)) for y in range(2016, 2025) for m in range(1, 13)})
N = 140


def _quota(venerdi: date) -> float:
    """La parte dei titoli con notizie nella settimana: 80% nel marzo 2018 (28 senza: niente), 10% nel settembre 2019 (14 con: niente
    nella lettura con le notizie), altrimenti 50%."""
    return 0.8 if (venerdi.year, venerdi.month) == (2018, 3) else 0.1 if (venerdi.year, venerdi.month) == (2019, 9) else 0.5


def _mondo(tutti_con_notizie: bool = False):
    """140 titoli: il rendimento di una settimana è uno scossone nuovo più −0,5 volte quello della settimana prima se quella settimana non
    ha avuto notizie, +0,5 volte se le ha avute (lo studio: senza notizie si torna indietro, con notizie si continua). NUOVO entra
    nell'indice a fine giugno 2020, non ha mai notizie e scende del 15% una settimana sì e una no; MANCA è membro ma senza prezzi; CORTO
    ha i prezzi solo dal 27 gennaio 2016; BUCO non ha la barra di mercoledì 10 maggio 2017."""
    rng = np.random.default_rng(57)
    nomi = [f"T{i:03d}" for i in range(N)]
    chiave = [d.isocalendar()[:2] for d in GIORNI]
    settimane = list(dict.fromkeys(chiave))
    w_di = np.array([settimane.index(k) for k in chiave])
    venerdi = [max(d for d, k in zip(GIORNI, chiave) if k == w) for w in settimane]
    con = np.zeros((N, len(settimane)), bool)
    for w, f in enumerate(venerdi):
        con[rng.choice(N, round((1.0 if tutti_con_notizie else _quota(f)) * N), replace=False), w] = True
    e = rng.normal(0, 0.04, (N, len(settimane)))
    R = np.zeros_like(e)
    for w in range(len(settimane)):
        R[:, w] = e[:, w] + (np.where(con[:, w - 1], 0.5, -0.5) * R[:, w - 1] if w else 0.0)
    giorni_w = np.bincount(w_di)
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in GIORNI]).tz_localize("UTC")

    def titolo(r_sett: np.ndarray, livello: float) -> tuple[pd.DataFrame, pd.Series]:
        close = livello * np.exp(np.cumsum(np.log1p(r_sett)[w_di] / giorni_w[w_di]))
        apertura = np.concatenate([[close[0]], close[:-1]]) * (1 + rng.normal(0, 0.001, len(GIORNI)))
        df = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.002, "low": np.minimum(apertura, close) * 0.998,
                           "close": close, "dividendo": 0.0, "frazionamento": 1.0}, index=t)
        return df, pd.Series(close, index=pd.Index(GIORNI))

    barre, rett = {}, {}
    for i, s in enumerate(nomi):
        barre[s], rett[s] = titolo(R[i], 20 + 60 * rng.random())
    barre["NUOVO"], rett["NUOVO"] = titolo(np.where(np.arange(len(settimane)) % 2 == 0, -0.15, 0.15 / 0.85), 50.0)
    barre["SPY"], rett["SPY"] = titolo(rng.normal(0.002, 0.02, len(settimane)), 200.0)
    corto = [k for k, d in enumerate(GIORNI) if d >= date(2016, 1, 27)]
    barre["CORTO"], rett["CORTO"] = barre["T000"].iloc[corto], rett["T000"].iloc[corto]
    buco = [k for k, d in enumerate(GIORNI) if d != date(2017, 5, 10)]
    barre["BUCO"], rett["BUCO"] = barre["T001"].iloc[buco], rett["T001"].iloc[buco]
    membri = {g: set(nomi) | {"MANCA", "CORTO", "BUCO"} | ({"NUOVO"} if g >= date(2020, 6, 30) else set()) for g in FINI}
    righe = []
    for w, f in enumerate(venerdi):
        if f < date(2016, 1, 4):
            continue
        quando = datetime(f.year, f.month, f.day, 15, tzinfo=UTC) - timedelta(days=2)       # il mercoledì, le 10 o le 11 di New York
        chi = [nomi[i] for i in np.flatnonzero(con[:, w])]
        for k in range(0, len(chi), 7):
            righe.append((quando, chi[k:k + 7] + ["FUORI"]))                  # notizie con 8 simboli, uno non membro
        righe.append((quando, ["MANCA", "FUORI"]))
    return membri, barre, rett, notizie(*righe)


def _prepara(barre, rett):
    def prepara(s, fino, tipo_raw, tipo_az):
        if s not in barre:
            raise FileNotFoundError(s)
        return barre[s], rett[s], []
    return prepara


def _finto(monkeypatch, tmp_path, mondo):
    membri, barre, rett, n = mondo
    spy = rett["SPY"]

    def spy_tra(simbolo, dal, al):
        x = spy[(spy.index >= dal) & (spy.index <= al)]
        return x.pct_change().dropna()

    monkeypatch.setattr(p057, "fine_mese", lambda: (FINI, membri))
    monkeypatch.setattr(p057, "scarica", lambda *a, **k: [])
    monkeypatch.setattr(p057, "prepara_titolo", _prepara(barre, rett))
    monkeypatch.setattr(p057, "carica_notizie", lambda finta=False, fini=None, membri=None: n)
    monkeypatch.setattr(p057, "giorni_di_borsa", lambda finta, rett_spy=None: (GIORNI, {}, "il calendario finto"))
    monkeypatch.setattr(p057, "comprare_e_tenere", spy_tra)
    monkeypatch.setattr(p057, "RISULTATI", tmp_path / "P057_risultati.md")
    tenuto = {}
    vera = p057.calcola
    monkeypatch.setattr(p057, "calcola", lambda finta=False: tenuto.setdefault("c", vera(finta)))
    return tenuto


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)                  # carica_serie e salva_serie: nella cartella finta
    tenuto = _finto(monkeypatch, tmp_path, _mondo())
    p057.main()

    c = tenuto["c"]
    venerdi = [d for d in GIORNI if d.weekday() == 4 and date(2016, 1, 29) <= d <= date(2024, 12, 27)]
    assert c["decisioni"] == venerdi                            # dal primo fine mese del file all'ultima settimana intera
    assert c["senza"] == ["MANCA (FileNotFoundError)"] and c["senza_prezzi"] == len(venerdi)
    assert c["senza_rendimento"] == 1                           # CORTO alla prima decisione: 3 chiusure
    assert c["buchi"] == 1                                      # BUCO il 12 maggio 2017: la sesta chiusura è il 4 maggio
    assert c["saltate_s"] == [d for d in venerdi if (d.year, d.month) == (2018, 3)]
    assert c["saltate_c"] == [d for d in venerdi if (d.year, d.month) == (2019, 9)]
    cont = pd.DataFrame(c["conteggi"], columns=["anno", "membri", "con_rendimento", "senza", "con"])
    normali = [k for k, d in enumerate(venerdi) if (d.year, d.month) not in {(2018, 3), (2019, 9)}]
    assert set(cont["con"].iloc[normali]) == {70}               # FUORI e MANCA non contano; CORTO, BUCO e NUOVO mai notizie
    settimane = sorted({d.isocalendar()[:2]: d for d in GIORNI}.items())          # (settimana, ultimo giorno di borsa)
    attese = sum(round(_quota(f) * N) + 1 for _, f in settimane if f >= date(2016, 1, 4))   # i titoli con notizie e MANCA
    assert c["notizie"]["menzioni di membri"] == attese and c["mai"] == ["BUCO", "CORTO", "NUOVO"]
    # NUOVO si sceglie solo da membro (dalla decisione del 3 luglio 2020), e allora nelle sue settimane in discesa
    con_nuovo = [g for g, x in c["elenchi_s"].items() if "NUOVO" in x]
    assert con_nuovo and min(con_nuovo) >= date(2020, 7, 3)
    assert all(len(x) in (0, 20) for x in c["elenchi_s"].values())
    xs = np.array([x for _, x in c["sett_s"]])
    xc = np.array([x for _, x in c["sett_c"]])
    assert len(xs) == len(venerdi) - 5 and len(xc) == len(venerdi) - 4
    assert xs.mean() > 0.01 and xc.mean() < -0.01               # il rimbalzo senza notizie e la continuazione con notizie, con il segno
    assert c["g"]["costi"].index.min() == date(2016, 2, 1)      # il primo ordine: il lunedì dopo il 29 gennaio 2016
    assert c["accanto"] is not None and not c["accanto"]["g"]["costi"].empty
    # in contanti nel marzo 2018: dal lunedì dopo il primo venerdì saltato al lunedì dopo l'ultimo nessun titolo in mano
    v = c["out"]["costi"].valore
    marzo = v[(v.index > date(2018, 3, 6)) & (v.index <= date(2018, 4, 2))]
    assert marzo.nunique() == 1
    testo = (tmp_path / "P057_risultati.md").read_text()
    assert "# Prova 57 — risultati" in testo and "**Esito da sola**" in testo and "Esito: " in testo
    assert "ambiguità chiuse così" in testo and "nan" not in testo.split("| | La strategia")[1]
    assert "La stessa regola con le notizie** (simulata" in testo and "Quanti membri senza notizie ogni settimana" in testo
    assert (tmp_path / "serie" / "P057_rimbalzo_senza_notizie.csv").exists() and (tmp_path / "serie" / "P057_miscela.csv").exists()
    assert not (tmp_path / "serie" / "P057_con_notizie.csv").exists()


def test_nessuna_settimana_con_le_posizioni_si_scrive_lo_stesso(tmp_path, monkeypatch):
    tenuto = _finto(monkeypatch, tmp_path, _mondo(tutti_con_notizie=True))
    p057.main()
    assert tenuto["c"]["g"] is None and len(tenuto["c"]["saltate_s"]) == len(tenuto["c"]["decisioni"])
    testo = (tmp_path / "P057_risultati.md").read_text()
    assert "Nessuna settimana con almeno 40 membri senza notizie" in testo and "Quanti membri senza notizie ogni settimana" in testo


def test_l_indice_dal_caricatore_delle_notizie(tmp_path, monkeypatch):
    from stock.dati import notizie as archivio_notizie
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for a, m in archivio_notizie.mesi(2016, 2024):
        f = archivio_notizie._file(a, m)
        f.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame({"id": [f"{a}{m}1", f"{a}{m}2"], "creata": [f"{a}-{m:02d}-03T14:00:00Z", f"{a}-{m:02d}-04T15:30:12.5Z"],
                      "simboli": ["AAPL MSFT", ""], "titolo": ["x", "y"], "riassunto": ["", "z"]}).to_csv(f, index=False, compression="gzip")
    tempi = p057.indice_notizie(p057.carica_notizie(), ["AAPL"])
    assert set(tempi) == {"AAPL"} and len(tempi["AAPL"]) == 108 and tempi["AAPL"].dtype == np.int64
    assert tempi["AAPL"][0] == pd.Timestamp("2016-01-03 14:00", tz="UTC").value
