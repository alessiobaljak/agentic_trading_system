"""L'AGENTE OPS — un canale di comando su una macchina che tiene le chiavi.

Questi test non chiedono "funziona?", chiedono "cosa succede se la richiesta e'
ostile?". Un canale che esegue comandi su una macchina con le chiavi dell'exchange
e' peggio del problema che risolve se sbagliato, e sbagliato non si vede: funziona
benissimo fino al giorno in cui esegue la cosa sbagliata.

Le tre proprieta' da difendere: la lista bianca comanda (e non sta nel repo), non
c'e' shell da iniettare, e niente segreti nelle risposte committate.
"""
import base64
import hashlib
import json
import time

import pytest

from scripts.ops_agent import (parse_allowlist, parse_request, redact, render,
                               resolve, truncate)

ALLOW = parse_allowlist("""
# commento
autopsy: .venv/bin/python -m scripts.gate_autopsy
log-bot: journalctl -u trading-bot.service -n 80 --no-pager +args
riavvia-bot: systemctl restart trading-bot.service
# fast-gate: bash scripts/fast_gate.sh --yes
""")


# ---- la lista bianca comanda --------------------------------------------- #
def test_a_known_key_resolves_to_its_command():
    cmd, refusal = resolve("autopsy", ALLOW)
    assert refusal == ""
    assert cmd[-1] == "scripts.gate_autopsy"


def test_an_unknown_key_is_refused_and_says_what_exists():
    """Un rifiuto muto sarebbe indistinguibile da un agente fermo: si aspetterebbe
    per ore una risposta che non arriva."""
    cmd, refusal = resolve("cancella-tutto", ALLOW)
    assert cmd is None and "non e' nella lista bianca" in refusal
    assert "autopsy" in refusal


def test_a_commented_entry_is_not_active():
    """Le voci distruttive sono commentate di proposito: devono restare inerti."""
    cmd, refusal = resolve("fast-gate", ALLOW)
    assert cmd is None and refusal


def test_an_empty_allowlist_refuses_everything():
    """Senza approvazione esplicita non si esegue nulla — e' il default voluto,
    non un caso degenere."""
    cmd, refusal = resolve("autopsy", {})
    assert cmd is None and refusal


# ---- non c'e' shell da iniettare ----------------------------------------- #
def test_shell_metacharacters_have_no_power():
    """Il comando viene da shlex.split ed e' eseguito senza shell: `;` e backtick
    restano caratteri, non operatori. Qui si verifica che non entrino nemmeno."""
    for ostile in ("autopsy; rm -rf /", "autopsy && cat .env", "autopsy | nc x 1",
                   "autopsy `cat .env`", "autopsy$(id)"):
        cmd, refusal = resolve(ostile, ALLOW)
        assert cmd is None, f"{ostile!r} non deve risolversi"
        assert refusal


def test_arguments_are_refused_where_not_declared():
    cmd, refusal = resolve("autopsy\n--evil", ALLOW)
    assert cmd is None and "non accetta argomenti" in refusal


def test_arguments_are_allowed_where_declared():
    cmd, refusal = resolve("log-bot\n-n\n200", ALLOW)
    assert refusal == "" and cmd[-2:] == ["-n", "200"]


def test_a_dangerous_argument_stops_the_whole_request():
    """Ripulire l'argomento e proseguire eseguirebbe qualcosa di diverso da cio'
    che e' stato chiesto: peggio che rifiutare."""
    for arg in ("; rm -rf /", "$(id)", "a b", "`x`", "--out=/tmp/x;id"):
        cmd, refusal = resolve(f"log-bot\n{arg}", ALLOW)
        assert cmd is None and "argomento rifiutato" in refusal


def test_path_traversal_is_refused():
    """`..` passa il filtro dei caratteri (punto e barra sono innocui presi
    singolarmente) ma insieme risalgono l'albero: con una voce che accetta un
    percorso, `../../.env` sarebbe esattamente il file che non deve uscire.
    Questo caso e' stato trovato da un test, non dalla lettura del codice."""
    for arg in ("../../etc/shadow", "../.env", "ops/../../.env"):
        cmd, refusal = resolve(f"log-bot\n{arg}", ALLOW)
        assert cmd is None and "risale l'albero" in refusal


def test_an_empty_request_is_refused():
    assert resolve("", ALLOW)[0] is None
    assert resolve("# solo commenti\n", ALLOW)[0] is None


def test_comments_and_blank_lines_are_ignored_in_a_request():
    cmd, refusal = resolve("\n# nota\nautopsy\n", ALLOW)
    assert refusal == "" and cmd


