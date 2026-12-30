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


def test_la_pagina_agenti_e_il_quadro_ci_sono_nelle_due_aree():
    aree = (APP / "components" / "aree.ts").read_text(encoding="utf-8")
    assert "conAggiunteCrypto(AREA_CRYPTO), conAggiunteAzioni(AREA_AZIONI)" in aree
    aggiunte = (APP / "components" / "aggiunte.tsx").read_text(encoding="utf-8")
    assert "id: 'agenti'" in aggiunte and "conAgenti(area, AgentiAzioni, QuadroAzioni)" in aggiunte and "conAgenti(area, AgentiCrypto)" in aggiunte
    assert "<QuadroCrypto" in (APP / "components" / "strategie" / "Strategie.tsx").read_text(encoding="utf-8")


def test_i_dettagli_di_prima_ci_sono_ancora():
    pagina = (APP / "components" / "strategie" / "Strategie.tsx").read_text(encoding="utf-8")
    for pezzo in ("<ProvaPulsanti", "<SchedaStrategia", "<CurveA100", "<ConfrontoBreve"):
        assert pezzo in pagina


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
