"""I controlli dell'area forex: periodo chiuso, regola di pietra, esame, spese, dati (python3 -m pytest forex -q). Non servono i prezzi scaricati."""
import json, re, subprocess
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from forex.ricerca import coppie, dati, esame as E, prepara_tabelle as PT, scarica as SC, spese as S, vault as V

F = Path(__file__).resolve().parent
GIORNI = dati.calendario()


# --- la regola di pietra
@pytest.mark.parametrize("f", ["README.md", "VAULT.md", "INCARICHI.md"])
def test_la_regola_e_scritta(f):
    t = (F / f).read_text(encoding="utf-8"); assert re.search("ogni strategia è indipendente", t, re.I) and "REGOLE_COMUNI.md" in t and "2025-2026" in t


def test_gli_incarichi_non_portano_risultati():
    assert not re.search(r"[+−-]\d+(?:[.,]\d+)?\s*(?:%|punti)|Sharpe \d", (F / "INCARICHI.md").read_text(encoding="utf-8"))


def test_periodo_chiuso(tmp_path, monkeypatch):
    reg, ap, rev = tmp_path / "R.md", tmp_path / "a.json", tmp_path / "rev.md"
    monkeypatch.setattr(V, "REGISTRO", reg); monkeypatch.setattr(V, "APERTURE", ap)
    st = tmp_path / "strumenti.md"; monkeypatch.setattr(V, "STRUMENTI", st); st.write_text("Verdetto: PASS")
    s = pd.Series(0.0, index=pd.to_datetime(["2024-12-31", "2025-01-02"])); assert len(V.taglia(s)) == 1
    with pytest.raises(V.PeriodoChiuso): V.controlla_serie(s, 1)
    with pytest.raises(V.PeriodoChiuso): dati.minuti("EURUSD", [2025], prova=1)
    for no in ("Verdetto: non PASS", "Verdetto: non può essere PASS", "Verdetto: PASS con riserva", "Verdetto: PASS\nVerdetto: FAIL", "il verdetto sarebbe PASS", ""): assert not V.revisione_passata(no), no
    for si in ("Verdetto: PASS", "**Verdetto: PASS**", "## Riepilogo\n**Verdetto:** PASS.\ntesto"): assert V.revisione_passata(si), si
    rev.write_text("Verdetto: PASS"); reg.write_text("| 1 | x | esame intero: no (anni) |\n| 11 | x | esame intero: passa |\n")
    with pytest.raises(V.PeriodoChiuso): V.segna_apertura(1, "m", str(rev))                  # esame non passato, e la 11 non vale per la 1
    reg.write_text("| 1 | x | esame intero: passa |\n"); rev.write_text("Verdetto: INCONCLUSIVE, non PASS")
    with pytest.raises(V.PeriodoChiuso): V.segna_apertura(1, "m", str(rev))
    rev.write_text("**Verdetto: PASS**"); st.write_text("Verdetto: FAIL")
    with pytest.raises(V.PeriodoChiuso): V.segna_apertura(1, "m", str(rev))                  # strumenti comuni non approvati
    st.write_text("Verdetto: PASS"); V.segna_apertura(1, "m", str(rev)); V.controlla_serie(s, 1)
    with pytest.raises(V.PeriodoChiuso): V.segna_apertura(1, "m", str(rev))                  # una volta sola
    assert not V.puo_entrare_nel_paper(1); reg.write_text("| 1 | x | esame intero: passa; 2025-2026: passa |\n"); assert V.puo_entrare_nel_paper(1)