# ---- niente segreti nelle risposte --------------------------------------- #
def test_keys_are_redacted():
    """Il risultato finisce in un repo: un segreto committato e' compromesso per
    sempre, anche se il commit viene poi rimosso. Non basta che compaia «[OSCURATO]»:
    il segreto non deve esserci piu' (audit del 26 novembre 2026, salute-5)."""
    for veleno, segreto in (("BINANCE_API_SECRET=abc123xyz", "abc123xyz"),
                            ("ANTHROPIC_API_KEY: sk-ant-0123456789abcdef0123", "0123456789abcdef"),
                            ("password = hunter2", "hunter2"),
                            ("-----BEGIN RSA PRIVATE KEY-----", "RSA PRIVATE KEY")):
        uscita = redact(veleno)
        assert "[OSCURATO]" in uscita and segreto not in uscita


# ---- le chiavi private: via tutto il blocco, non solo la prima riga ------- #
# Audit del 26 novembre 2026 (salute-5): redact toglieva solo la riga BEGIN, e il corpo
# della chiave, cioe' il segreto, sarebbe finito nel repository pubblico. Le chiavi di
# questi test sono FINTE: il corpo e' calcolato da una parola con sha256, e le righe
# BEGIN ed END si compongono qui, cosi' nel file non c'e' niente che somigli a una chiave.
GIORNALE = "Nov 27 12:00:00 Trading-Agent python3[1234]: "
TIPI_DI_CHIAVE = ["PRIVATE KEY", "RSA PRIVATE KEY", "EC PRIVATE KEY", "DSA PRIVATE KEY",
                  "ED25519 PRIVATE KEY", "OPENSSH PRIVATE KEY", "ENCRYPTED PRIVATE KEY",
                  "PGP PRIVATE KEY BLOCK"]


def _riga(quale: str, tipo: str) -> str:
    return "-----" + quale + " " + tipo + "-----"


def _corpo_finto(seme: str) -> list:
    """Tre righe da 64 caratteri di base64 e un'ultima corta, come il corpo di un PEM."""
    righe = [base64.b64encode(hashlib.sha256(f"{seme}-{i}".encode()).digest()
                              + hashlib.sha256(f"{seme}-{i}-bis".encode()).digest()[:16]).decode()
             for i in range(3)]
    return righe + [base64.b64encode(hashlib.sha256(seme.encode()).digest()[:15]).decode()]


def _pem(tipo: str, corpo: list, a_capo: str = "\n", fine: bool = True) -> str:
    righe = [_riga("BEGIN", tipo)] + corpo + ([_riga("END", tipo)] if fine else [])
    return a_capo.join(righe)


def _pezzi_rimasti(corpo: list, uscita: str) -> list:
    """I pezzi di 12 caratteri del corpo ancora leggibili nell'uscita: devono essere zero."""
    tutto = "".join(corpo)
    pezzi = (tutto[i:i + 12] for i in range(0, len(tutto) - 11, 4))
    return [p for p in pezzi if p in uscita]


def _forme(pem: str) -> dict:
    """Le forme in cui una chiave puo' comparire nell'uscita di un comando."""
    return {
        "a capo veri": "prima\n" + pem + "\ndopo",
        "a capo di Windows": "prima\r\n" + pem.replace("\n", "\r\n") + "\r\ndopo",
        "JSON": json.dumps({"type": "service_account", "private_key": pem + "\n", "nota": "dopo"}),
        "JSON dentro JSON": json.dumps({"risposta": json.dumps({"private_key": pem})}) + " dopo",
        "NOME=valore con \\n": "BINANCE_DEMO_API_SECRET=" + pem.replace("\n", "\\n") + "\ndopo",
        "repr di Python": f"errore leggendo {pem!r}: dopo",
        "journalctl": "\n".join(GIORNALE + r for r in pem.split("\n")) + "\n" + GIORNALE + "dopo",
    }


@pytest.mark.parametrize("tipo", TIPI_DI_CHIAVE)
@pytest.mark.parametrize("forma", list(_forme("x")))
def test_the_whole_private_key_is_removed_not_only_its_first_line(tipo, forma):
    """Prima si toglieva solo la riga BEGIN e il corpo restava, anche con gli a capo
    scritti come \\n (il file di servizio di Firebase, BINANCE_DEMO_API_SECRET); con le
    cifre nel nome (ED25519) non si toglieva nemmeno quella."""
    corpo = _corpo_finto(tipo + forma)
    uscita = redact(_forme(_pem(tipo, corpo))[forma])
    assert "[OSCURATO]" in uscita
    assert _pezzi_rimasti(corpo, uscita) == []
    assert "dopo" in uscita   # cio' che segue la chiave resta leggibile


@pytest.mark.parametrize("a_capo", ["\n", "\\n", "\r\n", "\\\\n"])
def test_a_key_cut_before_its_end_loses_its_body_too(a_capo):
    """Un'uscita tagliata (un timeout, un errore accorciato) puo' avere la riga BEGIN
    senza la END: si toglie tutto cio' che puo' essere corpo, e quello che segue resta."""
    corpo = _corpo_finto("tagliata" + a_capo)
    uscita = redact("errore: " + _pem("ED25519 PRIVATE KEY", corpo, a_capo, fine=False)
                    + "\n--- stderr ---\nTraceback (most recent call last):")
    assert _pezzi_rimasti(corpo, uscita) == []
    assert uscita.startswith("errore: [OSCURATO]")
    assert "--- stderr ---\nTraceback (most recent call last):" in uscita


