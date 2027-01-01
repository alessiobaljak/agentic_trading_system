"""Comprare le monete che crollano da sole, nel paper (prova 348; bot/portafoglio/paper_crolli.py). Il mercato è finto: candele a 5 minuti scritte a mano."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from bot.portafoglio import paper_crolli as pc

RADICE = Path(__file__).resolve().parents[1]
K0 = 1798848000 // 300                                     # 2027-01-02 00:00 UTC, in candele
B = 50_000.0


class Mercato:
    """Binance finto: prezzi piatti, tranne le candele scritte in `candele[(moneta, k)]`; gli scambi singoli in `scambi[moneta]` = (secondo dentro la candela, prezzo, quantità)."""

    def __init__(self, monete=("AAA", "BBB", "CCC")):
        self.monete = [f"{x}USDT" for x in monete]
        self.ultimo_k = 0
        self.candele, self.scambi, self.tassi, self.giu, self.chiamate, self.prezzi = {}, {}, {}, set(), [], {s: 100.0 for s in self.monete} | {pc.BTC: B}

    def regole(self):
        f = lambda passo, minimo: [{"filterType": "PRICE_FILTER", "tickSize": "0.01"}, {"filterType": "LOT_SIZE", "stepSize": str(passo), "minQty": str(passo)}, {"filterType": "MIN_NOTIONAL", "notional": str(minimo)}]  # noqa: E731
        return {"symbols": [{"symbol": s, "quoteAsset": "USDT", "status": "TRADING", "underlyingType": "COIN", "contractType": "PERPETUAL", "filters": f(0.001 if s == pc.BTC else 0.01, 50 if s == pc.BTC else 5)}
                            for s in [pc.BTC, *self.monete]]}

    def mark(self):
        return [{"symbol": s, "markPrice": str(p)} for s, p in self.prezzi.items()]

    def candela(self, s, k):
        p = self.prezzi[s]
        return self.candele.get((s, k), (p, p, p, p))

    def molte(self, lavori):
        out = {}
        for chiave, percorso, q in lavori:
            self.chiamate.append(percorso)
            s = q["symbol"]
            if s in self.giu or percorso in self.giu:
                continue
            if percorso.endswith("klines") and q["interval"] == "1d":
                out[chiave] = [[0] * 7 + ["1000000"]] * 30
            elif percorso.endswith("klines") and q["interval"] == "5m":
                out[chiave] = [[k * 300_000, *map(str, self.candela(s, k))] for k in range(q["startTime"] // 300_000, (q["endTime"] + 1) // 300_000) if self.candela(s, k)]
            elif percorso.endswith("klines"):
                k = q["startTime"] // 300_000
                out[chiave] = [[q["startTime"] + i * 60_000, "0", "0", str(min((p for t, p, _ in self.scambi.get((s, k), [(0, self.candela(s, k)[2], 1e6)]) if i * 60 <= t < i * 60 + 60), default=1e9)), "0"] for i in range(5)]
            elif percorso.endswith("aggTrades"):
                k = q.get("startTime", self.ultimo_k * 300_000) // 300_000
                self.ultimo_k = k
                out[chiave] = [{"a": i, "T": k * 300_000 + int(t * 1000), "p": str(p), "q": str(n)} for i, (t, p, n) in enumerate(self.scambi.get((s, k), [(0, self.candela(s, k)[2], 1e6)]))
                               if (i >= q["fromId"] if "fromId" in q else k * 300_000 + t * 1000 >= q["startTime"])][:q["limit"]]
            elif percorso.endswith("fundingRate"):
                out[chiave] = [{"fundingTime": k * 300_000 + 3, "fundingRate": str(x)} for (m, k), x in self.tassi.items() if m == s and k * 300_000 >= q["startTime"]]
            else:
                raise AssertionError(percorso)
        return out


class Firebase:
    def __init__(self):
        self.dati, self.rotto = {}, False

    def set_rtdb(self, dove, valore):
        if self.rotto:
            return False
        json.dumps(valore)
        self.dati[dove] = valore
        return True


@pytest.fixture
def conto(tmp_path):
    (tmp_path / "acceso").write_text("")

    def nuovo(mercato, fb=None):
        c = pc.PaperCrolli(fb, mercato, tmp_path, tmp_path / "acceso")
        return c
    return nuovo


def ora(k):
    """Quaranta secondi dopo la fine della candela ``k``: a trenta è definitiva."""
    return (k + 1) * 300 + 40


def crolla(m, s, k, minimo=80.0, chiude=90.0):
    m.candele[(s, k)] = (100.0, 100.0, minimo, chiude)


def parti(c, k):
    c.tick(k * 300 + 5)                                    # la candela k è in corso: la prima intera è k + 1


def stato(c):
    return json.loads(c.file.read_text())


def test_compra_al_livello_vende_bitcoin_e_rivende_al_rapporto_di_prima(conto):
    m, fb = Mercato(), Firebase()
    c = conto(m, fb)
    parti(c, K0)
    crolla(m, "AAAUSDT", K0 + 5)
    m.candele[("AAAUSDT", K0 + 6)] = (90.0, 101.0, 89.0, 100.5)
    c.tick(ora(K0 + 5))
    p = stato(c)["aperte"][0]
    assert p["L"] == pytest.approx(88.0) and p["q"] == pytest.approx(1.13) and p["qb"] == pytest.approx(0.002) and p["sotto"] > p["q"] * p["L"]          # 100 × (1 − 12%); 100 USDT arrotondati al passo
    c.tick(ora(K0 + 6))
    s = stato(c)
    x = s["chiuse"][0]
    assert not s["aperte"] and (x["tipo"], x["px"]) == ("limite", pytest.approx(100.0))                                     # il rapporto di prima, non il massimo della candela
    netto = 1.13 * 12 - 1.13 * 88 * 0.0002 - 1.13 * 100 * 0.0002 - 2 * 0.002 * B * 0.0006
    assert s["realizzato"] == pytest.approx(netto) and fb.dati[f"{pc.RAMO}/casi/{x['id']}"]["netto"] == pytest.approx(netto, abs=1e-4)
    assert fb.dati[f"{pc.RAMO}/stato"]["equity"] == pytest.approx(1000 + netto, abs=0.01) and fb.dati[f"{pc.RAMO}/stato"]["pieni"] == 1.0


def test_se_scende_anche_il_bitcoin_l_ordine_scende_con_lui(conto):
    m = Mercato()
    c = conto(m)
    parti(c, K0)
    for k in range(K0 + 3, K0 + 9):                        # tutto il mercato giù del 15%, la moneta come il Bitcoin
        m.candele[(pc.BTC, k)] = (B * 0.85,) * 4
        m.candele[("AAAUSDT", k)] = (85.0, 85.0, 84.0, 85.0)
    c.tick(ora(K0 + 8))
    assert not stato(c)["aperte"] and not stato(c)["chiuse"]


def test_apre_gia_sotto_niente_ordine(conto):
    m = Mercato()
    c = conto(m)
    parti(c, K0)
    m.candele[("AAAUSDT", K0 + 3)] = (80.0, 82.0, 70.0, 81.0)
    c.tick(ora(K0 + 3))
    assert not stato(c)["aperte"]


def test_dopo_24_ore_esce_a_mercato_e_la_moneta_riposa_un_giorno(conto):
    m = Mercato()
    c = conto(m)
    parti(c, K0)
    crolla(m, "AAAUSDT", K0 + 2)
    for k in range(K0 + 3, K0 + 700):
        m.candele[("AAAUSDT", k)] = (90.0, 91.0, 70.0 if k in (K0 + 300, K0 + 600) else 89.0, 90.0)
    c.tick(ora(K0 + 2))
    c.tick(ora(K0 + 2 + 287))
    assert len(stato(c)["aperte"]) == 1
    c.tick(ora(K0 + 2 + 288))
    x = stato(c)["chiuse"][0]
    assert (x["tipo"], x["u"], x["px"]) == ("tempo", K0 + 290, 90.0)
    c.tick(ora(K0 + 300))
    assert not stato(c)["aperte"] and stato(c)["conti"]["in riposo"] == 1          # a 300 riposa ancora (fino a 578); il livello ora è 79,2
    c.tick(ora(K0 + 600))
    assert stato(c)["aperte"][0]["t"] == K0 + 600


def test_gli_altri_ordini_si_tolgono_cinque_secondi_dopo_la_decima(conto):
    """Regola scritta prima: entra chi si è riempito entro 5 secondi dalla decima posizione, nell'ordine vero degli scambi, e nessun altro."""
    nomi = [f"M{i:02d}" for i in range(16)]
    m = Mercato(nomi)
    c = conto(m)
    parti(c, K0)
    for i, n in enumerate(nomi):
        crolla(m, f"{n}USDT", K0 + 4, chiude=95.0 - i)
        quando = 100 + (i if i < 10 else 9 + (i - 9) * 2.0)                       # la decima a 109 s; poi 111, 113, 115, 117...
        m.scambi[(f"{n}USDT", K0 + 4)] = [(quando - 1, 99.0, 1.0), (quando, 85.0, 50.0 if i else 0.5)]
    for _ in range(3):                                                            # gli scambi si leggono a pezzi: il conto aspetta
        c.tick(ora(K0 + 4) + _ * 30)
    s = stato(c)
    assert sorted(p["s"] for p in s["aperte"]) == [f"M{i:02d}USDT" for i in range(12)] and s["conti"]["posti finiti"] == 4
    assert [p["quando"] - (K0 + 4) * 300 for p in s["aperte"]][:2] == [100.0, 101.0] and s["ultima"] == K0 + 4
    prima = next(p for p in s["aperte"] if p["s"] == "M00USDT")
    assert prima["sotto"] == pytest.approx(42.5) and prima["sotto"] < prima["q"] * prima["L"]       # mezzo ordine: il paper lo deve dire
    for n in nomi[:15]:
        m.candele[(f"{n}USDT", K0 + 5)] = (90.0, 91.0, 89.0, 90.0)
    crolla(m, "M15USDT", K0 + 5)
    c.tick(ora(K0 + 5))
    assert len(stato(c)["aperte"]) == 12 and stato(c)["conti"]["posti finiti"] == 5       # posti finiti: nessuna lettura di scambi, nessuna entrata


