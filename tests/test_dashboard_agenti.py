"""La pagina «Agenti» e il quadro della dashboard (30 dicembre 2026): ci sono per crypto e azioni, lo storico ha la forma giusta e non dice niente che non sia già
un titolo di commit, e i titoli si leggono come devono (la logica in TypeScript gira con node, se c'è)."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

DASH = Path(__file__).resolve().parents[1] / "dashboard"
APP = DASH / "app"


C = APP / "components"
leggi = lambda f: (C / f).read_text(encoding="utf-8")


def test_le_due_aree_hanno_le_stesse_pagine_nuove():
    assert "conAggiunteCrypto(AREA_CRYPTO), conAggiunteAzioni(AREA_AZIONI)" in leggi("aree.ts")
    aggiunte = leggi("aggiunte.tsx")
    assert "id: 'agenti'" in aggiunte and "conAgenti(area, AgentiCrypto)" in aggiunte and "conAgenti(area, AgentiAzioni, {" in aggiunte
    assert "<StrategieAzioni />" in aggiunte and "<DettagliAzioni " in aggiunte
    for f in ("strategie/Strategie.tsx", "strategie/StrategieAzioni.tsx"):
        assert "<Quadro" in leggi(f)
    for f in ("dettagli/Dettagli.tsx", "dettagli/DettagliAzioni.tsx"):
        for pezzo in ("<Cornice", "<Ritratto", "<Andamento", "<Pesi", "<MesePerMese", "<CurveA100"):
            assert pezzo in leggi(f), (f, pezzo)


def test_ogni_sezione_dice_cose_sue():
    """Il proprietario, 30 dicembre 2026: «ogni sezione abbia la propria dignità senza ripetizione di informazioni». Strategie: i numeri di tutte e i comandi dei
    conti; Dettagli: il confronto e una strategia alla volta. Niente di quello che c'era si perde: ogni pezzo sta in un posto solo."""
    strategie, dettagli = leggi("strategie/Strategie.tsx"), leggi("dettagli/Dettagli.tsx")
    for solo_qui in ("<ProvaPulsanti", "<SchedaStrategia", "<QuadroCrypto"):
        assert solo_qui in strategie and solo_qui not in dettagli
    for solo_li in ("<CurveA100", "<Paper6", "<ConfrontoGiorni", "<Ribilancio", "<ContoDemo", "<Eventi"):
        assert solo_li in dettagli and solo_li not in strategie
    assert "<ConfrontoBreve" not in strategie + dettagli        # G1 demo contro G1 paper: tolto dalla prima pagina, resta giorno per giorno nei Dettagli di G1 demo
    for f in ("strategie/StrategieAzioni.tsx",):
        assert "<CurveA100" not in leggi(f)
    for pezzo in ("<ContoSecondoDemo", "<StrategieDentro", "<PassatoInNumeri", "<NottiDemo", "<UltimoCambio"):
        assert pezzo in leggi("dettagli/DettagliAzioni.tsx")


def test_lo_storico_ha_la_forma_giusta():
    s = json.loads((APP / "data" / "agenti.json").read_text(encoding="utf-8"))["salvataggi"]
    assert len(s) > 100 and [x[0] for x in s] == sorted(x[0] for x in s)
    noti = {"revisore", "ordini", "confronto", "allocatore", "regista", "scout"}
    for t, sha, titolo, indizi in s:
        assert t > 1_790_000_000 and re.fullmatch(r"[0-9a-f]{7}", sha) and titolo and set(indizi) <= noti
        assert "@" not in titolo and "://" not in titolo


