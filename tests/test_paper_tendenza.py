"""Vendere le monete appena entrate nella lista di tendenza, coperte da altre dieci, nel paper (prova 339; bot/portafoglio/paper_tendenza.py, 31 dicembre 2026)."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from bot.core.firebase_client import _InMemoryStore
from bot.portafoglio import paper_tendenza as pt
from bot.portafoglio.paper_rete import MercatoVero
from tests.test_borsa_finta import FILTRI, Risposta

UTC = timezone.utc
GIRO = datetime(2027, 1, 4, 4, 20, tzinfo=UTC)                 # l'ora scritta del giro con l'entrata
ALTRE = [f"M{i:02d}USDT" for i in range(40)]
RADICE = Path(__file__).resolve().parents[1]


class Vero:
    def __init__(self):
        self.ora = GIRO.timestamp() - 600
        self.prezzo = {"PEPEUSDT": 2.0, "BTCUSDT": 60_000.0, "PAXGUSDT": 3.0, "TESLAUSDT": 5.0, **{s: 1.0 for s in ALTRE}}
        self.volume = {"M03USDT": 1e5}                         # le altre 1 milione l'ora
        self.minimo, self.stato, self.guasto, self.chieste, self.funding = {"BTCUSDT": 50}, {}, None, [], []

    def __call__(self, metodo, url, headers=None, timeout=None):
        u = urlparse(url)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        assert metodo == "GET" and u.hostname == "fapi.binance.com" and "signature" not in q
        self.chieste.append((u.path.split("/")[-1], q))
        if self.guasto:
            return Risposta({"msg": "x"}, self.guasto)
        if u.path.endswith("exchangeInfo"):
            f = lambda s: [dict(x, notional=str(self.minimo.get(s, 5))) if x["filterType"] == "MIN_NOTIONAL" else x for x in FILTRI]  # noqa: E731
            return Risposta({"symbols": [{"symbol": s, "status": self.stato.get(s, "TRADING"), "quoteAsset": "USDT", "contractType": "PERPETUAL",
                                          "underlyingType": "EQUITY" if s == "TESLAUSDT" else "COIN", "filters": f(s)} for s in self.prezzo]})
        if u.path.endswith("premiumIndex"):
            return Risposta([{"symbol": s, "markPrice": str(p)} for s, p in self.prezzo.items()])
        if u.path.endswith("bookTicker"):
            return Risposta([{"symbol": s, "bidPrice": str(p), "bidQty": "1e9", "askPrice": str(p), "askQty": "1e9"} for s, p in self.prezzo.items()])
        if u.path.endswith("klines"):
            da, a = int(q["startTime"]) // 3_600_000, int(q["endTime"]) // 3_600_000
            return Risposta([[h * 3_600_000, "1", "1", "1", "1", "1", 0, str(self.volume.get(q["symbol"], 1e6))] for h in range(da, a + 1)])
        return Risposta(self.funding)


def _lista(giri: dict) -> str:
    """{ora: sigle davanti}; il resto dei quindici posti sono monete senza contratto."""
    righe = ["ora,posizione,id,sigla,nome,rango_capitalizzazione"]
    for ora, sigle in giri.items():
        tutte = [*sigle, *(f"Z{i:02d}" for i in range(15))][:15]
        righe += [f"{ora:%Y-%m-%d %H:%M},{i + 1},{s.lower()},{s},{s.title()},{400 + i}" for i, s in enumerate(tutte)]
    return "\n".join(righe) + "\n"


@pytest.fixture
def mondo(tmp_path):
    m = Vero()
    (tmp_path / "acceso").write_text("si")
    lista = tmp_path / "tendenze.csv"

    def scrivi(giri):
        lista.write_text(_lista(giri), encoding="utf-8")
        os.utime(lista, (m.ora - 60, m.ora - 60))
    elenco = {s: {"sigla": s[:-4], "nome": s[:-4].title()} for s in m.prezzo}
    prima = {GIRO - timedelta(hours=4 * k): [] for k in range(60, 0, -1)}
    scrivi(prima)
    fb = _InMemoryStore()

    def conto():
        return pt.PaperTendenza(fb, MercatoVero(http=m, orologio=lambda: m.ora), cartella=tmp_path / "c", interruttore=tmp_path / "acceso", file_lista=lista, elenco=lambda _mese: elenco)
    c = conto()
    c.tick(m.ora)
    m.scrivi, m.prima, m.nuovo_conto, m.fb = scrivi, prima, conto, fb
    return c, m


def _fino(c, m, quando: datetime, passo=60):
    while m.ora < quando.timestamp():
        m.ora += passo
        c.tick(m.ora)


def _entrata(c, m, sigle=("PEPE",), fino=GIRO + timedelta(hours=1, minutes=42)):
    m.ora = GIRO.timestamp() + 600
    m.scrivi({**m.prima, GIRO: list(sigle)})
    _fino(c, m, fino)
    return c.carica()


def test_vende_la_moneta_entrata_in_lista_e_compra_dieci_altre_all_ora_della_prova(mondo):
    c, m = mondo
    st = _entrata(c, m, fino=GIRO + timedelta(hours=1, minutes=38))
    assert not c.borsa.posizioni() and list(st["casi"].values())[0]["candidati"]        # vista alle 04:31: si entra alle 06:00, le dieci sono già scelte
    _fino(c, m, GIRO + timedelta(hours=1, minutes=42))
    caso = list(c.carica()["casi"].values())[0]
    pos = c.borsa.posizioni()
    assert caso["stato"] == "aperto" and pos["PEPEUSDT"][0] == -30 and len(pos) == 11                        # 60 USDT a 2 USDT
    comprate = {s for s in pos if s != "PEPEUSDT"}
    assert comprate <= set(ALTRE) - {"M03USDT"} and all(pos[s][0] == 6 for s in comprate)                    # poco volume, oro, azioni e Bitcoin (minimo 50) mai
    assert m.fb.get_rtdb("/paper_mercato/tendenza/stato")["casi_aperti"] == 1
    casa = m.fb.get_rtdb("/paper_mercato/tendenza/casi/" + caso["id"])
    assert casa["gambe"][0]["s"] == "PEPEUSDT" and len(casa["gambe"]) == 11 and "in_lista" not in casa


def test_l_ora_d_ingresso_e_il_paniere_sono_quelli_della_ricerca():
    from research.notizie import tendenza_coingecko_misura as mis
    from research.programma7 import trecentotrentanovesima as ricerca
    for minuti in (0, 1, 59, 61, 600):
        t = GIRO + timedelta(minutes=minuti)
        assert pt.ingresso_dopo(t.timestamp()) == mis.ingresso(t).timestamp()
    assert pt.FUORI_PANIERE == ricerca.FUORI_PANIERE and pt.VOLUME_MINIMO == ricerca.VOLUME_MINIMO and pt.STOP == ricerca.STOP and pt.ORE == ricerca.ORE
    for s in ("1000PEPEUSDT", "1MBABYDOGEUSDT", "1000000MOGUSDT", "BTCUSDT", "1INCHUSDT"):
        assert pt.sigla_di(s, None) == ricerca.sigla_di(s, None) and pt.sigla_di(s, {s: {"sigla": "abc"}}) == "ABC"


def test_la_scelta_a_sorte_e_ripetibile_e_non_dipende_da_una_moneta_in_piu():
    a = pt.a_sorte(ALTRE, "2027-01-04 04:20|PEPE")
    assert a == pt.a_sorte(reversed(ALTRE), "2027-01-04 04:20|PEPE") and a != sorted(ALTRE) and a != pt.a_sorte(ALTRE, "2027-01-04 08:20|PEPE")
    assert [s for s in pt.a_sorte([*ALTRE, "NUOVAUSDT"], "2027-01-04 04:20|PEPE") if s != "NUOVAUSDT"] == a


def test_le_quantita_rispettano_i_minimi_di_binance():
    f = (0.01, 1.0, 1.0, 5.0)
    assert pt.quantita(6, 1.0, f) == 6 and pt.quantita(6, 2.7, f) == 2 and pt.quantita(60, 2.0, f) == 30
    assert pt.quantita(6, 4.0, f) == 0 and pt.quantita(6, 7.0, f) == 0 and pt.quantita(6, 1.0, (0.01, 1.0, 1.0, 20.0)) == 0 and pt.quantita(6, 0.0, f) == 0
    assert pt.quantita(6, 2.9, f) == 2                                # 5,8 USDT: una sola quantità ammessa, dentro i 6


def test_dopo_72_ore_chiude_tutto_e_il_conto_torna(mondo):
    c, m = mondo
    _entrata(c, m)
    m.prezzo["PEPEUSDT"] = 1.8                                         # la venduta scende del 10%, le altre salgono dell'1%
    for s in ALTRE:
        m.prezzo[s] = 1.01
    _fino(c, m, GIRO + timedelta(hours=73, minutes=30), passo=300)
    assert len(c.borsa.posizioni()) == 11
    _fino(c, m, GIRO + timedelta(hours=73, minutes=45))
    st = c.carica()
    assert not c.borsa.posizioni() and not st["casi"] and st["fatti"] == 1
    assert st["chiusi"][0]["lordo"] == pytest.approx(0.11) and not st["chiusi"][0]["stop"]
    spese = 0.0005 * (60 + 54 + 60 + 60.6)
    assert float(c.borsa.chiedi("GET", "/fapi/v2/account")["totalMarginBalance"]) == pytest.approx(1000 + 6 + 0.6 - spese, abs=1e-6)
    assert m.fb.get_rtdb("/paper_mercato/tendenza/stato")["media_a_caso"] == pytest.approx(0.11)


def test_lo_stop_chiude_subito_la_venduta_e_le_altre_a_fine_ora(mondo):
    c, m = mondo
    _entrata(c, m)
    _fino(c, m, GIRO + timedelta(hours=5, minutes=50))                 # le 10:10
    m.prezzo["PEPEUSDT"] = 2.49
    _fino(c, m, GIRO + timedelta(hours=5, minutes=52))
    assert "PEPEUSDT" in c.borsa.posizioni()
    m.prezzo["PEPEUSDT"] = 2.52
    _fino(c, m, GIRO + timedelta(hours=5, minutes=54))
    assert "PEPEUSDT" not in c.borsa.posizioni() and len(c.borsa.posizioni()) == 10
    _fino(c, m, GIRO + timedelta(hours=6, minutes=39))
    assert len(c.borsa.posizioni()) == 10
    _fino(c, m, GIRO + timedelta(hours=6, minutes=42))
    x = c.carica()["chiusi"][0]
    assert not c.borsa.posizioni() and x["stop"] and x["lordo"] == pytest.approx(-0.26)


def test_un_riavvio_a_meta_non_compra_due_volte(mondo):
    """Il bot si ferma dopo un ordine già eseguito ma non ancora scritto nel nostro file: alla ripresa l'ordine si ritrova dal suo identificativo."""
    c, m = mondo
    _entrata(c, m, fino=GIRO + timedelta(hours=1, minutes=38))
    vero, fatti = c.borsa.chiedi, []

    def cade(metodo, percorso, p=None, firmata=False):
        r = vero(metodo, percorso, p, firmata=firmata)
        if metodo == "POST" and percorso.endswith("/order"):
            fatti.append(p["symbol"])
            if len(fatti) == 4:
                raise KeyboardInterrupt
        return r
    c.borsa.chiedi = cade
    with pytest.raises(KeyboardInterrupt):
        _fino(c, m, GIRO + timedelta(hours=1, minutes=45))
    assert len(c.carica()["casi"].popitem()[1]["gambe"]) == 3
    n = m.nuovo_conto()
    n.tick(m.ora + 60)
    pos = n.borsa.posizioni()
    assert len(pos) == 11 and pos["PEPEUSDT"][0] == -30 and all(v[0] == 6 for s, v in pos.items() if s != "PEPEUSDT")