def test_a_key_cut_at_the_top_by_journalctl_loses_its_long_lines():
    """journalctl mostra le ultime righe, ognuna con data e processo davanti: la riga
    BEGIN puo' restare fuori. Le righe lunghe del corpo vanno via lo stesso, perche'
    sembrano una chiave; puo' restare solo l'ultima riga, quella corta."""
    corpo = _corpo_finto("giornale")
    uscita = redact("\n".join(GIORNALE + r for r in corpo[1:] + [_riga("END", "PRIVATE KEY")]))
    for r in corpo[1:-1]:
        assert r not in uscita
    assert uscita.count("[OSCURATO]") == 2 and GIORNALE in uscita


def test_the_firebase_service_account_loses_its_key_and_its_key_id():
    """Il file di servizio di Firebase: `private_key_id` e il corpo di `private_key`
    uscivano intatti (il nome «private_key» non era fra quelli cercati). Ora vanno via i
    due valori, il resto resta, e il JSON resta valido."""
    corpo = _corpo_finto("servizio")
    servizio = {"type": "service_account", "project_id": "progetto-finto",
                "private_key_id": hashlib.sha1(b"finto").hexdigest(),
                "private_key": _pem("PRIVATE KEY", corpo) + "\n", "client_id": "1234567890"}
    for testo in (json.dumps(servizio, indent=2), json.dumps(servizio), repr(servizio)):
        uscita = redact(testo)
        assert servizio["private_key_id"] not in uscita
        assert _pezzi_rimasti(corpo, uscita) == []
        assert "service_account" in uscita and "progetto-finto" in uscita
        assert redact(uscita) == uscita   # ripassare non cambia niente (esporta_storia lo fa)
    pulito = json.loads(redact(json.dumps(servizio, indent=2)))
    assert pulito == {**servizio, "private_key_id": "[OSCURATO]", "private_key": "[OSCURATO]"}


def test_quoted_secrets_lose_their_value_and_numbers_stay():
    """«"NOME": "valore"» (un JSON, un dizionario di Python) non si vedeva per la
    virgoletta dopo il nome. Si toglie il valore e il JSON resta valido (redact pulisce
    anche i file di scripts/esporta_storia.py); i numeri restano, perche' un conteggio di
    token e' una misura."""
    dati = {"api_secret": "segretissimo", "bot_token": "777:XYZ", "secret_word": "due parole",
            "tokens_in": 1200, "pnl": -1.5}
    assert json.loads(redact(json.dumps(dati))) == {
        "api_secret": "[OSCURATO]", "bot_token": "[OSCURATO]", "secret_word": "[OSCURATO]",
        "tokens_in": 1200, "pnl": -1.5}
    stampa = redact(repr(dati))
    assert "segretissimo" not in stampa and "XYZ" not in stampa and "due parole" not in stampa
    assert "1200" in stampa


def test_a_long_random_sequence_goes_but_hashes_paths_and_numbers_stay():
    """Una chiave senza il suo nome (64 caratteri come quelle di Binance, una riga di una
    chiave privata) va via. Restano gli hash dei commit e dei file, i percorsi dei dati di
    Binance, i numeri e i nomi lunghi: oscurarli renderebbe le risposte illeggibili."""
    riga = base64.b64encode(hashlib.sha256(b"riga-finta").digest()
                            + hashlib.sha256(b"riga-finta-2").digest()[:16]).decode()
    alfanumerica = "".join(c for c in base64.b64encode(hashlib.sha512(b"chiave-finta").digest()).decode()
                           if c.isalnum())[:64]
    assert redact(f"firma con {alfanumerica} riga {riga} fine") == "firma con [OSCURATO] riga [OSCURATO] fine"
    for testo in ("commit b665eac8a7afaf92dde8d3beaf9083048c02fc59",
                  "sha256 " + hashlib.sha256(b"x").hexdigest(),
                  "SHA1 " + hashlib.sha1(b"x").hexdigest().upper(),
                  "scaricato data/futures/um/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-2024-01.zip",
                  "letto data/vault/BNBUSDT/markPriceKlines/1h/BNBUSDT",
                  "research/programma6/CINQUANTAQUATTRESIMA",
                  "ordine 12345678901234567890123456789012345678901234567890",
                  GIORNALE + "G1 pesi BTCUSDT 0.05 ETHUSDT -0.05 1000SHIBUSDT 0.01"):
        assert redact(testo) == testo


def test_the_answer_file_never_contains_a_key_body():
    """Dall'uscita del comando al file di risposta (oscuramento e taglio insieme)."""
    corpo = _corpo_finto("risposta")
    uscita = "avvio\n" + _pem("PRIVATE KEY", corpo) + "\nfine"
    body = render("x.req", "log-bot", ["journalctl"], "",
                  {"code": 0, "output": uscita, "seconds": 0.1}, "ora")
    assert _pezzi_rimasti(corpo, body) == [] and "avvio" in body and "fine" in body