def test_in_un_crollo_vero_gli_scambi_sono_migliaia_e_si_riprende_da_dove_si_era(conto, monkeypatch):
    """C543: con seimila scambi prima del passaggio il conto ricominciava da capo per un quarto d'ora, poi comprava le monete sbagliate. Ora riprende dalla pagina dopo, con un tetto a ogni giro."""
    nomi = [f"M{i:02d}" for i in range(12)]
    m = Mercato(nomi)
    c = conto(m)
    parti(c, K0)
    for i, n in enumerate(nomi):
        crolla(m, f"{n}USDT", K0 + 4, chiude=87.0 - i)                            # l'ordine severo sceglierebbe le ultime dieci
        prima = [(60 + j * 0.004, 95.0, 1.0) for j in range(7_000)]
        m.scambi[(f"{n}USDT", K0 + 4)] = [*prima, *[(100 + i * 0.5 + j * 0.01, 87.0, 0.5) for j in range(40)]]
    giri = 0
    while stato(c)["ultima"] < K0 + 4 and giri < 20:
        quante = len(m.chiamate)
        c.tick(ora(K0 + 4) + 15 * giri)
        assert sum(x.endswith("aggTrades") for x in m.chiamate[quante:]) <= pc.PAGINE_A_GIRO
        giri += 1
    s = stato(c)
    assert 2 < giri < 8 and sorted(p["s"] for p in s["aperte"]) == [f"M{i:02d}USDT" for i in range(12)] and "senza gli scambi singoli" not in s["conti"]
    assert s["aperte"][0]["quando"] == (K0 + 4) * 300 + 100 and s["aperte"][0]["pieno_in"] == pytest.approx(0.02) and s["aperte"][0]["sotto"] >= 1000


