"""Prova 305: controlli su dati inventati (nessun dato di mercato)."""
import numpy as np, pandas as pd
from stock.ricerca.prova_305 import comune as K, eventi as EV, motore as M
from stock.ricerca.prova_305.scarica_pause import leggi_rss

G = pd.Timestamp("2020-03-12")
T = lambda o: pd.Timestamp(f"2020-03-12 {o}")


def evento(sym="AAA", **kw):
    d = dict(g=G, sym=sym, t_entrata=T("10:00"), p_entrata=10.0, dollari_barra=1e9, t_v2=T("10:30"), p_v2=11.0, p_ultimo=10.5, asta_chiusura=10.0, apertura_dopo=10.0, fattore=1.0, chiusura_giorno=10.0)
    return dict(d, **kw)


def fai(E, v, scarto=0.0):
    s = pd.DatetimeIndex([G, G + pd.Timedelta(days=1)])
    return M.conto(pd.DataFrame(E), v, scarto, s, pd.Series(0.0, index=s))


def test_quote_posti_e_spese():
    x, c, _ = fai([evento(f"A{i:02d}") for i in range(12)], "V1")
    assert c["entrate"] == 10 and c["piene"] == 2
    atteso = 10 * (1000 * M.ASTA + 100 * M.ASTA_AZIONE + M.tasse(100, 10.0))
    assert abs(x.iloc[0] + atteso / 10_000) < 1e-12 and x.iloc[1] == 0


def test_tetto_sul_volume_e_v2_libera_il_posto():
    assert fai([evento(dollari_barra=2000.0)], "V1")[1]["ridotte_volume"] == 1
    E = [evento(f"A{i:02d}") for i in range(10)] + [evento("ZZZ", t_entrata=T("11:00"), t_v2=T("11:30"))]
    assert fai(E, "V2")[1]["entrate"] == 11 and fai(E, "V1")[1]["entrate"] == 10


def test_v3_notte_con_dividendo():
    x, c, _ = fai([evento(apertura_dopo=10.0, fattore=1.05)], "V3")
    assert x.iloc[0] == 0 and 0.004 < x.iloc[1] < 0.005


def test_evento_dalle_barre():
    t = [T("09:58"), T("09:59"), T("10:00"), T("10:05"), T("10:06"), T("10:36")]
    b = pd.DataFrame(dict(sym="AAA", t=t, h=[10, 10, 9.5, 9.0, 9.1, 9.3], c=[10, 9.9, 9.1, 8.9, 9.0, 9.2], v=1000.0, vw=9.0))
    p = pd.DataFrame(dict(sym=["AAA"], g=[G], pausa=[T("10:00:20")], ripresa=[T("10:05:20")], senza_ripresa=[False]))
    E, s = EV.eventi_del_giorno(pd.DataFrame(dict(sym=["AAA"], col=["AAA"])), b, p)
    assert len(E) == 1 and E[0]["t_entrata"] == T("10:06") and E[0]["p_entrata"] == 9.0 and E[0]["t_v2"] == T("10:36")
    b.loc[2, "c"] = 9.3                                               # solo il 7% sotto il massimo: non è un evento
    assert EV.eventi_del_giorno(pd.DataFrame(dict(sym=["AAA"], col=["AAA"])), b, p)[0] == []


def test_nomi_ed_elenco():
    assert K.ordinaria("CGEN", "Compugen Ltd", "Q") and not K.ordinaria("IYJ", "iShares U.S. Industrials ETF", "Z")
    assert not K.ordinaria("ABCDW", "Abcd Corp", "Q") and not K.ordinaria("ABC.WS", "", "N") and K.ordinaria("MOG.A", "Moog Inc. Class A", "N")
    x = '<rss><ndaq:numItems>1</ndaq:numItems><item><ndaq:IssueSymbol>A</ndaq:IssueSymbol><ndaq:PauseThresholdPrice /></item></rss>'
    assert leggi_rss(x) == [{"IssueSymbol": "A"}] and leggi_rss("<html>no</html>") is None and leggi_rss(x.replace(">1<", ">2<")) is None


def test_simboli_delle_due_fonti():
    assert K.come_alpaca("AGM A") == "AGM.A" and K.come_alpaca("AI PRC") == "AI$C" and K.come_alpaca("TRVI") == "TRVI"
    assert K.nudo("AI PRC") == K.nudo("AI-C") == K.nudo("AI$C") == "AIC" and K.nudo("SPCE=") == K.nudo("SPCE U")
    assert not K.ordinaria(K.come_alpaca("AI PRC"), "", "N") and not K.ordinaria(K.come_alpaca("SPCE U"), "", "N") and K.ordinaria("AGM.A", "Federal Agricultural Mortgage", "N")


def test_controllo_due_versi():
    from stock.ricerca.prova_305 import controllo as CT
    r = lambda s, t: dict(g=G, IssueSymbol=s, HaltTime=t)
    n = CT.pronte(pd.DataFrame([r("AGM.A", "10:00:00"), r("AGM.A", "10:00:00"), r("BBB", "10:00:00")]))
    y = CT.pronte(pd.DataFrame([r("AGM A", "10:01:59")]))
    assert len(n) == 2 and CT.quota(n, y).tolist() == [True, False] and CT.quota(y, n).tolist() == [True]