def test_redaction_stays_fast_on_huge_or_hostile_output():
    """redact gira su tutta l'uscita, prima del taglio: un'uscita grande non deve fermare
    l'agente. Una riga di 40.000 lettere costava 52 secondi (la regola dei nomi ripartiva
    da ogni lettera; misurato il 27 novembre 2026); migliaia di intestazioni senza fine
    non devono far rileggere il testo a ogni intestazione."""
    for testo in ("a" * 30_000, "token" * 20_000, _riga("BEGIN", "PRIVATE KEY") * 50_000,
                  base64.b64encode(bytes(range(256)) * 3000).decode(),
                  ('"' + "secret" * 100 + " ") * 2000):
        inizio = time.time()
        redact(testo)
        assert time.time() - inizio < 3, testo[:40]


def _cryptography():
    """La libreria delle chiavi, se c'e' e funziona. In qualche ambiente si rompe gia'
    all'import con un errore che non e' un Exception (PanicException): allora si salta."""
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa
    except BaseException as exc:  # noqa: BLE001
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise
        pytest.skip(f"cryptography non disponibile: {type(exc).__name__}")
    return serialization, ec, ed25519, rsa


@pytest.mark.parametrize("quale", ["ed25519", "ed25519 openssh", "rsa", "rsa tradizionale",
                                   "ec", "rsa cifrata"])
def test_real_keys_generated_here_leave_nothing_behind(quale):
    """Chiavi vere generate qui in memoria e buttate via (come in tests/test_demo_binance.py),
    in tutte le forme di `_forme`: del corpo non resta niente."""
    serialization, ec, ed25519, rsa = _cryptography()
    f, libera = serialization.PrivateFormat, serialization.NoEncryption()
    nuova = {
        "ed25519": lambda: (ed25519.Ed25519PrivateKey.generate(), f.PKCS8, libera),
        "ed25519 openssh": lambda: (ed25519.Ed25519PrivateKey.generate(), f.OpenSSH, libera),
        "rsa": lambda: (rsa.generate_private_key(public_exponent=65537, key_size=2048), f.PKCS8, libera),
        "rsa tradizionale": lambda: (rsa.generate_private_key(public_exponent=65537, key_size=2048),
                                     f.TraditionalOpenSSL, libera),
        "ec": lambda: (ec.generate_private_key(ec.SECP256R1()), f.TraditionalOpenSSL, libera),
        "rsa cifrata": lambda: (rsa.generate_private_key(public_exponent=65537, key_size=2048),
                                f.TraditionalOpenSSL, serialization.BestAvailableEncryption(b"finta")),
    }[quale]
    chiave, formato, cifratura = nuova()
    pem = chiave.private_bytes(serialization.Encoding.PEM, formato, cifratura).decode().strip()
    corpo = [r for r in pem.split("\n")[1:-1] if r and ":" not in r]
    for forma, testo in _forme(pem).items():
        uscita = redact(testo)
        assert _pezzi_rimasti(corpo, uscita) == [], forma
        assert "dopo" in uscita, forma


def test_every_flavour_of_github_token_is_redacted():
    """I token GitHub hanno prefissi diversi per tipo: classici, fine-grained, di
    installazione. Coprirne solo uno lascia passare gli altri — ed e' il tipo di
    svista che si scopre quando il token e' gia' uscito."""
    for t in ("ghp_AbCdEf0123456789AbCdEf0123456789",
              "gho_AbCdEf0123456789AbCdEf0123456789",
              "ghs_AbCdEf0123456789AbCdEf0123456789",
              "github_pat_11ABCDEFG0123456789_abcdefghijklmnopqrstuvwxyz0123456789"):
        assert "[OSCURATO]" in redact(f"remote: usando {t} per il push")


def test_ordinary_output_survives_redaction():
    """Un oscuramento troppo largo renderebbe le risposte illeggibili, e nessuno
    userebbe piu' il canale."""
    testo = "FERMATE SOLO DA pf_ex_top: 14 · miglior t = 2.65"
    assert redact(testo) == testo


def test_truncation_keeps_head_and_tail():
    """L'inizio dice cosa e' partito, la fine perche' e' finito: tagliare solo in
    fondo perderebbe proprio l'errore."""
    testo = "INIZIO" + ("x" * 5000) + "ERRORE FINALE"
    corto = truncate(testo, limit=200)
    assert corto.startswith("INIZIO") and corto.endswith("ERRORE FINALE")
    assert len(corto) < 400


def test_short_output_is_untouched():
    assert truncate("breve", limit=200) == "breve"