def test_senza_gli_scambi_singoli_aspetta_e_poi_usa_l_ordine_severo(conto):
    nomi = [f"M{i:02d}" for i in range(12)]
    m = Mercato(nomi)
    c = conto(m)
    parti(c, K0)
    for i, n in enumerate(nomi):
        crolla(m, f"{n}USDT", K0 + 4, minimo=60.0, chiude=87.0 - i)
    m.giu.add("/fapi/v1/aggTrades")
    c.tick(ora(K0 + 4))
    assert stato(c)["ultima"] == K0 + 3 and not stato(c)["aperte"]
    c.tick(ora(K0 + 4) + 1000)
    s = stato(c)
    assert sorted(p["s"] for p in s["chiuse"]) == [f"M{i:02d}USDT" for i in range(2, 12)] and s["conti"]["senza gli scambi singoli"] == 1


def test_un_fermo_non_perde_e_non_ripete_niente(conto):
    """Il conto è a posteriori: fermo un giorno, o con una moneta che non risponde, alla fine è lo stesso."""
    def scenario(m):
        crolla(m, "AAAUSDT", K0 + 5)
        m.candele[("AAAUSDT", K0 + 9)] = (90.0, 101.0, 89.0, 100.0)
        crolla(m, "BBBUSDT", K0 + 200)
        return m
    a = conto(scenario(Mercato()))
    parti(a, K0)
    for k in range(K0 + 1, K0 + 320):
        a.tick(ora(k))
    uno = stato(a)
    a.file.unlink()
    a.file.with_suffix(".nato").unlink()
    m = scenario(Mercato())
    b = conto(m)
    parti(b, K0)
    b.tick(ora(K0 + 5))
    m.giu.add("CCCUSDT")
    b.tick(ora(K0 + 7))
    assert stato(b)["ultima"] == K0 + 5                    # manca una moneta: si aspetta
    m.giu.clear()
    conto(m).tick(ora(K0 + 319))                           # riavvio dopo un giorno
    due = stato(b)
    assert due["realizzato"] == pytest.approx(uno["realizzato"]) and [x["id"] for x in due["chiuse"]] == [x["id"] for x in uno["chiuse"]] and due["base"] == pytest.approx(uno["base"]) and due["fatti"] == 2