def test_con_binance_giu_si_riprova_e_dopo_mezz_ora_si_rinuncia(mondo):
    c, m = mondo
    _entrata(c, m, fino=GIRO + timedelta(hours=1, minutes=36))
    m.guasto = 503
    _fino(c, m, GIRO + timedelta(hours=1, minutes=50))
    assert not c.borsa._carica()["posizioni"]
    m.guasto = None
    _fino(c, m, GIRO + timedelta(hours=1, minutes=55))
    assert len(c.borsa.posizioni()) == 11                              # tornata entro mezz'ora: si entra


def test_un_guasto_lungo_all_ingresso_fa_rinunciare(mondo):
    c, m = mondo
    _entrata(c, m, fino=GIRO + timedelta(hours=1, minutes=36))
    m.guasto = 503
    _fino(c, m, GIRO + timedelta(hours=2, minutes=20))
    m.guasto = None
    _fino(c, m, GIRO + timedelta(hours=2, minutes=25))
    assert not c.borsa.posizioni() and not c.carica()["casi"] and c.carica()["conti"]["ingresso tardi"] == 1


def test_venduta_senza_paniere_si_chiude_dopo_mezz_ora_e_non_si_conta(mondo):
    c, m = mondo
    _entrata(c, m, fino=GIRO + timedelta(hours=1, minutes=38))
    vero = c.borsa.chiedi

    def senza_acquisti(metodo, percorso, p=None, firmata=False):
        if metodo == "POST" and percorso.endswith("/order") and p["side"] == "BUY" and p["symbol"] != "PEPEUSDT":
            raise RuntimeError('POST /fapi/v1/order: 400 {"code":-4164,"msg":"x"}')
        return vero(metodo, percorso, p, firmata=firmata)
    c.borsa.chiedi = senza_acquisti
    _fino(c, m, GIRO + timedelta(hours=2, minutes=15))
    st = c.carica()
    assert not c.borsa.posizioni() and st.get("fatti", 0) == 0 and st["chiusi"][0]["incompleto"] and st["conti"]["paniere incompleto"] == 1