def test_eccezione_solo_con_la_risposta_del_proprietario(tmp_path, monkeypatch):
    """2 gennaio 2027: un criterio mancante lo toglie solo lui, per una prova sola, e il revisore serve lo stesso."""
    reg, ap, rev, st, dom = (tmp_path / x for x in ("R.md", "a.json", "rev.md", "st.md", "forex.json"))
    for n, v in (("REGISTRO", reg), ("APERTURE", ap), ("STRUMENTI", st), ("DOMANDE", dom)): monkeypatch.setattr(V, n, v)
    st.write_text("Verdetto: PASS"); rev.write_text("Verdetto: PASS"); ecc = "| 1 | x | esame intero: no (t); eccezione del proprietario |\n| 2 | x | esame intero: no; eccezione del proprietario |\n"
    ris = lambda **k: dom.write_text(json.dumps({"risposte": [dict(id="d", prova=1, risposta="apri") | k]}))
    def no(prova=1, domanda="d"):
        with pytest.raises(V.PeriodoChiuso): V.segna_apertura(prova, "m", str(rev), domanda)
    reg.write_text("| 1 | x | esame intero: no (t) |\n"); ris(); no()                      # manca nel registro
    reg.write_text(ecc); ris(risposta=" "); no(); ris(); no(domanda=None); no(domanda="altra"); no(prova=2)
    rev.write_text("Verdetto: FAIL"); no(); rev.write_text("Verdetto: PASS"); V.segna_apertura(1, "m", str(rev), "d"); assert V.aperta(1) and not V.puo_entrare_nel_paper(1)
    reg.write_text(ecc.replace("(t);", "(t); 2025-2026: passa;")); assert V.puo_entrare_nel_paper(1); ris(risposta=""); assert not V.puo_entrare_nel_paper(1)


def test_il_periodo_chiuso_non_si_scarica_da_un_programma(monkeypatch):
    def rete(*a, **k): raise AssertionError("ha provato a scaricare")
    monkeypatch.setattr(SC, "_prendi", rete)
    for f in (lambda: SC.minuti("EURUSD", 2025), lambda: SC.minuti("EURUSD", 2026, 3, prova=1), lambda: SC.differenze("EURUSD", 2025, 2), lambda: SC.chiuso(1), lambda: PT.tassi(1), lambda: PT.differenze(1)):
        with pytest.raises(V.PeriodoChiuso): f()


def test_oltre_la_fine_delle_tabelle_ci_si_ferma(tmp_path, monkeypatch):
    """Revisione del 1° gennaio 2027: nel 2025-2026 si portava avanti l'ultimo tasso senza avvisare."""
    monkeypatch.setattr(S, "CHIUSO", tmp_path); S.tassi.cache_clear(); S._tabella.cache_clear()      # non dipende da una prova aperta su questa macchina
    S.notte("USDJPY", ["2024-12-31"], 1); S.differenza("EURUSD", ["2024-12-31 15:00"])
    with pytest.raises(ValueError): S.notte("USDJPY", ["2025-06-10"], 1)
    with pytest.raises(ValueError): S.differenza("EURUSD", ["2025-06-10 15:00"])


def test_dopo_una_apertura_valgono_le_tabelle_nuove(tmp_path, monkeypatch):
    t = pd.read_csv(F / "ricerca/tassi.csv").iloc[[-1]]; t["giorno"] = "2025-12-31"; t["USD"] = 1.0; t.to_csv(tmp_path / "tassi.csv", index=False)
    d = pd.read_csv(F / "ricerca/differenze.csv"); d = d[(d.coppia == "EURUSD") & (d.anno == 2024)].assign(anno=2025, mese=8); d["media"] = 0.01; d.to_csv(tmp_path / "differenze.csv", index=False)
    monkeypatch.setattr(S, "CHIUSO", tmp_path); S.tassi.cache_clear(); S._tabella.cache_clear()
    try:
        S.notte("USDJPY", ["2025-12-31"], 1)
        assert S.differenza("EURUSD", ["2025-08-12 15:00"])[0] == pytest.approx(0.01 + S.RICARICO)
        with pytest.raises(ValueError): S.differenza("EURUSD", ["2025-02-12 15:00"])                          # mese senza campione
    finally: monkeypatch.undo(); S.tassi.cache_clear(); S._tabella.cache_clear()