def test_il_funding_arriva_anche_dopo_l_uscita(conto):
    m, fb = Mercato(), Firebase()
    c = conto(m, fb)
    parti(c, K0)
    crolla(m, "AAAUSDT", K0 + 5)
    for k in range(K0 + 6, K0 + 30):
        m.candele[("AAAUSDT", k)] = (90.0, 91.0, 89.0, 90.0)
    m.candele[("AAAUSDT", K0 + 13)] = (90.0, 101.0, 89.0, 100.0)
    c.tick(ora(K0 + 13))
    senza = stato(c)["realizzato"]
    m.tassi = {("AAAUSDT", K0): 0.5, ("AAAUSDT", K0 + 12): -0.01, (pc.BTC, K0 + 12): 0.001, ("AAAUSDT", K0 + 24): 0.5}       # solo il regolamento di mezzo: prima non c'era, dopo non c'è più
    c.tick(ora(K0 + 16))
    x = stato(c)["chiuse"][0]
    atteso = 1.13 * 90 * 0.01 + 0.002 * B * 0.001          # comprata con il tasso negativo: incassa; Bitcoin venduto con il tasso positivo: incassa
    assert stato(c)["realizzato"] - senza == pytest.approx(atteso) and x["funding"] == {str(K0 + 12): pytest.approx(atteso)}
    c.tick(ora(K0 + 19))
    assert stato(c)["realizzato"] - senza == pytest.approx(atteso)          # una volta sola


def test_la_base_di_mezzanotte_e_la_copertura_sotto_il_minimo(conto):
    m = Mercato()
    m.prezzi[pc.BTC] = 120_000.0                           # 0,001 Bitcoin vale 120 USDT: con 100 USDT niente copertura, ma la moneta si compra
    c = conto(m)
    parti(c, K0 + 280)
    crolla(m, "AAAUSDT", K0 + 283)
    for k in range(K0 + 284, K0 + 295):
        m.candele[("AAAUSDT", k)] = (70.0, 71.0, 69.0, 70.0)
    crolla(m, "BBBUSDT", K0 + 290)
    c.tick(ora(K0 + 290))
    s = stato(c)
    a, b = s["aperte"]
    assert a["qb"] == 0 and s["conti"]["senza copertura"] == 2
    assert s["base"] == pytest.approx(1000 + 1.13 * (70 - 88) - 1.13 * 88 * 0.0002) and b["q"] == pytest.approx(int(s["base"] * 0.1 / 88 * 100) / 100)


