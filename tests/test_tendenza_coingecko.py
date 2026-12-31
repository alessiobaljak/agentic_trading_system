"""Prova 255: controlli piccoli e senza rete della lettura e della misura delle monete di tendenza di CoinGecko."""
from datetime import datetime, timedelta, timezone

from research.notizie import tendenza_coingecko_lettura as let
from research.notizie import tendenza_coingecko_misura as mis

UTC = timezone.utc
ELENCO = {"ABCUSDT": {"sigla": "ABC", "nome": "Abc Coin"}, "XYZUSDT": {"sigla": "XYZ", "nome": "Xyz"},
          "SPUSDT": {"sigla": "SP", "nome": "Sp One"}, "SP2USDT": {"sigla": "SP", "nome": "Sp Two"}}


def riga(idc, sigla, nome, rango=100, pos=1):
    return {"posizione": pos, "id": idc, "sigla": sigla, "nome": nome, "rango": rango}


def giro(ora, *righe):
    return {"ora": ora, "righe": list(righe)}


def prova(giri, dal=datetime(2026, 12, 18, tzinfo=UTC)):
    return let.eventi_validi(giri, lambda t: t + timedelta(minutes=2), lambda mese: ELENCO, dal=dal)


def test_prima_entrata_riconosciuta():
    g = [giro(datetime(2026, 12, 18, 4, 20, tzinfo=UTC), riga("abc", "ABC", "Abc Coin"))]
    r = prova(g)
    assert len(r["eventi"]) == 1
    e = r["eventi"][0]
    assert e["simbolo"] == "ABCUSDT" and e["ora_vera"] == datetime(2026, 12, 18, 4, 22, tzinfo=UTC)


def test_moneta_gia_presente_nei_7_giorni_scartata():
    g = [giro(datetime(2026, 12, 14, 4, 20, tzinfo=UTC), riga("abc", "ABC", "Abc Coin")),
         giro(datetime(2026, 12, 18, 4, 20, tzinfo=UTC), riga("abc", "ABC", "Abc Coin"))]
    assert prova(g)["eventi"] == []
    # dopo 8 giorni senza comparire è di nuovo una prima entrata
    g2 = [giro(datetime(2026, 12, 10, 4, 20, tzinfo=UTC), riga("abc", "ABC", "Abc Coin")),
          giro(datetime(2026, 12, 18, 4, 20, tzinfo=UTC), riga("abc", "ABC", "Abc Coin"))]
    assert len(prova(g2)["eventi"]) == 1


def test_nessun_evento_prima_del_18_dicembre():
    g = [giro(datetime(2026, 12, 17, 20, 20, tzinfo=UTC), riga("abc", "ABC", "Abc Coin"))]
    r = prova(g)
    assert r["eventi"] == [] and r["prima_di_dal"] == 1
    # scritta il 17 ma committata dopo mezzanotte: l'ora vera è del 18, vale
    r2 = let.eventi_validi(g, lambda t: datetime(2026, 12, 18, 0, 5, tzinfo=UTC), lambda m: ELENCO)
    assert len(r2["eventi"]) == 1


def test_abbinamento_ambiguo_e_filtri():
    assert let.abbina(riga("sp", "SP", "Super Pepe", 894), ELENCO)[0] is None          # due perpetui con la sigla SP
    assert "AMBIGUA" in let.abbina(riga("sp", "SP", "Super Pepe", 894), ELENCO)[1]
    assert let.abbina(riga("x", "XYZ", "Altro nome"), ELENCO)[1].startswith("AMBIGUA")  # prima parola diversa
    assert let.abbina(riga("x", "XYZ", "Xyz", 1500), ELENCO)[0] is None                # rango oltre 1000
    assert let.abbina(riga("x", "XYZ", "Xyz", None), ELENCO)[0] is None                # rango non scritto
    assert let.abbina(riga("tether", "USDT", "Tether"), ELENCO)[0] is None             # stablecoin
    assert let.abbina(riga("x", "XYZ", "Xyz"), ELENCO)[0] == "XYZUSDT"


def test_riga_non_ancora_committata_non_conta():
    g = [giro(datetime(2026, 12, 18, 4, 20, tzinfo=UTC), riga("abc", "ABC", "Abc Coin"))]
    r = let.eventi_validi(g, lambda t: None, lambda m: ELENCO)
    assert r["eventi"] == [] and len(r["in_attesa_commit"]) == 1


