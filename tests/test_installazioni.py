"""Le installazioni delle azioni in autonomia (il proprietario, 31 dicembre 2026: «voglio che le faccia tu in autonomia [...] un agente dedicato a quello con un compito preciso [...] che non può da solo decidere»):
`scripts/installa_azioni.py` sulla macchina, `scripts/ordina_installazione.py` e l'agente `installer` nelle sessioni. C524-C533: `reviews/reports/2026-12-31-installatore.md`."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from scripts import installa_azioni as ia

RADICE = Path(__file__).resolve().parents[1]
ORA = datetime(2026, 12, 31, 14, 0, tzinfo=timezone.utc)          # le 9 di New York, giovedì
RAPPORTO = "stock/revisioni/r.md"
CODICE = "stock/demo2/esegui.py"


def _git(dove, *a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=dove, check=True, capture_output=True, text=True).stdout.strip()


def _salva(repo, **file):
    for f, t in file.items():
        f = {"codice": CODICE, "rapporto": RAPPORTO, "installatore": ia.INSTALLATORE, "elenco": ia.ELENCO, "nota": "stock/demo2/macchina/NOTE.md", "test": "stock/demo2/macchina/test_x.py", "altro": "altro.txt"}[f]
        (repo / f).parent.mkdir(parents=True, exist_ok=True)
        (repo / f).write_text(t)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "x")
    return _git(repo, "rev-parse", "HEAD")


@pytest.fixture
def macchina(tmp_path, monkeypatch):
    """Un repository piccolo, una macchina finta sotto tmp_path con tre versioni, e un esecutore che fa davvero git e finge il resto (l'installatore finto tiene le ultime tre versioni, come quello vero)."""
    repo, base, servizi, chiavi, memoria, lavoro = (tmp_path / x for x in ("repo", "base", "systemd", "etc", "memoria", "lavoro"))
    _git(tmp_path, "init", "-q", str(repo))
    prima = _salva(repo, codice="vende anche la 20", installatore="x", elenco=f"{CODICE}\n")
    commit = _salva(repo, codice="giusto", rapporto="Verdetto: **APPROVE**")
    _salva(repo, altro="dopo")
    for d in (servizi, chiavi, lavoro, base):
        d.mkdir()
    for v in ("v-1", "v-2", "v-3"):
        (base / v / "codice").mkdir(parents=True)
        (base / v / "codice" / "VERSIONE").write_text("0000000, vecchia")
    (base / "attuale").symlink_to(base / "v-3")
    unita = servizi / "trading-stock-demo2.service"
    unita.write_text("vecchio")
    (servizi / "trading-stock.service").write_text("primo demo")
    k1, k2 = chiavi / "conto1.conf", chiavi / "conto2.conf"
    for k in (k1, k2):
        k.write_text(f"ALTRO=x\nAPCA_BASE_URL={ia.SOLO_DEMO}\n")
    for nome, v in {"RADICE": repo, "ORDINE": repo / "ordine.json", "MEMORIA": memoria, "CHIAVI": (k1, k2), "BASE": base, "SERVIZI": servizi, "CARTELLA_LAVORO": lavoro}.items():
        monkeypatch.setattr(ia, nome, v)
    monkeypatch.setattr(ia.os, "geteuid", lambda: 0)

    class M:
        registro, guasto, spenta, n = "PROVA, TUTTO A POSTO", False, None, 3
        fatti: list = []

        def esegui(self, cmd, timeout=300, cartella=None):
            self.fatti.append(cmd)
            if cmd[0] == "git":
                r = subprocess.run(cmd, capture_output=True, text=True)
                return r.returncode, r.stdout + r.stderr
            if cmd[0] == "bash":
                albero = Path(cartella)
                assert (albero / CODICE).exists() and not (albero / "altro.txt").exists()        # la versione ordinata, e solo la cartella delle azioni
                self.n += 1
                nuova = base / f"v-{self.n}"
                (nuova / "codice").mkdir(parents=True)
                (nuova / "codice" / "VERSIONE").write_text(f"{_git(albero, 'rev-parse', '--short', 'HEAD')}, installata oggi")
                (nuova / "codice" / "esegui.py").write_text((albero / CODICE).read_text())
                if self.guasto:
                    return 1, "NO: qualcosa"
                (base / "attuale").unlink()
                (base / "attuale").symlink_to(nuova)
                unita.write_text("nuovo")
                for v in sorted(base.glob("v-*"))[:-3]:
                    shutil.rmtree(v)
            if self.spenta and cmd[:2] == self.spenta:
                raise KeyboardInterrupt
            return 0, self.registro if cmd[0] == "journalctl" else ""

        def stato(self):
            a = Path(ia.os.readlink(base / "attuale")).name
            return a, (base / a / "codice").is_dir(), unita.read_text()

        def ordina(self, **cambi):
            o = {"area": "azioni", "commit": commit, "parti": ["demo2"], "revisione": RAPPORTO, "cosa": "prova", "ordinata": "2026-12-31T13:00:00Z", "ordinata_da": "sessione"} | cambi
            ia.ORDINE.write_text(json.dumps(o))
    m = M()
    m.fatti, m.repo, m.k2, m.commit, m.prima, m.base, m.lavoro, m.memoria = [], repo, k2, commit, prima, base, lavoro, memoria
    m.ordina()
    return m


COM_ERA = ("v-3", True, "vecchio")


def _lanciati(m):
    return [c for c in m.fatti if c[0] in ("bash", "runuser", "systemctl")]


def _pulita(m):
    return not list(m.lavoro.iterdir()) and len(_git(m.repo, "worktree", "list").splitlines()) == 1 and not (m.memoria / "in_corso").exists()


def test_installa_la_versione_ordinata_e_lo_scrive(macchina, capsys):
    assert ia.principale(ORA, macchina.esegui) == 0
    assert macchina.stato() == ("v-4", True, "nuovo") and "INSTALLATA la versione" in capsys.readouterr().out
    assert (macchina.base / "attuale/codice/esegui.py").read_text() == "giusto" and _pulita(macchina)
    assert not [c for c in macchina.fatti if c[0] == "systemctl" and c[1] in ("enable", "disable", "restart", "stop", "mask")]
    macchina.fatti.clear()
    assert ia.principale(ORA + timedelta(hours=1), macchina.esegui) == 0 and not _lanciati(macchina)        # la seconda volta non fa niente
    assert "GIÀ INSTALLATA" in capsys.readouterr().out
    (macchina.base / "attuale/codice/VERSIONE").write_text("1111111, rimessa a mano")                         # C532: ne ha rimessa un'altra il proprietario
    assert ia.principale(ORA + timedelta(hours=2), macchina.esegui) == 0 and _lanciati(macchina)


@pytest.mark.parametrize("guasto,registro", [(True, "PROVA, TUTTO A POSTO"), (False, "PROVA, PROBLEMI: conto")])
def test_anche_dopo_sei_prove_a_vuoto_resta_la_versione_di_prima(macchina, capsys, guasto, registro):
    """C524: l'installatore tiene le ultime tre versioni; senza togliere quelle bocciate, alla terza prova cancellava quella in uso."""
    macchina.guasto, macchina.registro = guasto, registro
    for _ in range(6):
        assert ia.principale(ORA, macchina.esegui) == 1
        fuori = capsys.readouterr().out
        assert macchina.stato() == COM_ERA and "rimessa la versione di prima" in fuori and "NON INSTALLATA" in fuori and _pulita(macchina)
    macchina.guasto, macchina.registro = False, "PROVA, TUTTO A POSTO"
    assert ia.principale(ORA, macchina.esegui) == 0 and macchina.stato()[1:] == (True, "nuovo")


@pytest.mark.parametrize("cambi,parola", [
    ({"commit": "0" * 40}, "non è nel ramo"), ({"commit": "abc"}, "scritto male"), ({"area": "crypto"}, "scritto male"), ({"ordinata": "2026-12-28T13:00:00Z"}, "ordine nuovo"),
    ({"ordinata": "2027-01-05T13:00:00Z"}, "ordine nuovo"), ({"revisione": "stock/revisioni/manca.md"}, "non approva"), ({"revisione": "stock/servizio/installa.sh"}, "rapporto"),
    ({"revisione": "stock/revisioni/../r.md"}, "rapporto"), ({"ordinata_da": " "}, "chi l'ha dato"), ({"cosa": ""}, "chi l'ha dato"),
    ({"parti": []}, "parti"), ({"parti": ["demo1"]}, "parti"), ({"parti": ["demo1", "demo2"]}, "parti"), ({"parti": "demo2"}, "parti")])
def test_un_ordine_che_non_e_a_posto_non_tocca_niente(macchina, capsys, cambi, parola):
    macchina.ordina(**cambi)
    assert ia.principale(ORA, macchina.esegui) == 1 and parola in capsys.readouterr().out
    assert not _lanciati(macchina) and macchina.stato() == COM_ERA


def test_si_installa_solo_la_versione_rivista_ne_prima_ne_dopo(macchina, capsys):
    """C525: il 31 dicembre con il rapporto giusto sarebbe passata anche la versione di venti minuti prima, che vendeva una strategia che il proprietario teneva."""
    macchina.ordina(commit=macchina.prima)
    assert ia.principale(ORA, macchina.esegui) == 1 and "non è quella rivista" in capsys.readouterr().out
    for cosa in ("codice", "installatore", "elenco"):
        macchina.ordina(commit=_salva(macchina.repo, **{cosa: f"{CODICE}\nstock/demo2/macchina/nuovo.py\n" if cosa == "elenco" else "mai rivisto"}))
        assert ia.principale(ORA, macchina.esegui) == 1 and "non è quella rivista" in capsys.readouterr().out
        _salva(macchina.repo, codice="giusto", installatore="x", elenco=f"{CODICE}\n")
    assert not _lanciati(macchina)
    macchina.ordina(commit=_salva(macchina.repo, nota="solo parole", test="solo un test"))                  # note e test non sono codice che gira
    assert ia.principale(ORA, macchina.esegui) == 0


@pytest.mark.parametrize("testo,si", [("**REQUEST CHANGES**, per arrivare a un APPROVE servono due cose", False), ("niente", False), ("prima REQUEST CHANGES, poi APPROVE\n\n**INSTALLABILE: demo2**\n", True),
                                      ("INSTALLABILE: demo1", False), ("APPROVE\n\nINSTALLABILE: demo2\n\n## Seconda passata\nREQUEST CHANGES", False)])
def test_il_rapporto_deve_approvare_davvero(macchina, testo, si):
    _salva(macchina.repo, rapporto=testo)
    assert ia.principale(ORA, macchina.esegui) == (0 if si else 1) and bool(_lanciati(macchina)) == si


@pytest.mark.parametrize("dove", [["bash"], ["systemctl", "start"]])
def test_se_la_macchina_si_spegne_a_meta_la_volta_dopo_torna_com_era(macchina, monkeypatch, capsys, dove):
    """C528: la richiesta riparte da sola al riavvio. Prima di tutto, anche dei minuti vietati, si rimette quello che c'era: la versione mai provata non deve restare in uso."""
    vero = ia.rimetti_com_era
    monkeypatch.setattr(ia, "rimetti_com_era", lambda *_a: None)                                            # la corrente è andata via: nessuno ha potuto rimettere niente
    macchina.spenta = dove if len(dove) == 2 else None
    originale = macchina.esegui

    def esegui(cmd, *a, **k):
        r = originale(cmd, *a, **k)
        if len(dove) == 1 and cmd[0] == dove[0]:
            raise KeyboardInterrupt
        return r
    with pytest.raises(KeyboardInterrupt):
        ia.principale(ORA, esegui)
    assert macchina.stato()[0] == "v-4"
    monkeypatch.setattr(ia, "rimetti_com_era", vero)
    macchina.spenta = None
    assert ia.principale(datetime(2026, 12, 31, 20, 30, tzinfo=timezone.utc), macchina.esegui) == 3            # le 15:30 di New York
    assert macchina.stato() == COM_ERA and "interrotta a metà" in capsys.readouterr().out and _pulita(macchina)


def test_se_la_corrente_va_via_mentre_si_cancella_la_memoria_non_si_blocca_tutto(macchina, monkeypatch):
    """C538: a metà cancellazione restava una memoria senza stato, e ogni ordine dopo si fermava lì."""
    vero = shutil.rmtree

    def cade(p, *a, **k):
        if Path(p).name.startswith("in_corso.finito") and Path(p).exists():
            (Path(p) / "stato.json").unlink()
            raise KeyboardInterrupt
        return vero(p, *a, **k)
    monkeypatch.setattr(ia.shutil, "rmtree", cade)
    with pytest.raises(KeyboardInterrupt):
        ia.principale(ORA, macchina.esegui)
    monkeypatch.setattr(ia.shutil, "rmtree", vero)
    assert ia.principale(ORA, macchina.esegui) == 0 and macchina.stato()[1:] == (True, "nuovo")


def test_se_e_in_uso_una_versione_troppo_vecchia_non_si_comincia(macchina, capsys):
    """C540: l'installatore tiene le ultime tre: quella in uso sparirebbe e non si potrebbe tornare indietro."""
    (macchina.base / "attuale").unlink()
    (macchina.base / "attuale").symlink_to(macchina.base / "v-1")
    assert ia.principale(ORA, macchina.esegui) == 1 and "ultime due versioni" in capsys.readouterr().out
    assert macchina.stato()[0] == "v-1" and not [c for c in macchina.fatti if c[0] == "bash"]


def test_a_disco_pieno_il_collegamento_torna_lo_stesso(macchina, monkeypatch):
    """C527."""
    macchina.registro = "PROVA, PROBLEMI"

    def pieno(*_a):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(ia, "scrivi", pieno)
    with pytest.raises(OSError):
        ia.principale(ORA, macchina.esegui)
    assert macchina.stato()[:2] == ("v-3", True) and (macchina.memoria / "in_corso").exists()                   # il resto si rimette alla prossima volta
    monkeypatch.undo()


def test_il_primo_demo_non_si_tocca_mai(macchina):
    macchina.registro = "PROVA, PROBLEMI"
    f = ia.SERVIZI / "trading-stock.service"
    data = f.stat().st_mtime_ns
    ia.principale(ORA, macchina.esegui)
    assert f.read_text() == "primo demo" and f.stat().st_mtime_ns == data


def test_mai_su_un_conto_vero(macchina, capsys):
    macchina.k2.write_text("ALTRO=x\nAPCA_BASE_URL=https://api.alpaca.markets\n")
    assert ia.principale(ORA, macchina.esegui) == 1 and "conto vero" in capsys.readouterr().out and not _lanciati(macchina)


@pytest.mark.parametrize("ora,si", [("2026-12-31T20:30:00", False), ("2026-12-31T17:11:00", False), ("2026-12-31T17:40:00", False), ("2026-12-31T21:30:00", True), ("2027-01-02T20:30:00", True), ("2027-07-01T19:30:00", False)])
def test_non_mentre_i_demo_comprano_e_vendono(ora, si):
    """L'ora è quella di New York, con l'ora legale; sabato e domenica si può."""
    t = datetime.fromisoformat(ora).replace(tzinfo=timezone.utc)
    if si:
        ia.non_adesso(t)
    else:
        with pytest.raises(ia.No) as e:
            ia.non_adesso(t)
        assert e.value.codice == 3


def test_un_programma_fermo_si_ferma_con_i_suoi_figli(tmp_path, monkeypatch):
    f = tmp_path / "vivo"
    codice, testo = ia.comando(["bash", "-c", f"(sleep 2; touch {f}) & sleep 30"], 0.5)
    assert codice == 124 and "fermo da oltre" in testo
    time.sleep(2.2)
    assert not f.exists()
    monkeypatch.setenv("UNA_CHIAVE_DEL_BOT", "x")
    assert "UNA_CHIAVE_DEL_BOT" not in ia.comando(["bash", "-c", "set"])[1]
    assert ia.TEMPO_S + 60 < 900


def test_fuori_dalla_macchina_non_fa_niente(macchina, monkeypatch, tmp_path):
    monkeypatch.setattr(ia, "CHIAVI", (tmp_path / "no", tmp_path / "no2"))
    assert ia.principale(ORA, lambda *a, **k: pytest.fail("ha lanciato qualcosa")) == 1


# ---- la sessione ----
def _sessione(tmp_path, monkeypatch):
    from scripts import ordina_installazione as oi
    casa, mia = tmp_path / "casa", tmp_path / "mia"
    _git(tmp_path, "init", "-q", "--bare", "-b", oi.RAMO, str(casa))
    _git(tmp_path, "clone", "-q", str(casa), str(mia))
    _git(mia, "checkout", "-q", "-B", oi.RAMO)
    _git(mia, "config", "user.name", "t")
    _git(mia, "config", "user.email", "t@t")
    for d in ("ops/requests", "ops/installazioni"):
        (mia / d).mkdir(parents=True)
    (mia / "ops/requests/0912-stato.req").write_text("stato")
    (mia / "ops/installazioni/azioni.json").write_text("{}")
    _git(mia, "add", "-A")
    _git(mia, "commit", "-qm", "ordine\n\nCo-Authored-By: X <x@x>")
    _git(mia, "push", "-q", "origin", oi.RAMO)
    monkeypatch.setattr(oi, "RADICE", mia)
    monkeypatch.setattr(oi, "RICHIESTE", mia / "ops/requests")
    monkeypatch.setattr(oi.macchina, "ORDINE", mia / "ops/installazioni/azioni.json")
    monkeypatch.setattr(oi.time, "sleep", lambda _s: None)
    return oi, casa, mia


ORDINATA = {"commit": "a" * 40, "ordinata_da": "sessione"}


def test_la_richiesta_parte_con_il_numero_giusto_e_la_firma_dell_ordine(tmp_path, monkeypatch):
    oi, casa, _ = _sessione(tmp_path, monkeypatch)
    assert oi.manda(ORDINATA).name == "0913-installa-azioni-aaaaaaaa.req"
    ultimo = _git(casa, "log", "-1", "--format=%B", oi.RAMO)
    assert "installazione delle azioni" in ultimo and "Co-Authored-By: X" in ultimo and _git(casa, "show", f"{oi.RAMO}:ops/requests/0913-installa-azioni-aaaaaaaa.req") == "installa-azioni"


def test_non_pubblica_altri_salvataggi_e_non_lascia_l_unione_a_meta(tmp_path, monkeypatch):
    """C530."""
    oi, casa, mia = _sessione(tmp_path, monkeypatch)
    (mia / "altro.txt").write_text("non ancora da pubblicare")
    _git(mia, "add", "-A")
    _git(mia, "commit", "-qm", "altro")
    with pytest.raises(oi.macchina.No, match="non ancora pubblicati"):
        oi.manda(ORDINATA)
    _git(mia, "push", "-q", "origin", oi.RAMO)
    terza = tmp_path / "terza"
    _git(tmp_path, "clone", "-q", "-b", oi.RAMO, str(casa), str(terza))
    (terza / "ops/requests/0913-installa-azioni-aaaaaaaa.req").write_text("un'altra cosa")
    _git(terza, "add", "-A")
    _git(terza, "commit", "-qm", "conflitto")
    _git(terza, "push", "-q", "origin", oi.RAMO)
    with pytest.raises(oi.macchina.No, match="non riesco a unire"):
        oi.manda(ORDINATA)
    assert not (mia / ".git" / "MERGE_HEAD").exists() and not _git(mia, "status", "--porcelain")


# ---- l'agente ----
def _gancio():
    s = importlib.util.spec_from_file_location("installatore", RADICE / ".claude" / "hooks" / "installatore.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def test_l_agente_puo_solo_eseguire_l_ordine():
    m = _gancio()
    bash = lambda c, chi="installer": m.motivo({"agent_type": chi, "tool_name": "Bash", "tool_input": {"command": c}})  # noqa: E731
    for modo in ("controlla", "esegui", "esito"):
        assert not bash(f"python3 -m scripts.ordina_installazione --{modo}")
    for c in ("git push", "rm -rf ops", "python3 -m scripts.ordina_installazione --esegui; git push", "python3 -m scripts.ordina_installazione --esegui && ls", "echo riavvia-bot > ops/requests/1.req",
              "python3 -m scripts.ordina_installazione", "sed -i s/a/b/ ops/installazioni/azioni.json", "python3 -m scripts.ordina_installazione --esegui\nls"):
        assert bash(c), c
    assert m.motivo({"agent_type": "installer", "tool_name": "Write", "tool_input": {"file_path": "ops/installazioni/azioni.json"}})
    assert not m.motivo({"agent_type": "installer", "tool_name": "Read", "tool_input": {}}) and not bash("git push", "strategy-scout") and not m.motivo({"tool_name": "Bash", "tool_input": {"command": "ls"}})
    testo = (RADICE / ".claude" / "agents" / "installer.md").read_text(encoding="utf-8")
    assert "\ntools: Read, Grep, Glob, Bash\n" in testo and "installatore.py" in (RADICE / ".claude" / "settings.json").read_text(encoding="utf-8")
    regole = (RADICE / "REGOLE_COMUNI.md").read_text(encoding="utf-8").split("## 5c.")[1].split("\n## ")[0]
    assert "agente generico" not in regole.replace("mai un agente generico", "")                                 # C529: il blocco guarda il nome dell'agente
    assert "INSTALLABILE: demo2" in (RADICE / ".claude" / "agents" / "live-path-reviewer.md").read_text(encoding="utf-8")


def test_la_voce_permessa_non_accetta_scelte_da_chi_chiede():
    from scripts.ops_agent import parse_allowlist
    voci = parse_allowlist((RADICE / "ops" / "allowlist.example").read_text(encoding="utf-8"))
    assert voci["installa-azioni"]["cmd"] == ".venv/bin/python -m scripts.installa_azioni" and not voci["installa-azioni"]["args"]
    nuove = {k: v for k, v in voci.items() if k.startswith("azioni-")}
    letture = ("dd if=/var/lib/trading-stock/ultimo_giro.json iflag=nofollow status=none", "runuser -u nobody -- cat /var/lib/trading-stock-demo2/", "cat /opt/trading-stock-demo2/", "grep -n ^CHIUSA /opt/trading-stock/", "journalctl ", "systemctl list-timers ")
    assert len(nuove) == 8 and all(v["cmd"].startswith(letture) and not v["args"] and "/etc/" not in v["cmd"] for v in nuove.values())


def test_l_attivazione_aggiunge_le_voci_una_volta_sola(tmp_path):
    repo = tmp_path / "r"
    (repo / "scripts").mkdir(parents=True)
    (repo / "ops").mkdir()
    (repo / "ops/allowlist").write_text("stato: x\nazioni-log: mio\n# azioni-timer: spenta da me")
    (repo / "ops/allowlist.example").write_text((RADICE / "ops/allowlist.example").read_text(encoding="utf-8"))
    testo = (RADICE / "scripts/abilita_installazioni.sh").read_text(encoding="utf-8")
    (repo / "scripts/a.sh").write_text(testo.replace('[ "$(id -u)" = 0 ]', "true"))
    for attese in ("7 voci nuove", "0 voci nuove"):
        fuori = subprocess.run(["bash", str(repo / "scripts/a.sh")], capture_output=True, text=True, check=True).stdout
        assert attese in fuori
    righe = (repo / "ops/allowlist").read_text().splitlines()
    assert righe[:3] == ["stato: x", "azioni-log: mio", "# azioni-timer: spenta da me"] and len(righe) == 10 and not [r for r in righe if r.startswith(("fast-gate", "reset"))]
    assert (repo / "ops/allowlist.prima").read_text().startswith("stato: x\nazioni-log: mio\n# azioni-timer") and "installa-azioni" not in (repo / "ops/allowlist.prima").read_text()