def test_il_conto_liquidato_si_ferma(conto):
    nomi = [f"M{i:02d}" for i in range(40)]
    m, fb = Mercato(nomi), Firebase()
    c = conto(m, fb)
    parti(c, K0)
    for n in nomi:                                          # quaranta ordini nello stesso secondo, e poi tutte a un quinto del prezzo
        crolla(m, f"{n}USDT", K0 + 4)
        m.scambi[(f"{n}USDT", K0 + 4)] = [(10, 85.0, 50.0)]
        for k in range(K0 + 5, K0 + 12):
            m.candele[(f"{n}USDT", k)] = (20.0, 20.0, 20.0, 20.0)
    for i in range(5):
        c.tick(ora(K0 + 4) + 30 * i)
    assert len(stato(c)["aperte"]) == 40
    c.tick(ora(K0 + 6))
    s = stato(c)
    assert s["liquidato"] and not s["aperte"] and "liquidato" in fb.dati[f"{pc.RAMO}/stato"]["stato"] and fb.dati[f"{pc.RAMO}/stato"]["equity"] == 0
    casi = [v for k, v in fb.dati.items() if "/casi/" in k]
    assert len(casi) == 40 and {x["tipo"] for x in casi} == {"liquidata"}                 # C551: nessun caso resta aperto
    m.tassi = {(f"{n}USDT", K0 + 12): -0.5 for n in nomi}
    c.tick(ora(K0 + 20))
    assert stato(c)["ultima"] == s["ultima"] and fb.dati[f"{pc.RAMO}/stato"]["equity"] == 0


def test_una_moneta_muta_non_ferma_il_conto_per_sempre(conto):
    """C550."""
    m = Mercato()
    c = conto(m)
    parti(c, K0)
    c.tick(ora(K0 + 1))
    m.giu.add("CCCUSDT")
    crolla(m, "AAAUSDT", K0 + 20)
    for i in range(31):
        c.tick(ora(K0 + 20) + 600 * i)
    assert stato(c)["ultima"] == K0 + 1 and not stato(c)["conti"]
    for i in range(31, 37):
        c.tick(ora(K0 + 20) + 600 * i)
    s = stato(c)
    assert s["ultima"] > K0 + 20 and s["conti"]["candele mancanti"] == 1 and s["fatti"] == 1


def test_una_moneta_muta_a_inizio_mese_resta_fuori_dalle_cinquanta(conto):
    m = Mercato()
    c = conto(m)
    parti(c, K0)
    m.giu.add("CCCUSDT")
    for i in range(38):
        c.tick(ora(K0 + 1) + 600 * i)
    s = stato(c)
    assert s["universo"] == {"2027-01": ["AAAUSDT", "BBBUSDT"]} and s["ultima"] > K0 + 1


@pytest.mark.parametrize("guasto", ["binance giù", "bot fermo"])
def test_se_tace_binance_o_il_bot_e_fermo_per_ore_non_si_salta_niente(conto, guasto):
    """C554: le sei ore valgono per una moneta muta, non per Binance giù né per il bot fermo. Al ritorno due monete mancano ancora per un attimo: si aspetta, e il crollo di quelle ore c'è."""
    m = Mercato([f"M{i:02d}" for i in range(10)])
    c = conto(m)
    parti(c, K0)
    c.tick(ora(K0 + 1))
    crolla(m, "M07USDT", K0 + 40)
    m.giu.update({"M07USDT"} if guasto == "bot fermo" else {pc.BTC, *m.monete})
    for k in range(K0 + 2, K0 + 100) if guasto == "binance giù" else [K0 + 2]:
        c.tick(ora(k))
    m.giu.clear()
    m.giu.update({"M07USDT", "M08USDT"})
    c.tick(ora(K0 + 100))
    assert stato(c)["ultima"] == K0 + 1
    m.giu.clear()
    c.tick(ora(K0 + 100) + 60)
    assert stato(c)["fatti"] == 1 and not stato(c)["conti"] and stato(c)["ultima"] == K0 + 100


def test_i_volumi_che_non_arrivano_a_inizio_mese_non_danno_un_universo_vuoto(conto):
    """C554: prima, dopo sei ore di Binance muto, le cinquanta monete del mese diventavano zero e il conto taceva per un mese."""
    m = Mercato([f"M{i:02d}" for i in range(10)])
    c = conto(m)
    parti(c, K0)
    m.giu.update({pc.BTC, *m.monete})
    for k in range(K0 + 1, K0 + 90):
        c.tick(ora(k))
    assert not stato(c)["universo"]
    m.giu.clear()
    c.tick(ora(K0 + 90))
    assert len(stato(c)["universo"]["2027-01"]) == 10 and stato(c)["ultima"] == K0 + 90


def test_se_il_mark_non_si_legge_le_candele_gia_fatte_restano(conto):
    """C547."""
    m, fb = Mercato(), Firebase()
    c = conto(m, fb)
    parti(c, K0)
    crolla(m, "AAAUSDT", K0 + 5)
    vero, m.mark = m.mark, lambda: (_ for _ in ()).throw(RuntimeError("giù"))
    c.tick(ora(K0 + 5))
    assert stato(c)["ultima"] == K0 + 5 and len(stato(c)["aperte"]) == 1
    m.mark = vero
    c.tick(ora(K0 + 5) + 90)
    assert len([x for x in fb.dati if "/casi/" in x]) == 1