def _anno_finto(regola: str) -> pd.DataFrame:
    """I minuti del 2022 come li scriverebbe HistData con l'orologio di Londra (giusto dal 2019) o di New York, letti da `ora_vera`."""
    u = pd.date_range("2022-01-02", "2022-12-30", freq="min"); ny = u.tz_localize("UTC").tz_convert("America/New_York"); g, h = ny.dayofweek, ny.hour
    u = u[~((g == 5) | ((g == 4) & (h >= 17)) | ((g == 6) & (h < 17)))]; l = u.tz_localize("UTC")
    fonte = l.tz_convert("America/New_York").tz_localize(None) if regola == "new york" else l.tz_convert("Europe/London").tz_localize(None) - pd.Timedelta(hours=5)
    t = SC.ora_vera(fonte); return pd.DataFrame({"c": 1.0}, index=t[t.notna()])


def test_orologio_della_fonte():
    giusto = _anno_finto("londra"); SC.controlla_ora(giusto)
    ny = giusto.index.tz_localize("UTC").tz_convert("America/New_York"); SC.controlla_ora(giusto[~((ny.dayofweek == 6) & (ny.hour == 17) & (ny.month % 3 == 0))])       # i buchi non fermano
    for sbagliato in (_anno_finto("new york"), giusto.set_axis(giusto.index + pd.Timedelta(hours=1)), giusto.set_axis(giusto.index - pd.Timedelta(hours=1))):
        with pytest.raises(ValueError): SC.controlla_ora(sbagliato)


def test_periodo_chiuso_incompleto(tmp_path, monkeypatch):
    pytest.importorskip("pyarrow")
    monkeypatch.setattr(SC, "DATI", tmp_path); monkeypatch.setattr(SC, "TUTTE", ["EURUSD", "USDJPY"]); (tmp_path / "chiuso").mkdir()
    i = pd.date_range("2025-01-01", "2026-10-31", freq="5min"); d = pd.DataFrame({k: 1.1 for k in "ohlc"}, index=i)
    for c in ("EURUSD", "USDJPY"): d.to_parquet(tmp_path / f"chiuso/{c}_2025.parquet")
    SC.controlla_completo(); d[d.index.year == 2026].to_parquet(tmp_path / "chiuso/USDJPY_2025.parquet")
    with pytest.raises(ValueError, match="USDJPY"): SC.controlla_completo()


def test_esame_del_periodo_chiuso(tmp_path, monkeypatch):
    ap = tmp_path / "a.json"; ap.write_text('{"7": {}}'); monkeypatch.setattr(V, "APERTURE", ap)
    c = dati.calendario(prova=7); c = c[c > V.FINE_SVILUPPO]; assert c[-1] == V.FINE_CHIUSO and dati.calendario(prova=8)[-1] == V.FINE_SVILUPPO
    x = pd.Series(np.random.default_rng(3).normal(.0005, .004, len(c)), index=c); E.esame(x, [1.0], periodo_di_sviluppo=False, prova=7)
    with pytest.raises(ValueError): E.esame(x.drop(x.index[50:60]), [1.0], periodo_di_sviluppo=False, prova=7)
    with pytest.raises(V.PeriodoChiuso): E.esame(x, [1.0], periodo_di_sviluppo=False, prova=8)


def test_le_aperture_vere_hanno_le_carte():
    for n, a in json.loads((F / "ricerca/aperture.json").read_text()).items():
        assert "esame intero: passa" in V.riga_registro(int(n)) or V.eccezione(int(n), a.get("eccezione")), n      # o l'eccezione registrata del proprietario
        assert V.revisione_passata((F.parent / a["revisione"]).read_text(encoding="utf-8"))