def test_chi_non_ha_i_dati_o_arriva_tardi_si_conta_e_non_si_vende(mondo):
    c, m = mondo
    m.volume["PEPEUSDT"] = 1e5
    st = _entrata(c, m, ("PEPE", "SENZA"))
    assert not st["casi"] and st["conti"]["poco volume"] == 1 and st["conti"]["senza perpetuo"] == 1
    m.volume.pop("PEPEUSDT")
    dopo = GIRO + timedelta(days=8)
    m.ora = dopo.timestamp() + 4 * 3600                                # la lista arriva sulla macchina quattro ore dopo
    m.scrivi({**m.prima, GIRO: ["PEPE"], dopo - timedelta(hours=4): [], dopo: ["PEPE"]})
    c.tick(m.ora)
    assert c.carica()["conti"]["viste tardi"] == 1 and not c.carica()["casi"]


def test_una_lista_con_un_numero_di_posti_diverso_non_fa_entrare(mondo):
    c, m = mondo
    m.ora = GIRO.timestamp() + 600
    testo = _lista({**m.prima, GIRO: ["PEPE"]}).splitlines()
    c.file_lista.write_text("\n".join(testo[:-1]) + "\n", encoding="utf-8")       # quattordici posti
    os.utime(c.file_lista, (m.ora - 60, m.ora - 60))
    c.tick(m.ora)
    assert not c.carica()["casi"] and c.carica()["lista_diversa"] == GIRO.timestamp()


