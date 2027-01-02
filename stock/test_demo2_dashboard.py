"""Test di stock/demo2_dashboard.py, senza rete: i file del giro sono finti."""
from __future__ import annotations

import json
from datetime import date

import pytest

from stock import demo2_dashboard as D
from stock.demo2 import esegui as E

CHIUSE_VERE = dict(E.CHIUSE)


@pytest.fixture(autouse=True)
def solo_la_56_chiusa(monkeypatch):
    """I test scritti prima del 31/12/2026 hanno la 88 aperta; quelli in fondo («chiusa anche la 88») usano E.CHIUSE vero."""
    monkeypatch.setattr(E, "CHIUSE", {"56-incertezza": "2026-12-23"})


def _giro_finto(cartella, prezzo_spy=600.0):
    """Lo stato dopo il giro del 18/12/2026: la 20 e la 50 comprano SPY, le altre restano in contanti; la 56 ha deciso il 18/12."""
    q20, q50 = 16.0, 15.0
    parti = {s: {"simbolo": x, "capitale_iniziale": 10_000.0, "contanti": 10_000.0, "quote": 0.0} for s, x in E.STRATEGIE.items()}
    parti["20-vigilia"].update(contanti=10_000.0 - q20 * 599.0, quote=q20)
    parti["50-VIX9D"].update(contanti=10_000.0 - q50 * 599.0, quote=q50)
    stato = {"parti": parti, "pesi": {"20-vigilia": 1.0, "50-VIX9D": 1.0, "56-incertezza": 0.0, "88-IEF-fine-mese": 0.0, "96-volatilità": 0.0},
             "decisioni_56": {"2026-12-18": {"peso": 0.0}}, "giri": {"2026-12-18": {}}, "in_volo": {}}
    (cartella / "stato.json").write_text(json.dumps(stato), encoding="utf-8")
    righe = [
        {"data": "2026-12-18", "ora_ny": "15:41:02", "simbolo": "SPY", "pesi": "20=1|50=1|56=0|96=0 ferma", "ordine": "buy 31",
         "prezzo_riferimento": "598.5", "prezzo_eseguito": "599.0", "quantita_eseguita": "31", "stato": "filled", "valore_conto": "100000.00",
         "chiusura_del_giorno": f"{prezzo_spy}"},
        {"data": "2026-12-18", "ora_ny": "15:41:02", "simbolo": "IEF", "pesi": "88=0", "ordine": "nessuno", "prezzo_riferimento": "95.1",
         "stato": "nessun ordine: posizione gia' giusta", "valore_conto": "100000.00"},
    ]
    E.scrivi_giornale(righe, cartella / "giornale.csv")


def test_prima_del_primo_giro(tmp_path):
    d = D.costruisci(tmp_path, oggi=date(2026, 12, 18))
    assert d["primo_giro"] and d["messaggio"] and d["ordini"] == []
    per = {p["numero"]: p for p in d["parti"]}
    assert set(per) == {20, 50, 56, 88, 96}
    assert all(p["partenza"] == 10_000 and p["valore"] is None and not p["dentro"] for p in per.values())
    # le date dalle funzioni del paper e del demo
    assert per[20]["prossima"]["data"] == "2026-12-18" and "4/1/2027" in per[20]["prossima"]["testo"]
    assert "dall'8/1/2027 al 25/1/2027" in per[20]["prossima"]["testo"]
    assert per[88]["prossima"]["data"] == "2026-12-28" and "31/12/2026" in per[88]["prossima"]["testo"]
    assert per[96]["prossima"]["data"] == "2026-12-21"
    assert per[56]["chiusa"] == "2026-12-23" and "Chiusa da te il 23/12/2026" in per[56]["prossima"]["testo"] and per[20]["chiusa"] is None
    assert per[50]["prossima"]["data"] == "2026-12-18"
    assert "—" not in json.dumps(d, ensure_ascii=False)