def test_ora_vera_e_il_piu_tardi():
    orari = [datetime(2026, 12, 18, 4, 22, tzinfo=UTC), datetime(2026, 12, 18, 8, 22, tzinfo=UTC)]
    assert let.ora_vera_da_commit(datetime(2026, 12, 18, 4, 20, tzinfo=UTC), orari) == orari[0]
    assert let.ora_vera_da_commit(datetime(2026, 12, 18, 8, 25, tzinfo=UTC), orari) is None


def test_soglie_del_t_scritte_nelle_regole():
    assert round(mis.soglia_t(30), 2) == 2.76
    assert round(mis.soglia_t(40), 2) == 2.57
    assert round(mis.soglia_t(50), 2) == 2.41
    assert round(mis.soglia_t(60), 2) == 2.28 and round(mis.soglia_t(500), 2) == 2.28


def test_ingresso_ora_intera_piu_un_ora():
    assert mis.ingresso(datetime(2026, 12, 18, 4, 22, tzinfo=UTC)) == datetime(2026, 12, 18, 6, 0, tzinfo=UTC)
    assert mis.verdetto({"su": {"n": 10, "media": 0, "quota_giuste": 0, "t_minimo": 0, "soglia_t": 3},
                         "giù": {"n": 5, "media": 0, "quota_giuste": 0, "t_minimo": 0, "soglia_t": 3}}).startswith("IN CORSO")


def test_funding_stimato_quando_manca_il_file_del_mese(monkeypatch):
    import pandas as pd
    # nessun file del mese: premio costante 0,0003 all'ora per tre intervalli (24 ore) -> ogni intervallo vale 0,0003 + interesse
    monkeypatch.setattr(mis, "funding_mese", lambda *a, **k: None)
    ore0 = int(datetime(2026, 12, 18, tzinfo=UTC).timestamp()) // 3600
    serie = pd.Series(0.0003, index=range(ore0 - 24, ore0 + 96))
    monkeypatch.setattr(mis, "premio_serie", lambda *a, **k: serie)
    da, a = datetime(2026, 12, 18, 0, 0, tzinfo=UTC), datetime(2026, 12, 19, 0, 0, tzinfo=UTC)
    valore, stimato = mis.somma_funding("XYZUSDT", da, a, {})
    assert stimato is True
    assert abs(valore - 3 * 0.0001) < 1e-12     # formula del paper: premio 0,0003 + clip(interesse 0,0001 - premio) = 0,0001 a intervallo; 3 regolamenti (00:00, 08:00, 16:00)
    # il regolamento delle 00:00 del 18 entra, quello del 19 no (finestra [da, a))
    assert abs(mis.funding_stimato("XYZUSDT", da, da + timedelta(hours=4), {}) - 0.0001) < 1e-12


def test_funding_vero_non_e_segnato_stimato(monkeypatch):
    da, a = datetime(2026, 12, 18, 0, 0, tzinfo=UTC), datetime(2026, 12, 18, 16, 0, tzinfo=UTC)
    ts = lambda h: int(datetime(2026, 12, 18, h, tzinfo=UTC).timestamp() * 1000)
    monkeypatch.setattr(mis, "funding_mese", lambda *a, **k: [(ts(0), 0.0001), (ts(8), 0.0002), (ts(16), 0.0003)])
    assert mis.somma_funding("XYZUSDT", da, a, {}) == (0.0001 + 0.0002, False)


def test_il_giudizio_vale_solo_di_lunedi_e_con_tutti_i_casi_finiti():
    """31 dicembre 2026: «SERVE» stampato di giovedì, con un caso già finito e disastroso che aspettava il file dei prezzi."""
    from datetime import datetime, timezone
    giovedi, lunedi = datetime(2026, 12, 31, 4, tzinfo=timezone.utc), datetime(2027, 1, 4, 4, tzinfo=timezone.utc)
    assert mis.del_giorno("SERVE (almeno un verso)", giovedi, 0).startswith("SOLO UN'INDICAZIONE")
    assert mis.del_giorno("SERVE (almeno un verso)", lunedi, 2).startswith("SOLO UN'INDICAZIONE")
    assert mis.del_giorno("SERVE (almeno un verso)", lunedi, 0).startswith("SERVE")
    assert mis.del_giorno("IN CORSO (…)", giovedi, 3) == "IN CORSO (…)"