def test_un_file_cancellato_non_fa_nascere_un_conto_nuovo(conto):
    """C552."""
    m, fb = Mercato(), Firebase()
    c = conto(m, fb)
    parti(c, K0)
    c.file.unlink()
    c.tick(ora(K0 + 3))
    assert not c.file.exists() and "non c'è più" in fb.dati[f"{pc.RAMO}/errore"]["testo"]


def test_le_monete_fuori_sono_quelle_della_ricerca():
    """C546: PAXG e XAUT (oro) erano rimaste dentro, e la parità non lo vedeva."""
    from research.programma6.esclusi import ESCLUSI
    from research.programma7 import trecentoquarantottesima as p
    from research.programma6.tipi_contratto import leggi, e_moneta_ricerca
    tipi = leggi()
    assert not {s for s in p.FUORI | set(ESCLUSI) if s not in pc.FUORI and s in tipi and e_moneta_ricerca(tipi[s])}


def test_moneta_sparita_dal_listino(conto):
    m = Mercato()
    c = conto(m)
    parti(c, K0)
    crolla(m, "AAAUSDT", K0 + 2)
    for k in range(K0 + 3, K0 + 620):
        m.candele[("AAAUSDT", k)] = None
    c.tick(ora(K0 + 2))
    c.tick(ora(K0 + 600))
    x = stato(c)["chiuse"][0]
    assert (x["tipo"], x["px"], x["u"]) == ("sparita", 90.0, K0 + 2 + 2 * 288)


def test_firebase_giu_i_casi_restano_da_scrivere(conto):
    m, fb = Mercato(), Firebase()
    fb.rotto = True
    c = conto(m, fb)
    parti(c, K0)
    crolla(m, "AAAUSDT", K0 + 5)
    c.tick(ora(K0 + 5))
    assert len(stato(c)["da_scrivere"]) == 1
    fb.rotto = False
    c.tick(ora(K0 + 5) + 30)
    assert not stato(c)["da_scrivere"] and len([x for x in fb.dati if "/casi/" in x]) == 1


def test_spento_non_fa_niente_e_un_errore_non_esce(tmp_path):
    m = Mercato()
    c = pc.PaperCrolli(None, m, tmp_path, tmp_path / "acceso")
    c.tick(ora(K0))
    assert not m.chiamate and not c.file.exists()
    (tmp_path / "acceso").write_text("")
    c.file.write_text("{rotto")
    c.tick(ora(K0))                                        # un file illeggibile è un errore, mai un conto nuovo
    assert c.file.read_text() == "{rotto"
    assert not pc.PaperCrolli(None, m).acceso()            # nei test l'interruttore vero non conta


def test_l_universo_e_fatto_di_monete_vere(conto):
    m = Mercato(["AAA", "USDC", "BTCDOM"])
    vere = m.regole
    m.regole = lambda: {"symbols": [*vere()["symbols"], {"symbol": "TSLAUSDT", "quoteAsset": "USDT", "status": "TRADING", "underlyingType": "EQUITY", "contractType": "TRADIFI_PERPETUAL", "filters": []},
                                    {"symbol": "ZZZUSDT", "quoteAsset": "USDT", "status": "SETTLING", "underlyingType": "COIN", "contractType": "PERPETUAL", "filters": []}]}
    c = conto(m)
    parti(c, K0)
    c.tick(ora(K0 + 1))
    assert stato(c)["universo"] == {"2027-01": ["AAAUSDT"]}