def test_dopo_un_giro(tmp_path):
    _giro_finto(tmp_path)
    d = D.costruisci(tmp_path, oggi=date(2026, 12, 19))
    assert not d["primo_giro"] and d["ultimo_giro"] == "2026-12-18" and d["prossimo_giro"] == "2026-12-21"
    per = {p["numero"]: p for p in d["parti"]}
    assert per[20]["dentro"] and per[20]["quote"] == 16.0
    assert per[20]["valore"] == round(10_000 - 16 * 599 + 16 * 600, 2) and per[20]["guadagno"] == 16.0
    assert not per[56]["dentro"] and per[56]["valore"] == 10_000 and per[56]["guadagno"] == 0
    assert per[96]["ferma"] and not per[20]["ferma"]
    assert per[20]["prossima"]["testo"].startswith("Tiene lo SPY fino al 4/1/2027")
    assert per[56]["prossima"]["data"] is None and "non compra più" in per[56]["prossima"]["testo"]
    assert per[96]["prossima"]["data"] == "2026-12-21"              # decisione del 18/12 eseguita al giro dopo
    somma = sum(p["valore"] for p in d["parti"] if p["numero"] != 56)       # la 56 è chiusa e vuota: fuori dal totale
    assert d["conto"]["parti"] == round(somma, 2) and d["conto"]["quante"] == 4 and d["conto"]["partenza_parti"] == 40_000
    assert d["ordini"] == [{"data": "2026-12-18", "ora_ny": "15:41", "simbolo": "SPY", "lato": "compra", "quantita": 31.0, "prezzo": 599.0,
                            "stato": "eseguito"}]


def test_dopo_l_uscita_della_20(tmp_path):
    d = D.prossima_mossa("20-vigilia", date(2027, 1, 5), {})
    assert d["data"] == "2027-01-08" and d["testo"].startswith("Compra lo SPY alle 15:40 dell'8/1/2027")
    d = D.prossima_mossa("96-volatilità", date(2026, 12, 22), {})
    assert d["data"] == "2027-01-04"                                 # decide il 31/12, il 1/1 è festa


def test_prestito_e_parti_uguali(tmp_path):
    """22/12/2026: a leva 2 la pagina dice quanto è investito e quanto è in prestito, e spiega le parti con gli stessi numeri."""
    _giro_finto(tmp_path)
    f = tmp_path / "stato.json"
    stato = json.loads(f.read_text(encoding="utf-8"))
    for s in ("20-vigilia", "50-VIX9D"):
        stato["parti"][s].update(contanti=-9_968.0, quote=33.28)
    f.write_text(json.dumps(stato), encoding="utf-8")
    per = {p["numero"]: p for p in D.costruisci(tmp_path, oggi=date(2026, 12, 19))["parti"]}
    assert per[20]["investito"] == round(33.28 * 600, 2) and per[20]["prestito"] == 9_968.0
    assert per[20]["valore"] == round(per[20]["investito"] - per[20]["prestito"], 2)
    assert per[20]["uguale_a"] == [50] and per[50]["uguale_a"] == [20]
    assert per[88]["uguale_a"] == [] and per[88]["prestito"] == 0 and per[88]["investito"] is None


def test_la_13_a_tavolino(tmp_path):
    f = tmp_path / "paper.csv"
    assert D.tavolino_13(f) is None
    testa = "data,linea,tipo,quota,lordo,costi,rendimento_netto,valore\n"
    f.write_text(testa + "2026-12-18,SPY,giorno,,,,0.05,105\n2026-12-18,13-notte,partenza,,,,,100.0\n2026-12-21,SPY,giorno,,,,0.01,106.05\n"
                 "2026-12-21,13-notte,giorno,,,,0.02,102.0\n2026-12-21,13-notte+1pb,giorno,,,,0.01,101.0\n", encoding="utf-8")
    t = D.tavolino_13(f)
    assert t["valore"] == 10_200 and t["guadagno_pct"] == 2.0 and t["spy_pct"] == 1.0 and t["notti"] == 1 and t["dal"] == "2026-12-18"
    assert [x["chiave"] for x in D.tavolino(f)] == ["13-notte"]              # senza righe la scheda a leva 2 non c'è
    with f.open("a", encoding="utf-8") as h:
        h.write("2026-12-18,13-notte-L2,partenza,,,,,100.0\n2026-12-21,13-notte-L2,giorno,,,,0.04,104.0\n")
    a, b = D.tavolino(f)
    assert (a["leva"], b["leva"]) == (1, 2) and b["valore"] == 10_400 and b["guadagno_pct"] == 4.0 and b["spy_pct"] == a["spy_pct"]