def test_ogni_prova_del_registro_ha_le_regole_e_le_varianti_restano():
    for r in (F / "REGISTRO.md").read_text(encoding="utf-8").splitlines():
        if m := re.match(r"\|\s*(\d+)\s*\|", r): assert (F / f"ricerca/prova_{int(m[1]):03d}/REGOLE.md").is_file(), r[:80]


def test_i_programmi_delle_prove_non_raccontano_i_risultati():
    """I file .py li possono leggere chi scrive e chi calcola altre prove (1° gennaio 2027: un programma della prova 2 conteneva l'esito)."""
    for f in (F / "ricerca").glob("prova_*/*.py"):
        assert not re.search(r"\bnon passa\b|\| no \||\bbocciata\b", f.read_text(encoding="utf-8")), f


def test_il_registro_usa_le_parole_che_legge_la_dashboard():
    """La sezione «Forex» legge l'esito dal registro (dashboard/app/lib/registroForex.ts): parole sempre uguali (1° gennaio 2027)."""
    parole = r"esame intero: (passa|no)\b|2025-2026: (non )?passa|ferma per il dato|confermata"
    for r in (F / "REGISTRO.md").read_text(encoding="utf-8").splitlines():
        if re.match(r"\| \d+ \|", r) and not re.search(r"\| (in calcolo|in coda)[^|]*\| — \|$", r): assert re.search(parole, r), r[:120]
    for d in json.loads((F.parent / "domande/forex.json").read_text(encoding="utf-8"))["domande"]: assert len(d["id"]) <= 36, d["id"]


def test_la_commissione_non_si_triplica_con_le_notizie():
    """Il proprietario, 2 gennaio 2027: «Sei sicuro che queste spese siano reali? Non gonfiate?»."""
    t = ["2024-03-05 13:30"]; a, b = S.differenza("EURUSD", t)[0], S.differenza("EURUSD", t, [True])[0]
    assert S.RICARICO == 0.00007 and b - S.RICARICO == pytest.approx(3 * (a - S.RICARICO)) and S.differenza("EURUSD", t, [False])[0] == pytest.approx(a)


# --- l'esame
def _serie(media, seme=0, vol=0.004):
    v = np.random.default_rng(seme).normal(0, vol, len(GIORNI)); return pd.Series(v - v.mean() + media, index=GIORNI)


def test_esame_passa_e_boccia():
    buona = _serie(0.001); assert E.esame(buona, [E.sharpe(buona)])["passa"]
    zero = _serie(0.0); r = E.esame(zero, [0.0]); assert not r["passa"] and r["anni_in_perdita"] and abs(r["t_robusto"]) < 0.01 and abs(r["probabilita"] - .5) < .02
    brutto = buona.copy(); brutto[brutto.index.year == 2019] = -0.0001
    r = E.esame(brutto, [E.sharpe(brutto)]); assert r["anni_in_perdita"] == [2019] and not r["passa"]
    for monca in (buona[buona.index.year >= 2018], buona.drop(buona.index[500:700])):                 # un esame senza tutti i giorni non si fa
        with pytest.raises(ValueError): E.esame(monca, [1.0])
    with pytest.raises(ValueError): E.esame(buona, [])
    fallita = buona.copy(); fallita.iloc[100] = -1.2; assert "conto azzerato" in E.esame(fallita, [1.0])["motivi"]
    with pytest.raises(V.PeriodoChiuso): E.esame(pd.concat([buona, pd.Series({pd.Timestamp("2025-01-02"): 0.1})]), [1.0])
    with pytest.raises(ValueError): E.esame(buona.where(buona.index.month != 5), [1.0])