def test_uguale_al_motore_della_ricerca_su_prezzi_a_caso(tmp_path):
    """Lo stesso conto del motore della prova 348 (`candidati` e `portafoglio`), su tre giorni di prezzi inventati con molti crolli insieme. Sul 2025-2026 vero: `scripts/parita_crolli.py`."""
    from research.programma7 import trecentoquarantottesima as p
    rng = np.random.default_rng(348)
    n, nomi = 5 * 288, [f"R{i:02d}" for i in range(14)]
    m = Mercato(nomi)

    def serie(p0, vol, crolli):
        c = p0 * np.exp(np.cumsum(rng.normal(0, vol, n)))
        o = np.r_[p0, c[:-1]]
        alto, basso = np.maximum(o, c) * (1 + rng.random(n) * vol), np.minimum(o, c) * (1 - rng.random(n) * vol)
        for t in crolli:
            basso[t] *= 0.80
            c[t] *= 0.9
        return np.array([o, np.maximum(alto, c), np.minimum(basso, c), c])
    insieme = [200, 201, 700]
    dati = {pc.BTC: serie(B, 0.001, [])} | {f"{x}USDT": serie(100.0, 0.004, [*insieme, *rng.integers(30, n - 300, 4)]) for x in nomi}
    k0 = K0
    for s, a in dati.items():
        for i in range(n):
            m.candele[(s, k0 + i)] = tuple(float(x) for x in a[:, i])
    c = pc.PaperCrolli(None, m, tmp_path, tmp_path / "x", ritardo=None)
    (tmp_path / "x").write_text("")
    c.tick((k0 - 1) * 300 + 5)
    st = stato(c)
    st["ultima"] = k0 - 1
    c.salva(st)
    for d in range(5):
        c.tick(ora(k0 + d * 288 + 287))
    Btc, Bp = dati[pc.BTC], np.r_[B, dati[pc.BTC][3][:-1]]
    cand = []
    for s, a in dati.items():
        if s == pc.BTC:
            continue
        rap = (np.r_[100.0, a[3][11::12]] / np.r_[B, Btc[3][11::12]])[:-1]
        cand += p.candidati(s, a, Btc, Bp, np.repeat(rap, 12), np.r_[False, np.ones(n - 1, bool)], 0.12)
    filtri = {s: {"passo": 0.01, "valore_minimo": 5.0} for s in dati} | {pc.BTC: {"passo": 0.001, "valore_minimo": 50.0}}
    E, ops, _ = p.portafoglio(cand, lambda *_: [], filtri, n, solo_copertura=True)
    st = stato(c)
    mie = {(x["s"], x["t"] - k0): (x["u"] - k0, x["tipo"], x["px"]) for x in st["chiuse"]}
    sue = {(x["s"], x["t"]): (x["u"], x["tipo"], pytest.approx(x["px"])) for x in ops if x["tipo"] in ("limite", "apertura", "tempo")}
    assert len(mie) > 25 and {k: v for k, v in mie.items() if k[1] > 0} == {k: v for k, v in sue.items() if k[1] > 0 and v[0] < n}
    assert not [x for x in st["aperte"] if x["t"] - k0 < n - 289] and st["base"] == pytest.approx(E[4], rel=1e-9)


def test_lo_stato_dice_conto_ordini_pieni_e_casi(conto):
    from scripts import state_snapshot as s
    m, fb = Mercato(), Firebase()
    fb.get_rtdb = lambda dove: {k[len(dove) + 1:]: v for k, v in fb.dati.items() if k.startswith(dove + "/")} or fb.dati.get(dove)
    assert s.righe_crolli(fb) == ["- Comprare i crolli: non ancora partito"]
    c = conto(m, fb)
    parti(c, K0)
    crolla(m, "AAAUSDT", K0 + 5)
    crolla(m, "BBBUSDT", K0 + 6)
    m.candele[("BBBUSDT", K0 + 7)] = (90.0, 91.0, 89.0, 90.0)
    c.tick(ora(K0 + 7))
    testo = "\n".join(s.righe_crolli(fb))
    assert "1 aperti, 1 chiusi" in testo and "ordini pieni 100% su 2" in testo and "AAAUSDT 99 USDT a 88 > 100 (apertura) +13.34 USDT" in testo and "BBBUSDT 99 USDT a 88 aperta" in testo


def test_il_bot_lo_chiama_senza_poterne_essere_fermato():
    main = (RADICE / "bot" / "main.py").read_text(encoding="utf-8")
    righe = [r for r in main.splitlines() if "paper_crolli import" in r]
    assert len(righe) == 1 and righe[0].startswith("            from bot.portafoglio.paper_crolli import")          # dentro il try: se non si carica, il bot parte lo stesso
    assert "crea_crolli(self.fb, mercato_vero)" in main and "self.crolli.tick(time.time())" in main
    codice = (RADICE / "bot" / "portafoglio" / "paper_crolli.py").read_text(encoding="utf-8")
    assert "API_KEY" not in codice and '"POST"' not in codice and "firmata" not in codice