def test_non_piu_di_dodici_casi_insieme(mondo):
    c, m = mondo
    for i in range(14):
        m.prezzo[f"N{i:02d}USDT"] = 2.0
    nomi = {s: {"sigla": s[:-4], "nome": s[:-4].title()} for s in m.prezzo}
    c.elenco = lambda _m: nomi
    st = _entrata(c, m, [f"N{i:02d}" for i in range(14)])
    assert sum(1 for x in st["casi"].values() if x["gambe"]) == 12 and st["conti"]["già 12 casi aperti"] == 2
    assert float(c.borsa.chiedi("GET", "/fapi/v2/account")["availableBalance"]) > 500


def test_due_casi_con_la_stessa_moneta_si_sommano_e_ognuno_chiude_il_suo(mondo):
    """Una moneta comprata per il primo caso entra poi in lista e si vende: la posizione è la somma, le uscite sono separate."""
    c, m = mondo
    st = _entrata(c, m)
    comune = next(g["s"] for x in st["casi"].values() for g in x["gambe"][1:])
    secondo = GIRO + timedelta(hours=8)
    m.ora = secondo.timestamp() + 600
    m.scrivi({**m.prima, GIRO: ["PEPE"], GIRO + timedelta(hours=4): ["PEPE"], secondo: ["PEPE", comune[:-4]]})
    _fino(c, m, secondo + timedelta(hours=1, minutes=45))
    assert c.borsa.posizioni()[comune][0] == 6 - 60
    _fino(c, m, GIRO + timedelta(hours=73, minutes=45), passo=600)
    assert c.borsa.posizioni()[comune][0] == -60 and "PEPEUSDT" not in c.borsa.posizioni()
    _fino(c, m, secondo + timedelta(hours=73, minutes=50), passo=600)
    assert not c.borsa.posizioni() and c.carica()["fatti"] == 2