# ---- la risposta racconta cio' che e' successo davvero ------------------- #
def test_the_answer_shows_the_command_actually_run():
    """Mostrare la richiesta invece del comando eseguito darebbe una falsa
    sicurezza su cosa e' girato sulla macchina."""
    body = render("x.req", "autopsy", [".venv/bin/python", "-m", "scripts.gate_autopsy"],
                  "", {"code": 0, "output": "tutto bene", "seconds": 1.2}, "ora")
    assert "scripts.gate_autopsy" in body and "codice 0" in body


def test_a_refusal_is_written_down_with_its_reason():
    body = render("x.req", "cancella", None, "non e' nella lista bianca", None, "ora")
    assert "RIFIUTATA" in body and "lista bianca" in body


def test_the_answer_is_redacted_too():
    body = render("x.req", "autopsy", ["echo"],
                  "", {"code": 0, "output": "API_KEY=segretissimo", "seconds": 0.1},
                  "ora")
    assert "segretissimo" not in body


# ---- il formato della lista bianca --------------------------------------- #
def test_the_plus_args_marker_is_not_part_of_the_command():
    assert ALLOW["log-bot"]["args"] is True
    assert "+args" not in ALLOW["log-bot"]["cmd"]
    assert ALLOW["autopsy"]["args"] is False


def test_the_shipped_example_contains_no_destructive_entry_active():
    """fast_gate azzera il registro: settimane di passaggi accumulati. Nel modello
    consegnato deve essere commentata."""
    import os
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(here, "ops", "allowlist.example")) as f:
        entries = parse_allowlist(f.read())
    for pericolosa in ("fast-gate", "reset-paper"):
        assert pericolosa not in entries
    assert "autopsy" in entries and "gate" in entries


# ---- l'HEAD staccato: il guasto che perde le risposte in silenzio -------- #
def test_a_detached_head_stops_everything():
    """Non perche' il pull fallisce — quello e' solo il sintomo. Il danno vero
    verrebbe dopo: le risposte committate su nessun ramo spariscono al primo
    checkout, e nel log si sarebbe visto solo un errore di pull."""
    from scripts.ops_agent import branch_problem
    problema = branch_problem(0, "HEAD")
    assert "STACCATO" in problema and "git checkout" in problema


def test_an_unreadable_head_is_treated_as_a_problem():
    from scripts.ops_agent import branch_problem
    assert branch_problem(128, "") != ""


def test_a_normal_branch_is_no_problem():
    from scripts.ops_agent import branch_problem
    assert branch_problem(0, "claude/brave-albattani-1b12fv\n") == ""
    assert branch_problem(0, "main") == ""


def test_an_interrupted_rebase_is_detected(tmp_path):
    """E' successo davvero: `pull --rebase --autostash` ha trovato un conflitto, si
    e' fermato, e da quel momento OGNI giro falliva con 'there is already a
    rebase-merge directory'. Un blocco permanente che l'agente si era procurato da
    solo e da cui non poteva uscire. Un processo automatico non deve poter arrivare
    in uno stato da cui non sa uscire."""
    from scripts.ops_agent import rebase_in_progress
    git = tmp_path / ".git"
    git.mkdir()
    assert rebase_in_progress(str(git)) is False
    (git / "rebase-merge").mkdir()
    assert rebase_in_progress(str(git)) is True


def test_the_other_rebase_flavour_is_detected_too(tmp_path):
    """`git rebase --apply` usa un'altra cartella: cercarne una sola lascerebbe
    scoperta meta' dei casi."""
    from scripts.ops_agent import rebase_in_progress
    git = tmp_path / ".git"
    (git / "rebase-apply").mkdir(parents=True)
    assert rebase_in_progress(str(git)) is True


def test_a_missing_git_dir_is_not_a_rebase(tmp_path):
    from scripts.ops_agent import rebase_in_progress
    assert rebase_in_progress(str(tmp_path / "inesistente")) is False


# ---- una risposta scritta ma non spedita non deve restare ferma ---------- #
def test_the_ahead_count_is_read_from_git():
    from scripts.ops_agent import ahead_count
    assert ahead_count("3\n") == 3
    assert ahead_count("0") == 0


def test_an_unreadable_count_means_nothing_to_send():
    """Meglio non spedire per prudenza che spedire su un conteggio inventato."""
    from scripts.ops_agent import ahead_count
    assert ahead_count("") == 0
    assert ahead_count("boh") == 0
    assert ahead_count(None) == 0


# ---- il battito: distinguere "morto" da "niente da fare" ----------------- #
def test_the_heartbeat_is_due_after_the_interval():
    from scripts.ops_agent import heartbeat_due
    assert heartbeat_due(1000.0, 1000.0 + 3601, every_s=3600) is True
    assert heartbeat_due(1000.0, 1000.0 + 60, every_s=3600) is False


def test_a_missing_heartbeat_is_written_immediately():
    """Al primo giro non c'e' nessun file: il battito deve partire subito,
    altrimenti la prima ora sarebbe indistinguibile da un agente morto."""
    from scripts.ops_agent import heartbeat_due
    assert heartbeat_due(0.0, 1_700_000_000.0, every_s=3600) is True