CASI = [
    ("prove 333, 334 e 335: regole scritte prima (Ether contro Bitcoin, marea del volume, flusso degli acquisti); idee 378-383", ["scout regole 333,334,335 -"]),
    ("prova 333: punti chiusi prima del calcolo", ["ricercatore controllo 333 -"]),
    ("prova 333: no (Ether contro Bitcoin)", ["ricercatore calcolo 333 no"]),
    ("prova 330: sotto l'esame ma positiva ogni anno e in guadagno quando F5 perde (le sorelle di chi esplode)", ["ricercatore calcolo 330 quasi"]),
    ("prove 325 e 327: regole scritte prima; 329: punti chiusi prima del calcolo; il blocco dello scout non ferma piu' il conteggio dei casi",
     ["scout regole 325,327 -", "ricercatore controllo 329 -"]),
    ("Azioni: prova 232 (stesso giorno della settimana) non passa il 2017-2024", ["ricercatore calcolo 232 no"]),
    ("Azioni: regole delle sei prove dai video di Irimi Labs (237-242), prima del calcolo", ["scout regole 237,238,239,240,241,242 -"]),
    ("prova 314: revisione PASS tecnico; criterio del periodo chiuso scritto prima di aprire", ["revisore revisione 314 passa"]),
    ("prova 338 (miglioratore): regole scritte prima (F5 con la tendenza senza vendere le monete che salgono)", ["miglioratore regole 338 -"]),
    ("prova 338 (miglioratore): no (F5 con la tendenza senza vendere le monete che salgono)", ["miglioratore calcolo 338 no"]),
    ("diario: giro delle 16:17", []),
]


@pytest.mark.skipif(not shutil.which("node") or not (DASH / "node_modules" / "typescript").exists(), reason="serve node con le dipendenze della dashboard")
def test_i_titoli_si_leggono_come_devono(tmp_path):
    prova = tmp_path / "prova.js"
    prova.write_text("""
const ts = require(process.argv[2] + '/node_modules/typescript'), fs = require('fs');
const js = ts.transpileModule(fs.readFileSync(process.argv[2] + '/app/lib/agenti.ts', 'utf8'), { compilerOptions: { module: 'commonjs', target: 'es2022' } }).outputText;
const M = { exports: {} };
new Function('require', 'module', 'exports', js)((n) => (n.endsWith('.json') ? { default: { salvataggi: [] }, salvataggi: [] } : {}), M, M.exports);
const casi = JSON.parse(fs.readFileSync(0, 'utf8'));
console.log(JSON.stringify(casi.map((t) => M.exports.eventiDi([1, 'abcdef0', t, []]).filter((e) => e.fase).map((e) => `${e.da} ${e.fase} ${e.prove} ${e.esito ?? '-'}`))));
""", encoding="utf-8")
    r = subprocess.run(["node", str(prova), str(DASH)], input=json.dumps([c[0] for c in CASI]), capture_output=True, text=True, timeout=60, check=True)
    assert json.loads(r.stdout) == [c[1] for c in CASI]


def test_vercel_costruisce_quando_c_e_qualcosa_da_pubblicare(tmp_path):
    """Un commit della dashboard rifiutato da Vercel va online con il primo commit accettato dopo, anche se tocca altro (backlog P51)."""
    script = DASH / "strumenti" / "da_pubblicare.sh"
    assert json.loads((DASH / "vercel.json").read_text(encoding="utf-8")) == {"ignoreCommand": "bash strumenti/da_pubblicare.sh"}
    g = lambda *a, dove=tmp_path / "casa": subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", *a], cwd=dove, capture_output=True, text=True, check=True).stdout.strip()
    (tmp_path / "casa" / "dashboard").mkdir(parents=True)
    g("init", "-q", "-b", "ramo")
    g("config", "uploadpack.allowAnySHA1InWant", "true")
    sha = []
    for nome, testo in (("dashboard/a", "1"), ("ricerca", "1"), ("dashboard/a", "2"), ("ricerca", "2"), ("ricerca", "3")):
        (tmp_path / "casa" / nome).write_text(testo, encoding="utf-8")
        g("add", "-A")
        g("commit", "-q", "-m", nome)
        sha.append(g("rev-parse", "HEAD"))
    casa = f"file://{tmp_path / 'casa'}"
    g("clone", "-q", "--depth=2", "-b", "ramo", casa, str(tmp_path / "vercel"), dove=tmp_path)
    chiedi = lambda prima: subprocess.run(["bash", str(script)], cwd=tmp_path / "vercel" / "dashboard", env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(tmp_path), "ORIGINE": casa,
                                                                                                    "VERCEL_GIT_PREVIOUS_SHA": prima}, capture_output=True).returncode
    assert chiedi(sha[1]) == 1          # l'ultima pubblicazione è prima del cambio della dashboard: si costruisce
    assert chiedi(sha[2]) == 0          # il cambio è già online: si salta
    assert chiedi("") == 0 and chiedi("0" * 40) == 0     # senza sapere qual è, la regola di prima: questo commit non tocca la dashboard