def test_una_moneta_tolta_dal_listino_si_chiude_subito(mondo):
    c, m = mondo
    st = _entrata(c, m)
    una = next(g["s"] for x in st["casi"].values() for g in x["gambe"][1:])
    m.stato[una] = "SETTLING"
    _fino(c, m, GIRO + timedelta(hours=2))
    assert una not in c.borsa.posizioni() and len(c.borsa.posizioni()) == 10
    m.stato["PEPEUSDT"] = "SETTLING"                                   # se tocca alla venduta si chiude tutto il caso
    _fino(c, m, GIRO + timedelta(hours=2, minutes=20))
    assert not c.borsa.posizioni() and c.carica()["fatti"] == 1


def test_una_moneta_sparita_dalla_borsa_non_blocca_il_caso(mondo):
    c, m = mondo
    st = _entrata(c, m)
    una = next(g["s"] for x in st["casi"].values() for g in x["gambe"][1:])
    del m.prezzo[una]                                                  # via dall'elenco e dai prezzi: la chiude la borsa (C470)
    _fino(c, m, GIRO + timedelta(hours=73, minutes=45), passo=600)
    assert not c.borsa.posizioni() and c.carica()["fatti"] == 1


class _FirebaseSevero(_InMemoryStore):
    """Come quello vero: un nome con . $ # [ ] / fa rifiutare tutta la scrittura, e la risposta è False senza errori."""

    giu = False

    def set_rtdb(self, percorso, valore):
        def male(v):
            return isinstance(v, dict) and any(set(str(k)) & set('.$#[]/') or male(x) for k, x in v.items())
        if self.giu or male(valore):
            return False
        super().set_rtdb(percorso, valore)
        return True