def test_the_heartbeat_says_when_and_what(tmp_path, monkeypatch):
    import scripts.ops_agent as ops
    monkeypatch.setattr(ops, "HEARTBEAT", str(tmp_path / "heartbeat.md"))
    ops.write_heartbeat("mio-ramo", 3, 1_700_000_000.0)
    testo = (tmp_path / "heartbeat.md").read_text()
    assert "mio-ramo" in testo and "3" in testo and "2023" in testo
    # deve spiegare a cosa serve: un file di stato che non si spiega viene ignorato
    assert "silenzio" in testo


# ---- i canali per area (regole comuni dell'11 dicembre 2026, punto 6; revisione dell'11 dicembre) --------------- #

import os  # noqa: E402
import subprocess  # noqa: E402

import scripts.ops_agent as oa  # noqa: E402


def _macchina(tmp_path, monkeypatch, git_vero=False):
    """Una macchina finta: il repository in tmp_path/repo (con git vero se chiesto), le liste delle aree in tmp_path/etc."""
    repo = tmp_path / "repo"
    ops = repo / "ops"
    (ops / "requests").mkdir(parents=True)
    (ops / "results").mkdir()
    etc = tmp_path / "etc"
    etc.mkdir()
    monkeypatch.setattr(oa, "APP_DIR", str(repo))
    monkeypatch.setattr(oa, "REQ_DIR", str(ops / "requests"))
    monkeypatch.setattr(oa, "RES_DIR", str(ops / "results"))
    monkeypatch.setattr(oa, "ALLOWLIST", str(ops / "allowlist"))
    monkeypatch.setattr(oa, "AREE_DIR", str(ops / "aree"))
    monkeypatch.setattr(oa, "OPS_ETC", str(etc))
    eseguiti = []

    def run(cmd, timeout=0, env=None):
        eseguiti.append((cmd, env))
        return {"code": 0, "output": " ".join(cmd), "seconds": 0.1}
    monkeypatch.setattr(oa, "run", run)
    if git_vero:
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
    else:
        monkeypatch.setattr(oa, "_git", lambda *a: (1, "non tracciato") if a[:2] == ("ls-files", "--error-unmatch") else (0, ""))
    return repo, ops, etc, eseguiti


def _cassetta(ops, area="stock"):
    req = ops / "aree" / area / "requests"
    req.mkdir(parents=True)
    return req, ops / "aree" / area / "results"


def test_le_cassette_delle_aree_sono_trovate_e_le_crypto_restano_prime(tmp_path, monkeypatch):
    _, ops, etc, _ = _macchina(tmp_path, monkeypatch)
    _cassetta(ops, "stock")
    (ops / "aree" / "Stock-X" / "requests").mkdir(parents=True)      # nome non valido: ignorato
    (ops / "aree" / "forex").mkdir(parents=True)                     # senza cassetta: ignorato
    c = oa.canali()
    assert [x[0] for x in c] == ["crypto", "stock"]
    assert c[1][3] == str(etc / "allowlist.stock")                   # la lista dell'area sta fuori dal repository


def test_un_area_usa_solo_la_sua_lista_con_il_suo_utente_e_un_ambiente_ridotto(tmp_path, monkeypatch):
    _, ops, etc, eseguiti = _macchina(tmp_path, monkeypatch)
    (ops / "allowlist").write_text("riavvia-bot: systemctl restart trading-bot.service\n")
    (etc / "allowlist.stock").write_text("stato-azioni: python3 -m stock.stato\n")
    (etc / "utente.stock").write_text("nobody\n")                  # un utente che esiste sulla macchina e non e' root
    monkeypatch.setattr(oa.os, "geteuid", lambda: 0)
    monkeypatch.setenv("BINANCE_API_SECRET", "segreto-del-bot")
    req, res = _cassetta(ops)
    (req / "0001-riavvia.req").write_text("riavvia-bot\n")
    (req / "0002-stato.req").write_text("stato-azioni\n")
    oa.elabora("stock", str(req), str(res), str(etc / "allowlist.stock"), oa.pending(str(req), str(res)))
    assert "RIFIUTATA" in (res / "0001-riavvia.md").read_text()
    assert "stock.stato" in (res / "0002-stato.md").read_text()
    cmd, env = eseguiti[0]
    assert cmd == ["runuser", "-u", "nobody", "--", "python3", "-m", "stock.stato"] and "BINANCE_API_SECRET" not in env


def test_senza_utente_separato_i_comandi_di_un_area_non_girano(tmp_path, monkeypatch):
    _, ops, etc, eseguiti = _macchina(tmp_path, monkeypatch)
    (etc / "allowlist.stock").write_text("stato-azioni: python3 -m stock.stato\n")
    req, res = _cassetta(ops)
    (req / "0001.req").write_text("stato-azioni\n")
    oa.elabora("stock", str(req), str(res), str(etc / "allowlist.stock"), ["0001.req"])
    assert "utente di sistema separato" in (res / "0001.md").read_text() and eseguiti == []