def test_le_domande_per_il_proprietario_sono_leggibili():
    """Il proprietario, 30 dicembre 2026: «se hai delle domande per me mettile da qualche parte nella Dashboard». Un file per area in `domande/`: corte, con il
    consiglio, cosa succede se non risponde e risposte pronte; niente segreti né indirizzi email (il repository è pubblico)."""
    radice = DASH.parent
    assert "id: 'domande'" in leggi("aggiunte.tsx") and "<AvvisoDomande" in leggi("DashboardShell.tsx")
    for area in ("crypto", "azioni", "forex"):
        testo = (radice / "domande" / f"{area}.json").read_text(encoding="utf-8")
        d = json.loads(testo)
        assert "@" not in testo and not re.search(r"[A-Za-z0-9]{28,}", testo)
        assert len(d["domande"]) <= 8 and len(d["risposte"]) <= 10 and len({x["id"] for x in d["domande"]}) == len(d["domande"])
        for x in d["domande"]:
            assert set(x) >= {"id", "titolo", "testo", "consiglio", "seNo", "opzioni", "del"} and x["titolo"].endswith("?") and len(x["testo"]) < 420
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", x["del"]) and 1 <= len(x["opzioni"]) <= 4
        for x in d["daFare"]:
            assert set(x) >= {"titolo", "dove", "tempo", "sblocca"}
        for x in d["risposte"]:
            assert set(x) >= {"titolo", "risposta", "del", "fatto"}


def test_le_risposte_dalla_dashboard_arrivano_pulite(tmp_path):
    """Un tocco in dashboard -> Firebase `/risposte` -> `domande/risposte.json` -> la sessione (scripts/leggi_risposte.py)."""
    from scripts import leggi_risposte as lr

    grezze = {"crypto": {"demo": {"scelta": "Spegni  i due\nconti demo", "ora": 1798660000000}, "Brutto/id": {"scelta": "x", "ora": 1}, "lunga": {"scelta": "x" * 300, "ora": 1},
                         "senza": {"scelta": "x"}, "vero": {"scelta": "x", "ora": True}, "enorme": {"scelta": "x", "ora": 1e300}}, "altro": {"a": {"scelta": "x", "ora": 1}}}
    p = lr.pulite(grezze)
    assert p == {"crypto": {"demo": {"scelta": "Spegni i due conti demo", "ora": "2026-12-30T19:46:40Z"}}}
    assert lr.pulite(None) == {} == lr.pulite({"crypto": "x"})
    domanda = {"id": "demo", "del": "2026-12-30", "titolo": "I demo?", "opzioni": ["Spegni i due conti demo", "Cambierei il punto "]}
    (tmp_path / "crypto.json").write_text(json.dumps({"domande": [domanda]}), encoding="utf-8")
    (tmp_path / "azioni.json").write_text(json.dumps({"domande": []}), encoding="utf-8")
    assert lr.nuove(tmp_path) == []
    (tmp_path / "risposte.json").write_text(json.dumps(p), encoding="utf-8")
    assert len(lr.nuove(tmp_path)) == 1 and "chiedere" not in lr.nuove(tmp_path)[0]
    (tmp_path / "risposte.json").write_text(json.dumps({"crypto": {"demo": {"scelta": "Altro", "ora": "2026-12-31T08:00:00Z"}, "chiusa": {"scelta": "Sì", "ora": "2026-12-31T08:00:00Z"}}}), encoding="utf-8")
    assert len(lr.nuove(tmp_path)) == 1 and "chiedere" in lr.nuove(tmp_path)[0]
    # un identificativo riusato: la risposta data prima della domanda non vale
    (tmp_path / "risposte.json").write_text(json.dumps({"crypto": {"demo": {"scelta": "Spegni i due conti demo", "ora": "2026-12-01T08:00:00Z"}}}), encoding="utf-8")
    assert lr.nuove(tmp_path) == []
    lavoro = (DASH.parent / ".github" / "workflows" / "snapshot.yml").read_text(encoding="utf-8")
    assert "python -m scripts.leggi_risposte" in lavoro and "git add domande/risposte.json" in lavoro