def test_borsa_corta_del_24_dicembre(tmp_path):
    """Revisione del 22/12/2026, Medio 1: il giro a borsa chiusa del 24/12 scrive righe con la data del 28/12; la pagina non le usa."""
    _giro_finto(tmp_path)
    righe = E.leggi_giornale(tmp_path / "giornale.csv")
    for sim in ("SPY", "IEF"):
        righe.append({"data": "2026-12-28", "ora_ny": "15:32:10", "simbolo": sim, "pesi": "20=1|50=1 ferma" if sim == "SPY" else "88=1 ferma",
                      "ordine": "nessuno", "prezzo_riferimento": "610.0", "valore_conto": "1.00",
                      "stato": "nessun ordine: mercato chiuso; mancano 5787.5 minuti alla chiusura (serve fra 5 e 30)"})
    E.scrivi_giornale(righe, tmp_path / "giornale.csv")
    d = D.costruisci(tmp_path, oggi=date(2026, 12, 24))
    per = {p["numero"]: p for p in d["parti"]}
    assert d["ultimo_giro"] == "2026-12-18" and d["prossimo_giro"] == "2026-12-28" and d["conto"]["valore"] == 100_000
    assert not per[88]["ferma"] and per[88]["prossima"]["testo"].startswith("Compra l'IEF alle 15:40 del 28/12/2026")
    assert per[20]["prezzo"] == 600.0


def test_contanti_e_interessi_del_gruppo(tmp_path):
    """Medio 2: i contanti sono quelli veri del conto; l'interesse si paga sul debito delle parti messe insieme."""
    _giro_finto(tmp_path)
    f = tmp_path / "stato.json"
    stato = json.loads(f.read_text(encoding="utf-8"))
    stato["capitale_iniziale_conto"] = 100_000.0
    for s in ("20-vigilia", "50-VIX9D", "56-incertezza"):
        stato["parti"][s].update(contanti=-9_957.05, quote=27.359)
    f.write_text(json.dumps(stato), encoding="utf-8")
    c = D.costruisci(tmp_path, oggi=date(2026, 12, 19))["conto"]
    assert c["contanti"] == round(50_000 + 20_000 - 3 * 9_957.05, 2) and c["debito_parti"] == round(3 * 9_957.05 - 20_000, 2)
    assert c["interessi_al_giorno"] == round(c["debito_parti"] * 0.0675 / 360, 2) == 1.85


def test_confronto_con_lo_spy(tmp_path):
    _giro_finto(tmp_path, prezzo_spy=605.0)
    d = D.costruisci(tmp_path, oggi=date(2026, 12, 19))
    assert d["conto"]["spy"] == {"pct": round((605 / 599 - 1) * 100, 2), "dal": "2026-12-18", "al": "2026-12-18"}
    vuota = tmp_path / "vuota"
    vuota.mkdir()
    assert D.costruisci(vuota, oggi=date(2026, 12, 18))["conto"]["spy"] is None