def test_una_vendita_rifiutata_non_spegne_lo_stato_in_dashboard(mondo):
    """C512: il testo di Binance finisce con un punto; come nome su Firebase faceva rifiutare tutto lo stato, per sempre."""
    c, m = mondo
    c.fb = fb = _FirebaseSevero()
    _entrata(c, m, fino=GIRO + timedelta(hours=1, minutes=38))
    vero = c.borsa.chiedi

    def rifiuta(metodo, percorso, p=None, firmata=False):
        if metodo == "POST" and percorso.endswith("/order"):
            raise RuntimeError('POST /fapi/v1/order: 400 {"code":-4140,"msg":"Invalid symbol status for opening position."}')
        return vero(metodo, percorso, p, firmata=firmata)
    c.borsa.chiedi = rifiuta
    _fino(c, m, GIRO + timedelta(hours=1, minutes=45))
    stato = fb.get_rtdb("/paper_mercato/tendenza/stato")
    assert stato["non_fatti"] == {"ordine rifiutato -4140": 1} and stato["aggiornato"] >= m.ora - 600
    saltato = fb.get_rtdb("/paper_mercato/tendenza/casi/20270104-0420-01")
    assert saltato["stato"] == "saltato" and saltato["s"] == "PEPEUSDT" and c.carica()["saltati"][0]["perche"] == "ordine rifiutato -4140"


def test_un_errore_nel_giro_in_cui_arriva_la_lista_non_perde_l_entrata(mondo):
    """C513: la lista si segnava letta prima di salvare i casi."""
    c, m = mondo
    m.ora = GIRO.timestamp() + 600
    m.scrivi({**m.prima, GIRO: ["PEPE"]})
    vero = c.borsa.chiedi

    def cade(metodo, percorso, p=None, firmata=False):
        if percorso.endswith("/account"):
            raise RuntimeError("rete giù")
        return vero(metodo, percorso, p, firmata=firmata)
    c.borsa.chiedi = cade
    c.tick(m.ora)
    c.borsa.chiedi = vero
    n = m.nuovo_conto()                                               # e nemmeno un riavvio subito dopo la perde
    _fino(n, m, GIRO + timedelta(hours=1, minutes=42))
    assert len(n.borsa.posizioni()) == 11


def _due_casi_con_una_moneta(c, m):
    st = _entrata(c, m)
    comune = next(g["s"] for x in st["casi"].values() for g in x["gambe"][1:])
    secondo = GIRO + timedelta(hours=8)
    m.ora = secondo.timestamp() + 600
    m.scrivi({**m.prima, GIRO: ["PEPE"], GIRO + timedelta(hours=4): ["PEPE"], secondo: ["PEPE", comune[:-4]]})
    _fino(c, m, secondo + timedelta(hours=1, minutes=45))
    assert c.borsa.posizioni()[comune][0] == -54
    return comune, secondo


def test_una_gamba_sotto_i_minimi_si_compensa_con_l_altro_caso(mondo):
    """C514 (a): la moneta comprata a 6 USDT è scesa sotto i 5 ed è venduta per un altro caso: Binance rifiuta l'uscita, il caso restava aperto per giorni."""
    c, m = mondo
    comune, secondo = _due_casi_con_una_moneta(c, m)
    m.prezzo[comune] = 0.7
    _fino(c, m, GIRO + timedelta(hours=73, minutes=45), passo=600)
    st = c.carica()
    assert st["fatti"] == 1 and c.borsa.posizioni()[comune][0] == -54                  # chiuso a 72 ore, senza ordine: la posizione non cambia
    caso = m.fb.get_rtdb("/paper_mercato/tendenza/casi/20270104-0420-01")
    gamba = next(g for g in caso["gambe"] if g["s"] == comune)
    assert gamba["compensata"] and gamba["fuori"] == 0.7
    _fino(c, m, secondo + timedelta(hours=73, minutes=50), passo=600)
    assert not c.borsa.posizioni() and c.carica()["fatti"] == 2