def test_la_pagina_mostra_solo_le_domande_aperte_e_i_numeri_dicono_la_stessa_cosa():
    """Il proprietario, 31 dicembre 2026: «il numero in alto è fuorviante, dice 3 ma ne vedo due, io voglio vedere solo le domande aperte e per ogni domanda devi poter anche prevedere un campo libero»."""
    pagina, lib = leggi("domande/Domande.tsx"), (DASH / "app" / "lib" / "domande.ts").read_text(encoding="utf-8")
    assert pagina.count("aperte(") == 2 and "c + a" not in pagina and "inAttesa" not in pagina + lib     # un conto solo, dell'area che si guarda
    assert "<textarea" in pagina and "maxLength={RISPOSTA_MASSIMA}" in pagina
    corpo = pagina[pagina.index("export default function Domande("):pagina.index("export function Passato(")]
    assert "risposte.map" not in corpo and "daFare" not in corpo                                          # il passato sta in Archivio
    assert "p.id === 'archivio' ? conPassato(p)" in leggi("aggiunte.tsx") and "<a.Conto />" in leggi("DashboardShell.tsx")
    for area in ("crypto", "azioni", "forex"):                                                                     # una domanda già risposta non resta in lista
        d = json.loads((DASH.parent / "domande" / f"{area}.json").read_text(encoding="utf-8"))
        assert not {x["titolo"] for x in d["domande"]} & {x["titolo"] for x in d["risposte"]}


def test_una_risposta_scritta_a_mano_arriva_intera_e_senza_segreti():
    from scripts import leggi_risposte as lr
    ora = 1798660000000
    p = lr.pulite({"crypto": {"demo": {"scelta": "a" * 238 + " b", "ora": ora}, "demo--2": {"scelta": " seconda", "ora": ora}, "demo--3": {"scelta": " terza", "ora": ora}, "sola--2": {"scelta": "x", "ora": ora}}})
    assert p == {"crypto": {"demo": {"scelta": "a" * 238 + " b seconda terza", "ora": "2026-12-30T19:46:40Z"}}}
    finta = "Ab3" * 20                                                                                   # il file è pubblico: una chiave scritta per sbaglio non ci arriva
    p = lr.pulite({"crypto": {"demo": {"scelta": f"la chiave è {finta} e scrivi a nome.cognome@esempio.it, ma tieni F5", "ora": ora}}})
    assert p["crypto"]["demo"]["scelta"] == "la chiave è [tolto] e scrivi a [tolto], ma tieni F5"


def test_una_risposta_a_una_domanda_sostituita_non_si_perde(tmp_path):
    """31 dicembre 2026: il proprietario aveva risposto alla stock, la domanda è stata sostituita e la risposta è rimasta senza che nessuno la vedesse."""
    from scripts import leggi_risposte as lr
    (tmp_path / "crypto.json").write_text(json.dumps({"domande": [], "risposte": [{"id": "letta", "titolo": "x"}]}), encoding="utf-8")
    (tmp_path / "azioni.json").write_text(json.dumps({"domande": [{"id": "nuova", "del": "2027-01-02", "titolo": "?", "opzioni": ["Sì"]}]}), encoding="utf-8")
    ora = "2027-01-02T08:00:00Z"
    (tmp_path / "risposte.json").write_text(json.dumps({"crypto": {"letta": {"scelta": "Sì", "ora": ora}, "vecchia": {"scelta": "Sì", "ora": "2026-12-30T08:00:00Z"}},
                                                        "azioni": {"sostituita": {"scelta": "Sì, togli", "ora": ora}}}), encoding="utf-8")
    righe = lr.nuove(tmp_path)
    assert len(righe) == 1 and "sostituita: domanda non più in elenco -> «Sì, togli»" in righe[0]