def test_giorni_efficaci_e_sconto():
    v = np.random.default_rng(1).normal(0, 1, 2000); assert E.giorni_efficaci(v) <= 2000
    lenta = np.convolve(v, np.ones(10) / 10, "valid"); assert E.giorni_efficaci(lenta) < 500          # una serie che si trascina vale meno giorni
    assert E.soglia_versioni([1.0]) == 0 and E.soglia_versioni([0.5, 0.7, 0.9]) > 0
    tante = [0.1, -0.1, 0.2] + [-5.0, -9.0, -20.0] * 15; piatte = [0.1, -0.1, 0.2] + [0.0] * 45            # le perdite sicure non gonfiano lo sconto, ma contano nel numero
    assert 0 < E.soglia_versioni(tante) < 1 and E.soglia_versioni(tante) > E.soglia_versioni([0.1, -0.1, 0.2])
    assert E.soglia_versioni([-5.0] * 48) == pytest.approx(E.soglia_versioni([-9.0] * 48)) and E.soglia_versioni([-5.0] * 48) > 0.5


def test_mesi_in_guadagno():
    x = pd.Series(0.0, index=GIORNI); x[x.index.month <= 6] = 0.001; x[x.index.month > 6] = -0.001
    assert E.mesi_in_guadagno(x) == pytest.approx(50) and E.esame(x, [0.0])["mesi_in_guadagno"] == pytest.approx(50)


# --- le spese
def test_differenza_di_notte_costa_di_piu():
    giorno, notte = pd.Timestamp("2023-06-14 14:00"), pd.Timestamp("2023-06-14 21:10")                # 10:00 e 17:10 di New York
    for c in ("EURUSD", "GBPJPY"): a, b = S.differenza(c, [giorno, notte]); assert S.RICARICO < a < 0.0005 and b - S.RICARICO > 2 * (a - S.RICARICO)      # il ricarico è uguale a ogni ora
    assert S.differenza("USDTRY", [giorno])[0] > S.differenza("EURUSD", [giorno])[0]


def test_differenze_per_mese():
    """Il panico di marzo 2020 vale solo per marzo e aprile; la lira ha un valore per ogni mese; gli ultimi cinque minuti prima delle 17 costano di più."""
    m = lambda g: S.differenza("EURNOK", [pd.Timestamp(g + " 14:00")])[0]
    assert m("2020-03-18") == m("2020-04-15") > 1.5 * m("2020-06-17") and m("2020-06-17") == m("2020-08-19")
    l = {g: S.differenza("USDTRY", [pd.Timestamp(g + " 14:00")])[0] for g in ("2018-04-18", "2021-10-20", "2021-12-22")}
    assert l["2021-12-22"] > 2 * l["2021-10-20"] and len(set(l.values())) == 3
    for c in ("EURUSD", "USDZAR"): a, b = S.differenza(c, pd.to_datetime(["2023-06-14 20:50", "2023-06-14 20:57"])); assert b > a + 0.00009


def test_interessi_della_notte():
    mar, mer, gio = pd.to_datetime(["2024-06-11", "2024-06-12", "2024-06-13"])
    compra, vende = S.notte("USDJPY", [mar], 1)[0], S.notte("USDJPY", [mar], -1)[0]
    assert compra > 0 > vende and abs(compra + vende + 2 * S.MARGINE_BASE / 360) < 1e-12              # il margine si paga nei due versi
    assert S.notte("USDJPY", [mer], 1)[0] == pytest.approx(3 * compra, rel=.01) and S.notte("USDCAD", [gio], 1)[0] == pytest.approx(3 * S.notte("USDCAD", [mar], 1)[0], rel=.01)
    assert S.notte("USDJPY", ["2024-06-15"], 1)[0] == 0                                               # sabato


def test_tasso_noto_il_giorno_prima():
    t = S.tassi(); assert t.loc["2022-06-16", "USD"] == pytest.approx(0.00875) and not t.isna().any().any()     # alzato il 15 giugno 2022, in vigore dal 16: si vede dal 17


def test_tutte_le_coppie_hanno_tasso_e_differenza():
    assert len(coppie.TUTTE) == 48 and set(S._tabella()) == set(coppie.TUTTE)
    assert {x for c in coppie.TUTTE for x in (c[:3], c[3:])} <= set(S.tassi().columns)


