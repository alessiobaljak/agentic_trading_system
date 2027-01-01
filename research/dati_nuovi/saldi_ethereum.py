"""Quante monete (gettoni su Ethereum con un perpetuo su Binance, più USDT, USDC ed Ether) stanno ogni giorno alle 00:00 UTC nei portafogli di Binance su Ethereum.
La differenza fra due giorni è «entrate meno uscite» già senza i giri interni: quello che le prove 226 e 227 chiedevano a Etherscan. Nessuna chiave, nessuna iscrizione.
  portafogli: l'elenco pubblicato da Binance stessa (prova delle riserve); contratti: l'elenco pubblico delle reti di Binance, e per le monete tolte CoinGecko solo se la sigla è unica;
  saldi: nodi pubblici di Ethereum che leggono lo stato passato, a blocchi di centinaia con il contratto Multicall (dal giugno 2019).
Passi: python3 saldi_ethereum.py elenchi | blocchi | attivi | giorni      (tutti riprendibili)"""
import gzip, json, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import comune as c

OUT = c.GREZZI / "saldi_ethereum"
MC = "eefba1e63905ef1d7acba5a8513c70307c1ce441"            # Multicall, pubblicato il 12 giugno 2019
NODI = ["https://eth.drpc.org", "https://eth-mainnet.public.blastapi.io"]      # provati anche rpc.mevblocker.io (si blocca ogni tanto), nodies.app (si chiude dopo poche centinaia di richieste), cloudflare-eth.com (lento)
PASSI = {n: c.Passo(0.25) for n in NODI}
DAL, AL = date(2019, 7, 1), date(2026, 12, 31)
EXTRA = {"USDT": "0xdac17f958d2ee523a2206206994597c13d831ec7", "USDC": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"}
GRUPPO = 1800
h32 = lambda x: x.rjust(64, "0")


# ---- lettura in blocco
def componi(chiamate):
    pezzi, off, k = [], [], 32 * len(chiamate)
    for a, d in chiamate:
        pezzi.append(h32(a) + h32("40") + h32(hex(len(d) // 2)[2:]) + d.ljust(((len(d) + 63) // 64) * 64, "0"))
    for t in pezzi:
        off.append(h32(hex(k)[2:]))
        k += len(t) // 2
    return "0x252dba42" + h32("20") + h32(hex(len(chiamate))[2:]) + "".join(off) + "".join(pezzi)


def scomponi(r):
    b = r[2:]
    w = lambda i: int(b[i * 64:i * 64 + 64], 16)
    base = w(1) // 32
    out = []
    for i in range(w(base)):
        o = base + 1 + w(base + 1 + i) // 32
        out.append(w(o + 1) if w(o) >= 32 else None)
    return out


class Fallita(Exception):
    pass


def chiama(nodo, chiamate, blocco):
    corpo = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": "0x" + MC, "data": componi(chiamate)}, hex(blocco)]}).encode()
    d = json.loads(c.prendi(nodo, PASSI[nodo], corpo, {"Content-Type": "application/json"}, prove=1, attesa=12))
    if "error" in d or not d.get("result") or d["result"] == "0x":
        raise Fallita(str(d.get("error"))[:200])
    return scomponi(d["result"])


def leggi(nodo, chiamate, blocco, giro=0):
    """I numeri chiesti; una voce che fa fallire il gruppo si isola dividendo in due e resta vuota. Un nodo che non risponde si cambia."""
    if not chiamate:
        return []
    try:
        return chiama(nodo, chiamate, blocco)
    except Fallita as e:
        if re.search(r"revert|execution|invalid opcode|out of gas|gas", str(e), re.I):
            if len(chiamate) == 1:
                return [None]
            m = len(chiamate) // 2
            return leggi(nodo, chiamate[:m], blocco, giro) + leggi(nodo, chiamate[m:], blocco, giro)
        err = e
    except Exception as e:
        err = e
    if giro >= 10:
        raise RuntimeError(f"nessun nodo risponde: {err}")
    time.sleep(1 + giro)
    return leggi(NODI[(NODI.index(nodo) + 1) % len(NODI)], chiamate, blocco, giro + 1)


def saldo(gettone, port):
    return (MC, "4d2301cc" + h32(port[2:])) if gettone == "ETH" else (gettone[2:], "70a08231" + h32(port[2:]))


# ---- passi
def elenchi():
    OUT.mkdir(parents=True, exist_ok=True)
    por = c.js("https://www.binance.com/bapi/apex/v1/public/apex/market/por/address")["data"]
    port = {x["address"].lower(): c.giorno(x["createTime"]) if x.get("createTime") else None for x in por if x["network"].upper() == "ETH" and re.fullmatch(r"0x[0-9a-fA-F]{40}", x["address"])}
    reti = c.js("https://www.binance.com/bapi/capital/v1/public/capital/getNetworkCoinAll")["data"]
    uff = {x["coin"].upper(): n["contractAddress"].lower() for x in reti for n in x["networkList"] if n["network"] == "ETH" and re.fullmatch(r"0x[0-9a-fA-F]{40}", n.get("contractAddress") or "")}
    import trimestrali as tr
    simb = [p.rstrip("/").split("/")[-1] for p in tr.lista("data/futures/um/monthly/klines/", True)]
    basi = {re.sub(r"^(1000000|1M|1000)(?=[A-Z])", "", s[:-4]): s for s in simb if s.endswith("USDT")}
    per_sigla = {}
    for x in c.js("https://api.coingecko.com/api/v3/coins/list?include_platform=true"):
        a = (x.get("platforms") or {}).get("ethereum")
        per_sigla.setdefault(x["symbol"].upper(), []).append(a.lower() if a else None)
    gett = {}
    for b, s in sorted(basi.items()):
        if b == "ETH":
            continue
        if b in uff:
            gett[b] = {"contratto": uff[b], "fonte": "binance", "perpetuo": s}
        elif len(per_sigla.get(b, [])) == 1 and per_sigla[b][0]:
            gett[b] = {"contratto": per_sigla[b][0], "fonte": "coingecko_sigla_unica", "perpetuo": s}
    for k, a in EXTRA.items():
        gett[k] = {"contratto": a, "fonte": "binance" if uff.get(k) == a else "regole_226_227", "perpetuo": None}
    gett["ETH"] = {"contratto": "ETH", "fonte": "moneta della catena", "perpetuo": "ETHUSDT"}
    nomi = [k for k in gett if k != "ETH"]
    ultimo = int(json.loads(c.prendi(NODI[0], None, json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_blockNumber", "params": []}).encode(), {"Content-Type": "application/json"}))["result"], 16) - 50
    for k, d in zip(nomi, leggi(NODI[0], [(gett[k]["contratto"][2:], "313ce567") for k in nomi], ultimo)):
        gett[k]["decimali"] = d
    gett["ETH"]["decimali"] = 18
    (OUT / "portafogli.json").write_text(json.dumps(port, indent=0))
    (OUT / "gettoni.json").write_text(json.dumps(gett, indent=0))
    print("portafogli", len(port), "perpetui", len(basi), "gettoni su Ethereum", len(gett), "da Binance", sum(v["fonte"] == "binance" for v in gett.values()), "senza decimali", [k for k, v in gett.items() if v["decimali"] is None], flush=True)


def giorni_():
    g = DAL
    while g <= AL:
        yield g.isoformat()
        g += timedelta(days=1)


def blocchi():
    f = OUT / "blocchi.json"
    b = json.loads(f.read_text()) if f.exists() else {}
    passo, da = c.Passo(0.07), [g for g in giorni_() if g not in b]

    def uno(g):
        d = c.js(f"https://coins.llama.fi/block/ethereum/{c.ms(g) // 1000}", passo)
        return g, d["height"], d["timestamp"] - c.ms(g) // 1000
    with ThreadPoolExecutor(5) as ex:
        for n, (g, h, s) in enumerate(ex.map(uno, da), 1):
            b[g] = [h, s]
            if n % 300 == 0:
                f.write_text(json.dumps(b))
                print(n, "di", len(da), flush=True)
    f.write_text(json.dumps(dict(sorted(b.items()))))
    print("blocchi", len(b), "scarto massimo in secondi", max(abs(x[1]) for x in b.values()), flush=True)


def in_gruppi(nodo, coppie, gett, blocco):
    out = []
    for i in range(0, len(coppie), GRUPPO):
        out += leggi(nodo, [saldo(gett[k]["contratto"], p) for k, p in coppie[i:i + GRUPPO]], blocco)
    return out


def attivi():
    """Il primo di ogni mese si leggono tutti i portafogli per tutti i gettoni: servono solo le coppie non vuote."""
    port, gett, b = json.loads((OUT / "portafogli.json").read_text()), json.loads((OUT / "gettoni.json").read_text()), json.loads((OUT / "blocchi.json").read_text())
    f = OUT / "attivi.json"
    att = json.loads(f.read_text()) if f.exists() else {}
    mesi = [g for g in b if g.endswith("-01") and g not in att] + [g for g in [AL.isoformat()] if g not in att]
    tutte = [(k, p) for k in gett for p in port]
    lucchetto = threading.Lock()

    def uno(x):
        n, g = x
        v = in_gruppi(NODI[n % len(NODI)], tutte, gett, b[g][0])
        with lucchetto:
            att[g] = [f"{k}|{p}" for (k, p), s in zip(tutte, v) if s]
            f.write_text(json.dumps(att))
            print(g, len(att[g]), flush=True)
    with ThreadPoolExecutor(len(NODI) * 3) as ex:
        list(ex.map(uno, enumerate(mesi)))


def giorni():
    gett, b, att = (json.loads((OUT / x).read_text()) for x in ("gettoni.json", "blocchi.json", "attivi.json"))
    tappe = sorted(att)
    fatti = set()
    for p in ("fino_2024", "chiuso"):
        f = OUT / f"saldi_{p}.jsonl"
        if f.exists():
            fatti |= {json.loads(r)["giorno"] for r in f.read_text().splitlines() if r.strip()}
    mani = {p: open(OUT / f"saldi_{p}.jsonl", "a") for p in ("fino_2024", "chiuso")}
    da = [g for g in b if g not in fatti]
    lucchetto, conta = threading.Lock(), [0]

    def coppie(g):
        i = max(k for k, t in enumerate(tappe) if t <= g)
        return sorted({x for t in tappe[max(0, i - 1):i + 3] for x in att[t]})

    def uno(x):
        n, g = x
        cp = [tuple(y.split("|")) for y in coppie(g)]
        v = in_gruppi(NODI[n % len(NODI)], cp, gett, b[g][0])
        riga = {"giorno": g, "blocco": b[g][0], "saldi": {}}
        for (k, p), s in zip(cp, v):
            if s is None:
                riga.setdefault("illeggibili", []).append(f"{k}|{p}")
            elif s:
                riga["saldi"].setdefault(k, {})[p] = str(s)
        if n % 40 == 0:                                   # controllo: lo stesso giorno letto da un altro nodo
            riga["uguale_su_un_altro_nodo"] = in_gruppi(NODI[(n + 1) % len(NODI)], cp, gett, b[g][0]) == v
        with lucchetto:
            mani[c.parte(g)].write(json.dumps(riga) + "\n")
            conta[0] += 1
            if conta[0] % 100 == 0:
                [h.flush() for h in mani.values()]
                print(conta[0], "di", len(da), g, flush=True)
    with ThreadPoolExecutor(len(NODI) * 3) as ex:
        list(ex.map(uno, enumerate(da)))
    print("fine", flush=True)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        {"elenchi": elenchi, "blocchi": blocchi, "attivi": attivi, "giorni": giorni}[p]()