def test_una_moneta_di_due_casi_non_piu_scambiabile_li_chiude_tutti_e_due(mondo):
    """C514 (b)."""
    c, m = mondo
    comune, _ = _due_casi_con_una_moneta(c, m)
    m.stato[comune] = "SETTLING"
    _fino(c, m, GIRO + timedelta(hours=11), passo=120)
    assert comune not in c.borsa.posizioni()
    assert c.carica()["fatti"] == 1                                    # il secondo caso (venduta tolta) è chiuso; il primo va avanti senza quella gamba
    assert sum(1 for x in c.carica()["casi"].values() for g in x["gambe"] if "fuori" not in g) == 10


def test_se_un_file_della_ricerca_non_si_carica_il_bot_parte_lo_stesso():
    """C515: l'importazione sta dentro un `try`, non in testa a main.py."""
    main = (RADICE / "bot" / "main.py").read_text(encoding="utf-8")
    righe = [r for r in main.splitlines() if "paper_tendenza import" in r]
    assert len(righe) == 1 and righe[0].startswith("            from bot.portafoglio.paper_tendenza import")
    prima = main[:main.index(righe[0])].rstrip().splitlines()[-1]
    assert prima.strip() == "try:" and "            self.tendenza = None" in main


def test_i_casi_della_stessa_ora_leggono_i_volumi_una_volta_sola(mondo):
    """C516."""
    c, m = mondo
    for i in range(4):
        m.prezzo[f"N{i:02d}USDT"] = 2.0
    nomi = {s: {"sigla": s[:-4], "nome": s[:-4].title()} for s in m.prezzo}
    c.elenco = lambda _m: nomi
    m.chieste.clear()
    _entrata(c, m, [f"N{i:02d}" for i in range(4)])
    volumi = [q["symbol"] for p, q in m.chieste if p == "klines" and q["interval"] == "1h"]
    assert len(volumi) == len(set(volumi)) and len(c.carica()["casi"]) == 4


def test_con_binance_lento_la_scelta_continua_al_giro_dopo(mondo):
    c, m = mondo
    m.ora = GIRO.timestamp() + 600
    m.scrivi({**m.prima, GIRO: ["PEPE"]})
    c._giro_vero, pt_max = c._giro, pt.LETTURE_AL_MASSIMO_S
    try:
        pt.LETTURE_AL_MASSIMO_S = -1.0
        m.chieste.clear()
        c.tick(m.ora)
        assert not [1 for p, q in m.chieste if p == "klines"] and list(c.carica()["casi"].values())[0].get("candidati") is None
    finally:
        pt.LETTURE_AL_MASSIMO_S = pt_max
    _fino(c, m, GIRO + timedelta(hours=1, minutes=42))
    assert len(c.borsa.posizioni()) == 11


def test_i_prezzi_di_un_caso_chiuso_arrivano_anche_se_firebase_era_giu(mondo):
    """C517."""
    c, m = mondo
    c.fb = fb = _FirebaseSevero()
    _entrata(c, m)
    fb.giu = True
    _fino(c, m, GIRO + timedelta(hours=73, minutes=45), passo=600)
    assert c.carica()["fatti"] == 1 and "20270104-0420-01" in c.carica()["da_scrivere"]
    fb.giu = False
    _fino(c, m, GIRO + timedelta(hours=74, minutes=5))
    assert fb.get_rtdb("/paper_mercato/tendenza/casi/20270104-0420-01")["stato"] == "chiuso" and not c.carica()["da_scrivere"]


def test_lo_stop_visto_resta_anche_se_l_ordine_non_parte(mondo):
    """C518."""
    c, m = mondo
    _entrata(c, m)
    m.prezzo["PEPEUSDT"] = 2.6
    vero = c.borsa.chiedi

    def giu(metodo, percorso, p=None, firmata=False):
        if metodo == "POST":
            raise pt.requests.ConnectionError("giù")
        return vero(metodo, percorso, p, firmata=firmata)
    c.borsa.chiedi = giu
    _fino(c, m, GIRO + timedelta(hours=1, minutes=44))
    c.borsa.chiedi = vero
    m.prezzo["PEPEUSDT"] = 2.1                                        # tornata sotto: uno stop vero sarebbe già partito
    _fino(c, m, GIRO + timedelta(hours=1, minutes=48))
    assert "PEPEUSDT" not in c.borsa.posizioni()