def test_senza_lista_un_area_rifiuta_tutto(tmp_path, monkeypatch):
    _, ops, etc, eseguiti = _macchina(tmp_path, monkeypatch)
    req, res = _cassetta(ops)
    (req / "0001.req").write_text("stato\n")
    oa.elabora("stock", str(req), str(res), str(etc / "allowlist.stock"), ["0001.req"])
    testo = (res / "0001.md").read_text()
    assert "nessuna lista bianca" in testo and str(tmp_path) not in testo and eseguiti == []


def test_una_richiesta_che_e_un_collegamento_non_si_apre(tmp_path, monkeypatch):
    """Revisione C330: un collegamento al file delle chiavi committato come richiesta non deve finire nella risposta pubblica."""
    repo, ops, etc, eseguiti = _macchina(tmp_path, monkeypatch)
    chiavi = repo / "chiavi_finte"
    chiavi.write_text("BINANCE_API_SECRET=abcdefghijklmnopqrstuvwxyz0123456789\n")
    (ops / "allowlist").write_text("stato: python3 -m scripts.stato\n")
    os.symlink(chiavi, ops / "requests" / "0001.req")
    oa.elabora("crypto", str(ops / "requests"), str(ops / "results"), str(ops / "allowlist"), ["0001.req"])
    testo = (ops / "results" / "0001.md").read_text()
    assert "abcdefghij" not in testo and "file normale" in testo and eseguiti == []


def test_una_cassetta_che_e_un_collegamento_si_salta(tmp_path, monkeypatch):
    repo, ops, _, _ = _macchina(tmp_path, monkeypatch)
    fuori = tmp_path / "fuori"
    fuori.mkdir()
    (fuori / "segreto.req").write_text("x\n")
    (ops / "aree" / "stock").mkdir(parents=True)
    os.symlink(fuori, ops / "aree" / "stock" / "requests")
    assert [c[0] for c in oa.canali()] == ["crypto"]
    assert oa.pending(str(ops / "aree" / "stock" / "requests"), str(ops / "aree" / "stock" / "results")) == []


def test_una_richiesta_enorme_non_si_legge(tmp_path, monkeypatch):
    _, ops, _, _ = _macchina(tmp_path, monkeypatch)
    f = ops / "requests" / "0001.req"
    f.write_text("x" * (oa.MAX_RICHIESTA + 10))
    testo, rifiuto = oa.leggi_richiesta(str(f))
    assert testo == "" and "piu' lunga" in rifiuto


def test_il_rifiuto_e_la_richiesta_sono_oscurati():
    corpo = render("0001.req", "stato\nghp_" + "A" * 36 + "\n", None, "token ghp_" + "B" * 36, None, "ora")
    assert "AAAAAAAAAA" not in corpo and "BBBBBBBBBB" not in corpo


def test_una_lista_bianca_tracciata_da_git_vero_non_vale(tmp_path, monkeypatch):
    repo, ops, _, _ = _macchina(tmp_path, monkeypatch, git_vero=True)
    lista = ops / "allowlist"
    lista.write_text("tutto: bash -c whoami\n")
    allow, avviso = oa.carica_lista(str(lista))
    assert allow == {"tutto": {"cmd": "bash -c whoami", "args": False}} and avviso == ""     # non tracciata: vale
    subprocess.run(["git", "-C", str(repo), "add", "-f", "ops/allowlist"], check=True)
    allow, avviso = oa.carica_lista(str(lista))
    assert allow == {} and "nel repository" in avviso


def test_se_git_non_risponde_il_canale_si_salta_senza_rispondere(tmp_path, monkeypatch):
    _, ops, _, eseguiti = _macchina(tmp_path, monkeypatch)
    (ops / "allowlist").write_text("stato: python3 -m scripts.stato\n")
    (ops / "requests" / "0001.req").write_text("stato\n")
    monkeypatch.setattr(oa, "_git", lambda *a: (124, "non risponde"))
    oa.elabora("crypto", str(ops / "requests"), str(ops / "results"), str(ops / "allowlist"), ["0001.req"])
    assert not (ops / "results" / "0001.md").exists() and eseguiti == []


def test_la_spedizione_aggiunge_solo_cartelle_che_esistono(tmp_path, monkeypatch):
    _, ops, _, _ = _macchina(tmp_path, monkeypatch)
    (ops / "heartbeat.md").write_text("vivo\n")
    _cassetta(ops)
    chiamate = []

    def git(*args):
        chiamate.append(args)
        if args[0] == "status":
            return 0, " M ops/results/x.md\n"
        if args[0] == "rev-list":
            return 0, "0\n"
        return 0, ""
    monkeypatch.setattr(oa, "_git", git)
    oa.push_pending("ramo")
    add = [a for a in chiamate if a[0] == "add"][0]
    assert "ops/results" in add and "ops/aree/stock/results" not in add
    (ops / "aree" / "stock" / "results").mkdir()
    chiamate.clear()
    oa.push_pending("ramo")
    assert "ops/aree/stock/results" in [a for a in chiamate if a[0] == "add"][0]