# --- i dati
def test_pulizia():
    i = pd.date_range("2023-06-14 10:00", periods=60, freq="min"); d = pd.DataFrame({k: 1.1 for k in "ohlc"}, index=i); d.iloc[30] = 1.3
    fine = pd.DataFrame({k: 1.1 for k in "ohlc"}, index=pd.to_datetime(["2023-06-17 12:00", "2023-06-16 21:30"])); p = dati.pulisci(pd.concat([d, d.iloc[:3], fine]))
    assert len(p) == 59 and p["c"].max() == 1.1
    passo = d.copy(); passo.iloc[30:] = 1.3; assert len(dati.pulisci(passo)) == 60                     # un salto vero (franco 2015) resta


def test_guadagno():
    assert dati.guadagno("EURUSD", 1.0, 1.01, 1) == pytest.approx(.01) and dati.guadagno("USDJPY", 100., 101., -1, 1 / 100, 1 / 101) == pytest.approx(-.0099, rel=.01)


def test_niente_prezzi_nel_repository():
    t = subprocess.run(["git", "ls-files", "forex"], cwd=F.parent, capture_output=True, text=True).stdout
    assert "/dati/" not in t and ".parquet" not in t


def test_la_versione_migliore_non_cancella_la_correzione_per_le_versioni():
    """Revisore, 2 gennaio 2027 (prova 1 B): con una versione oltre t 3 la soglia non scende sotto quella del puro caso."""
    from forex.ricerca.esame import soglia_versioni
    alto = 3.2 / (2340 / 260) ** 0.5
    assert soglia_versioni([0.45, 0.47, alto]) >= soglia_versioni([5.0, 5.0, 5.0]) > 0.2      # due versioni quasi uguali e una molto buona
    assert soglia_versioni([0.45, 0.47, -alto]) < 0.05                                        # le perdite sicure restano fuori come prima


def test_chi_cerca_nei_dati_si_ferma_al_2020(monkeypatch):
    """REGOLE_COMUNI.md sezione 4, 2 gennaio 2027: il 2021-2024 sono gli anni di giudizio; si aprono solo con le ricette congelate in giudizi.json."""
    import importlib
    from forex.ricerca import anni_di_ricerca as ar
    assert str(ar.FINE.date()) == "2020-12-31" and max(ar.ANNI) == 2020 and ar.calendario()[-1] == ar.FINE
    with pytest.raises(ar.AnniDiGiudizio): ar.minuti("EURUSD", [2021])
    with pytest.raises(ar.AnniDiGiudizio): ar.altri_minuti("XAUUSD", range(2019, 2022))
    g = pd.DataFrame({"x": range(3)}, index=pd.to_datetime(["2020-12-31 23:59", "2021-01-01 00:00", "2024-05-01 00:00"])); assert list(ar.taglia(g).x) == [0]
    assert list(ar.taglia(g.rename_axis("t").reset_index(), "t").x) == [0] and ar.tassi().index.max() <= ar.FINE
    monkeypatch.setenv("FOREX_GIUDIZIO", "999")
    with pytest.raises(LookupError): importlib.reload(ar)
    monkeypatch.delenv("FOREX_GIUDIZIO"); importlib.reload(ar)


def test_il_giudizio_guarda_solo_gli_anni_mai_letti():
    from forex.ricerca.esame import giudizio
    cal = dati.calendario(); r = np.random.default_rng(3); x = pd.Series(r.normal(0.0008, 0.004, len(cal)), index=cal)
    a = giudizio(x); y = x.copy(); y[y.index < "2021-01-01"] = -0.01
    assert a["passa"] and giudizio(y)["probabilita"] == a["probabilita"] and set(a["per_anno"]) == {2021, 2022, 2023, 2024}
    z = x.copy(); z[z.index.year == 2022] -= 0.002; assert not giudizio(z)["passa"] and "2022" in giudizio(z)["motivi"][0]