def test_una_venduta_prima_di_un_fermo_lungo_si_ritrova_e_si_chiude(mondo):
    """C519: l'ordine è partito, il bot si è fermato prima di scriverlo ed è tornato dopo tre quarti d'ora."""
    c, m = mondo
    _entrata(c, m, fino=GIRO + timedelta(hours=1, minutes=38))
    vero = c.borsa.chiedi

    def cade(metodo, percorso, p=None, firmata=False):
        r = vero(metodo, percorso, p, firmata=firmata)
        if metodo == "POST" and percorso.endswith("/order"):
            raise KeyboardInterrupt
        return r
    c.borsa.chiedi = cade
    with pytest.raises(KeyboardInterrupt):
        _fino(c, m, GIRO + timedelta(hours=1, minutes=45))
    n = m.nuovo_conto()
    m.ora += 45 * 60
    _fino(n, m, datetime.fromtimestamp(m.ora + 300, UTC))
    assert not n.borsa.posizioni() and n.carica()["chiusi"][0]["incompleto"] and not n.carica()["casi"]


def test_dopo_piu_di_sette_giorni_senza_lista_il_primo_giro_non_fa_entrare(mondo):
    """C520: senza storia tutte e quindici le monete sembrerebbero nuove."""
    c, m = mondo
    dopo = GIRO + timedelta(days=9)
    m.ora = dopo.timestamp() + 600
    m.scrivi({**m.prima, dopo: ["PEPE"]})
    c.tick(m.ora)
    assert not c.carica()["casi"] and c.carica()["ultimo_giro"] == dopo.timestamp()
    m.ora += 4 * 3600
    m.scrivi({**m.prima, dopo: ["PEPE"], dopo + timedelta(hours=4): ["PEPE", "M01"]})
    c.tick(m.ora)
    assert [x["s"] for x in c.carica()["casi"].values()] == ["M01USDT"]


def test_prima_del_primo_gennaio_e_all_accensione_non_si_vende_niente(tmp_path, mondo):
    c, m = mondo
    assert c.carica()["ultimo_giro"] == (GIRO - timedelta(hours=4)).timestamp() and not c.carica()["casi"]      # i giri già passati non contano
    (tmp_path / "acceso").unlink()
    m.ora = GIRO.timestamp() + 600
    m.scrivi({**m.prima, GIRO: ["PEPE"]})
    c.tick(m.ora)
    assert not c.carica()["casi"]
    assert pt.DAL == datetime(2027, 1, 1, tzinfo=UTC).timestamp()


def test_un_file_della_borsa_sparito_e_un_errore_non_un_conto_nuovo(mondo):
    c, m = mondo
    c.borsa.file_conto.unlink()
    n = m.nuovo_conto()
    n.tick(m.ora + 60)
    assert "sparito" in m.fb.get_rtdb("/paper_mercato/tendenza/errore")["testo"]


def test_il_bot_la_fa_girare_e_nessuna_strada_porta_a_un_ordine_vero():
    main = (RADICE / "bot" / "main.py").read_text(encoding="utf-8")
    assert "crea_tendenza(self.fb, mercato_vero)" in main and "self.tendenza.tick(time.time())" in main
    codice = (RADICE / "bot" / "portafoglio" / "paper_tendenza.py").read_text(encoding="utf-8")
    assert "environ" not in codice.replace('os.environ.get("PYTEST_CURRENT_TEST")', "") and "ClienteDemo" not in codice
    assert json.dumps(pt.POSTI_IN_LISTA) == "15"