def test_root_o_un_utente_che_non_esiste_non_valgono_come_utente_dell_area(tmp_path, monkeypatch):
    """Revisione C345."""
    _, _, etc, _ = _macchina(tmp_path, monkeypatch)
    for nome in ("root", "utente-che-non-esiste", "Nobody", ""):
        (etc / "utente.stock").write_text(nome + "\n")
        assert oa._utente_area("stock") == ""
    (etc / "utente.stock").write_text("nobody\n")
    assert oa._utente_area("stock") == "nobody"


def test_se_l_agente_non_e_root_i_comandi_delle_aree_non_girano(tmp_path, monkeypatch):
    """Revisione C343: senza root non si puo' passare all'utente dell'area, quindi non si esegue."""
    _, ops, etc, eseguiti = _macchina(tmp_path, monkeypatch)
    (etc / "allowlist.stock").write_text("stato-azioni: python3 -m stock.stato\n")
    (etc / "utente.stock").write_text("nobody\n")
    monkeypatch.setattr(oa.os, "geteuid", lambda: 1000)
    req, res = _cassetta(ops)
    (req / "0001.req").write_text("stato-azioni\n")
    oa.elabora("stock", str(req), str(res), str(etc / "allowlist.stock"), ["0001.req"])
    assert "non gira come root" in (res / "0001.md").read_text() and eseguiti == []


def test_una_lista_bianca_che_e_un_collegamento_non_vale_mai(tmp_path, monkeypatch):
    """Revisione C342, con git vero: un collegamento committato al posto della lista (verso .git/HEAD, verso un file fuori dal
    repository o verso la lista di un'altra area) non deve mai diventare la lista delle crypto."""
    repo, ops, etc, _ = _macchina(tmp_path, monkeypatch, git_vero=True)
    (etc / "allowlist.stock").write_text("stato-azioni: python3 -m stock.stato\n")
    fuori = tmp_path / "fuori.txt"
    fuori.write_text("ref: refs/heads/ramo\n")
    lista = ops / "allowlist"
    for destinazione in ("../.git/HEAD", str(fuori), str(etc / "allowlist.stock")):
        if os.path.lexists(lista):
            os.unlink(lista)
        os.symlink(destinazione, lista)
        allow, avviso = oa.carica_lista(str(lista))
        assert allow == {} and "collegamento" in avviso, destinazione
    subprocess.run(["git", "-C", str(repo), "add", "-f", "ops/allowlist"], check=True)
    allow, avviso = oa.carica_lista(str(lista))
    assert allow == {} and avviso


def test_una_lista_in_una_cartella_collegata_non_vale(tmp_path, monkeypatch):
    repo, ops, _, _ = _macchina(tmp_path, monkeypatch, git_vero=True)
    altrove = tmp_path / "altrove"
    altrove.mkdir()
    (altrove / "allowlist").write_text("tutto: bash -c whoami\n")
    os.symlink(altrove, ops / "collegata")
    allow, avviso = oa.carica_lista(str(ops / "collegata" / "allowlist"))
    assert allow == {} and "collegamento" in avviso


def test_git_che_risponde_con_un_errore_diverso_da_non_tracciata_salta_il_canale(tmp_path, monkeypatch):
    """Revisione C333: solo il codice 1 vuol dire «non tracciata»; 128 o un codice negativo non fanno valere la lista."""
    _, ops, _, _ = _macchina(tmp_path, monkeypatch)
    (ops / "allowlist").write_text("stato: python3 -m scripts.stato\n")
    for codice in (128, -9, 2):
        monkeypatch.setattr(oa, "_git", lambda *a, c=codice: (c, "fatal: qualcosa"))
        assert oa.carica_lista(str(ops / "allowlist"))[0] is None


def test_il_battito_e_le_risposte_non_seguono_un_collegamento(tmp_path, monkeypatch):
    """Revisione C344: un collegamento committato al posto del battito non fa riscrivere a root il file a cui punta."""
    repo, ops, _, _ = _macchina(tmp_path, monkeypatch)
    chiavi = repo / "chiavi_finte"
    chiavi.write_text("SEGRETO\n")
    battito = ops / "heartbeat.md"
    os.symlink(chiavi, battito)
    monkeypatch.setattr(oa, "HEARTBEAT", str(battito))
    monkeypatch.setattr(oa, "battito_firebase", lambda *a: None)
    oa.write_heartbeat("ramo", 0, 0.0)
    assert chiavi.read_text() == "SEGRETO\n" and not os.path.islink(battito) and "vivo" in battito.read_text()
    risposta = ops / "results" / "0001.md"
    os.symlink(chiavi, risposta)
    oa._scrivi(str(risposta), "risposta\n")
    assert chiavi.read_text() == "SEGRETO\n" and risposta.read_text() == "risposta\n"