def test_passato_alla_leva_del_demo():
    assert set(D.passato()) == {20, 50, 56, 88, 96}                           # dal 2/1/2027 nessuna aperta: niente «insieme»
    p = D.passato(gruppo=(20,))                                               # com'era dal 31/12/2026, con la sola 20
    assert set(p) == {20, 50, 56, 88, 96, "insieme"} and all([r["periodo"] for r in v] == ["2016-2024", "2025-2026"] for v in p.values())
    assert p[20][0]["annuo"] == 16.8 and p[20][0]["spy_annuo"] == 14.4 and p[20][0]["rende_piu"] and p[20][0]["discesa_non_peggiore"]
    assert not p[88][0]["rende_piu"] and not p[56][0]["discesa_non_peggiore"]
    assert D.passato(leva=9) == {}
    assert p["insieme"] == p[20] and D.passato(gruppo=(20, 50, 96))["insieme"][0]["annuo"] == 18.0                    # una strategia sola: il gruppo è lei
    assert "insieme" not in D.passato(gruppo=())


def test_la_56_conta_finche_ha_quote():
    d = D.costruisci(D.CARTELLA_DEMO2, oggi=date(2026, 12, 23))
    per = {p["numero"]: p for p in d["parti"]}
    if per[56]["dentro"]:                                                      # lo stato salvato è quello consegnato alla macchina il 23/12
        assert d["conto"]["quante"] == 5 and "vende tutto al prossimo giro" in per[56]["prossima"]["testo"]


def test_chiuse_50_88_96(tmp_path, monkeypatch):
    """Le spente del 31/12/2026: la scheda resta e lo dice; finché una ha quote conta, da vuota esce dal totale. La 50 qui ha ancora il suo SPY."""
    monkeypatch.setattr(E, "CHIUSE", {k: v for k, v in CHIUSE_VERE.items() if k != "20-vigilia"})
    _giro_finto(tmp_path)
    d = D.costruisci(tmp_path, oggi=date(2026, 12, 31))
    per = {p["numero"]: p for p in d["parti"]}
    assert set(per) == {20, 50, 56, 88, 96} and per[88]["chiusa"] == "2026-12-31" and per[88]["prossima"]["data"] is None
    assert "Chiusa da te il 31/12/2026" in per[88]["prossima"]["testo"] and "non compra più" in per[88]["prossima"]["testo"]
    assert "vende tutto al prossimo giro" in per[50]["prossima"]["testo"] and per[96]["chiusa"] == "2026-12-31" and per[20]["chiusa"] is None
    assert d["conto"]["quante"] == 2 and d["conto"]["partenza_parti"] == 20_000 and D.passato(gruppo=(20,))["insieme"][0]["annuo"] == 16.8
    f = tmp_path / "stato.json"
    stato = json.loads(f.read_text(encoding="utf-8"))
    stato["parti"]["88-IEF-fine-mese"].update(contanti=-9_970.0, quote=210.0)
    f.write_text(json.dumps(stato), encoding="utf-8")
    d = D.costruisci(tmp_path, oggi=date(2026, 12, 31))
    ief = next(p for p in d["parti"] if p["numero"] == 88)
    assert d["conto"]["quante"] == 3 and "vende tutto al prossimo giro" in ief["prossima"]["testo"]


def test_tutte_chiuse_la_pagina_regge(tmp_path, monkeypatch):
    """Dal 2/1/2027 è spenta anche la 20: finché le parti hanno quote contano, da vuote il totale è zero strategie; le schede restano."""
    assert set(CHIUSE_VERE) == set(E.STRATEGIE)
    monkeypatch.setattr(E, "CHIUSE", {k: "2026-12-31" for k in E.STRATEGIE})
    _giro_finto(tmp_path)
    assert D.costruisci(tmp_path, oggi=date(2026, 12, 31))["conto"]["quante"] == 2                                  # la 20 e la 50 hanno ancora SPY
    f = tmp_path / "stato.json"
    stato = json.loads(f.read_text(encoding="utf-8"))
    for p in stato["parti"].values():
        p.update(contanti=9_950.0, quote=0.0)
    f.write_text(json.dumps(stato), encoding="utf-8")
    d = D.costruisci(tmp_path, oggi=date(2027, 1, 5))
    assert d["conto"]["quante"] == 0 and d["conto"]["parti"] == 0 and d["conto"]["debito_parti"] == 0
    assert all("non compra più" in p["prossima"]["testo"] and p["valore"] == 9_950.0 for p in d["parti"])