def test_una_risposta_tolta_sparisce_dal_file(tmp_path, monkeypatch):
    """C497 (30 dicembre 2026): tolta l'unica risposta, il file si svuota; se Firebase non risponde resta com'è."""
    import sys

    import bot.core.firebase_client as fc
    from scripts import leggi_risposte as lr

    class Finto:
        risposta = (True, None)

        def leggi_rtdb_davvero(self, percorso):
            assert percorso == "/risposte"
            return self.risposta

    finto = Finto()
    monkeypatch.setattr(fc, "get_firebase", lambda: finto)
    monkeypatch.setattr(lr, "FILE", tmp_path / "risposte.json")
    monkeypatch.setattr(sys, "argv", ["leggi_risposte"])
    finto.risposta = (True, {"crypto": {"demo": {"scelta": "Sì", "ora": 1798660000000}}})
    assert lr.main() == 0 and "Sì" in lr.FILE.read_text(encoding="utf-8")
    finto.risposta = (False, None)
    assert lr.main() == 0 and "Sì" in lr.FILE.read_text(encoding="utf-8")
    finto.risposta = (True, None)
    assert lr.main() == 0 and json.loads(lr.FILE.read_text(encoding="utf-8")) == {}


def test_l_installatore_e_nella_mappa_degli_agenti():
    """Il proprietario, 31 dicembre 2026: «ricordati di aggiornare poi anche la Dashboard lista agenti con questo nuovo». Fra il guardiano e la macchina, nelle due aree; si accende dai titoli dei salvataggi."""
    testo = (DASH / "app" / "lib" / "agenti.ts").read_text(encoding="utf-8")
    assert testo.count("id: 'installatore', nome: 'Installatore'") == 1 and "'ordini', 'installatore', 'macchina'" in testo
    assert "installatore: /installazione delle azioni|ordine d'installazione/i" in testo and "  installatore: <>" in leggi("agenti/icone.tsx")


def test_i_demo_sono_fuori_dalla_classifica():
    """Il proprietario, 30 dicembre 2026 (risposta data dalla dashboard): «Tieni i demo solo come prova degli ordini, fuori dalla classifica»."""
    assert "s.tipo !== 'demo' || s.finto" in leggi("quadro/QuadroCrypto.tsx")
    assert "s.tipo === 'paper' && !s.finto" in leggi("dettagli/Dettagli.tsx")
    assert "s.tipo === 'demo'" in leggi("strategie/Strategie.tsx")          # restano accesi e visibili, con i loro pulsanti
    # 31 dicembre 2026: la scheda del demo diceva ancora «prezzi veri»; deve dire a cosa serve e dove si guarda il guadagno
    testo = (DASH / "app" / "lib" / "strategie.ts").read_text(encoding="utf-8")
    assert testo.count("Non dice quanto si guadagna: sul demo mancano alcune monete e i prezzi sono suoi") == 2 and "ordini e prezzi veri" not in testo


def test_il_forex_ha_la_sua_sezione_e_le_sue_risposte_arrivano(tmp_path):
    """1° gennaio 2027: la sessione del forex aveva una domanda per il proprietario che la dashboard non mostrava. Le risposte passano dal ramo delle crypto con `forex-` davanti, che le regole di Firebase già pubblicate accettano."""
    from scripts import leggi_risposte as lr
    app = APP
    assert "AREA_FOREX]" in (app / "components" / "aree.ts").read_text(encoding="utf-8")
    sito = (app / "lib" / "domande.ts").read_text(encoding="utf-8")
    assert "const FOREX = 'forex-';" in sito and "ramoDi(area)" in sito and "'forex'" not in (DASH.parent / "firebase" / "database.rules.json").read_text(encoding="utf-8")
    p = lr.pulite({"crypto": {"demo": {"scelta": "Sì", "ora": 1_800_000_000_000}, "forex-dollaro": {"scelta": "Tienila ", "ora": 1_800_000_000_000}, "forex-dollaro--2": {"scelta": "da parte", "ora": 1_800_000_000_000}}})
    assert set(p["crypto"]) == {"demo"} and p["forex"]["dollaro"]["scelta"] == "Tienila da parte"
    for area in ("crypto", "azioni"):
        d = json.loads((DASH.parent / "domande" / f"{area}.json").read_text(encoding="utf-8"))
        assert not [x["id"] for x in d["domande"] if x["id"].startswith("forex-")]
    d = json.loads((DASH.parent / "domande" / "forex.json").read_text(encoding="utf-8"))
    assert all(len(f"{x['id']}--4") <= 40 for x in d["domande"])