def test_le_strategie_accese_dicono_il_loro_anno_in_perdita():
    """2 gennaio 2027: il passato in dashboard parte dal 2021 e il proprietario credeva che la notte e la regola sul VIX non avessero mai perso. Ogni descrizione porta
    l'anno in perdita con il numero del confronto (stock/paper/confronto_spy.csv), e i mesi della notte hanno le commissioni dentro."""
    import csv
    import json
    from pathlib import Path
    radice = Path(__file__).resolve().parents[1]
    with open(radice / "stock" / "paper" / "confronto_spy.csv", encoding="utf-8") as h:
        righe = {(r["posto"], r["strategia"]): r for r in csv.DictReader(h)}
    elenco = (radice / "dashboard" / "app" / "components" / "stock" / "elenco.ts").read_text(encoding="utf-8")
    for chiave, anno in ((("demo 1", "La regola sul VIX"), "2018"), (("demo 2", "Le feste di borsa"), "2022"), (("paper", "La notte con il modello"), "2018")):
        r = righe[chiave]
        assert r["in_perdita"] == anno and f"il {anno} (−{abs(float(r[f'anno_{anno}'])) * 100:.1f}%)".replace(".", ",") in elenco, chiave
    mesi = json.loads((radice / "dashboard" / "app" / "data" / "azioni_mesi.json").read_text(encoding="utf-8"))["strategie"]

    def anno_di(linea: str, a: int) -> float:
        p = 1.0
        for k, v in {**mesi[linea]["mesi"], **mesi[linea]["giorni"]}.items():
            p *= 1 + v if k.startswith(str(a)) else 1
        return p - 1
    notte = righe[("paper", "La notte con il modello")]
    assert all(abs(anno_di("176-notte", a) - float(notte[f"anno_{a}"])) < 1e-3 for a in range(2021, 2027))
    assert f"il 2022 (−{abs(anno_di('224-insieme', 2022)) * 100:.1f}%)".replace(".", ",") in elenco


def test_la_pagina_conta_i_soldi_fermi_nel_fondo(tmp_path):
    """2 gennaio 2027: senza il fondo il valore della parte sembrerebbe crollato a pochi dollari."""
    parti = {x: {"simbolo": y, "capitale_iniziale": 10_000.0, "contanti": 10_000.0, "quote": 0.0} for x, y in E.STRATEGIE.items()}
    parti["20-vigilia"].update(contanti=10.0, fermi=83.25)
    E.scrivi_stato({"parti": parti, "pesi": {"20-vigilia": 0.0}, "giri": {"2027-01-04": {}}, "capitale_iniziale_conto": 100_000.0}, tmp_path / E.F_STATO.name)
    righe = [{"data": "2027-01-04", "ora_ny": "15:43:00", "simbolo": x, "pesi": "20=0", "ordine": o, "stato": "filled", "prezzo_riferimento": p, "prezzo_eseguito": p,
              "quantita_eseguita": q, "valore_conto": "100000"} for x, o, p, q in (("SPY", "sell 40", "500.0", "40"), ("BOXX", "buy 83.25", "120.0", "83.25"))]
    E.scrivi_giornale(righe, tmp_path / E.F_GIORNALE.name)
    d = D.costruisci(tmp_path, oggi=date(2027, 1, 5))
    p = next(x for x in d["parti"] if x["numero"] == 20)
    assert p["valore"] == 10_000.0 and not p["dentro"] and p["fondo"] == {"simbolo": "BOXX", "quote": 83.25, "valore": 9_990.0} and p["prestito"] == 0
    assert "BOXX" in p["prossima"]["regola"] and [o["simbolo"] for o in d["ordini"]] == ["BOXX", "SPY"]
    assert all(x["fondo"] is None for x in d["parti"] if x["numero"] != 20)
