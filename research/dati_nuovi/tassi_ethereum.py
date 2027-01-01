"""Il tasso a cui si prende in prestito un dollaro digitale sulle due piattaforme più vecchie di Ethereum (Compound v2 dal 2019, Aave v2 dal dicembre 2020, Aave v3 dal 2023), ogni giorno alle 00:00 UTC.
Letto dagli stessi nodi pubblici e dagli stessi blocchi di saldi_ethereum.py (che va lanciato prima con «elenchi blocchi»). Uso: python3 tassi_ethereum.py   (riprendibile)"""
import json, re
from concurrent.futures import ThreadPoolExecutor
import comune as c
import saldi_ethereum as s

OUT = c.GREZZI / "tassi_ethereum"
D = {"USDC": "a0b86991c6218b36c1d19d4a2e9eb0ce3606eb48", "USDT": "dac17f958d2ee523a2206206994597c13d831ec7", "DAI": "6b175474e89094c44da98b954eedeac495271d0f"}
CT = {"USDC": "39aa39c021dfbae8fac545936693ac917d5e7563", "USDT": "f650c3d88d12db855b8bf7d11be6c55a4e07dcc9", "DAI": "5d3a536e4d6dbd6114cc1ead35777bab948e3643"}
AAVE = {"aave_v2": "7d2768de32b0b80b7a3454c06bdac94a69ddc7a9", "aave_v3": "87870bca3f3fd6335c3f4ce8392d69350b4fa4e2"}
BLOCCHI_ANNO = 2_628_000                    # il numero fisso usato da Compound (un blocco ogni 12 secondi)
VOCI = [("compound_v2", k, "chiesto", a, "f8f9da28", 0, BLOCCHI_ANNO / 1e18) for k, a in CT.items()] + [(n, k, "chiesto", p, "35ea6a75" + s.h32(a), 4, 1 / 1e27) for n, p in AAVE.items() for k, a in D.items()]


def parole(r):
    """Tutte le parole di ogni risposta (qui servono anche quelle dopo la prima)."""
    b = r[2:]
    w = lambda i: int(b[i * 64:i * 64 + 64], 16)
    base, out = w(1) // 32, []
    for i in range(w(base)):
        o = base + 1 + w(base + 1 + i) // 32
        out.append([w(o + 1 + j) for j in range(w(o) // 32)])
    return out


def uno_alla_volta(nodo, voce, blocco):
    corpo = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": "0x" + s.MC, "data": s.componi([(v[3], v[4]) for v in voce])}, hex(blocco)]}).encode()
    for k in range(8):
        try:
            d = json.loads(c.prendi(nodo, s.PASSI[nodo], corpo, {"Content-Type": "application/json"}, prove=1, attesa=12))
            if d.get("result") and d["result"] != "0x":
                return parole(d["result"])
            if re.search("revert|execution", str(d.get("error")), re.I):
                if len(voce) == 1:
                    return [[]]
                return [x for v in voce for x in uno_alla_volta(nodo, [v], blocco)]
        except Exception:
            pass
        nodo = s.NODI[(s.NODI.index(nodo) + 1) % len(s.NODI)]
    raise RuntimeError("nessun nodo")


def main():
    b = json.loads((s.OUT / "blocchi.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    file = {p: OUT / f"tassi_{p}.json" for p in ("fino_2024", "chiuso")}      # il 2025-2026 sempre in un file a parte
    fatto = {g: v for f in file.values() if f.exists() for g, v in json.loads(f.read_text()).items()}

    def salva():
        for p, f in file.items():
            f.write_text(json.dumps({g: v for g, v in sorted(fatto.items()) if c.parte(g) == p}))
    da = [g for g in b if g not in fatto]

    def uno(x):
        n, g = x
        r = uno_alla_volta(s.NODI[n % len(s.NODI)], VOCI, b[g][0])
        return g, {f"{v[0]}|{v[1]}": w[v[5]] * v[6] for v, w in zip(VOCI, r) if len(w) > v[5] and w[v[5]]}
    with ThreadPoolExecutor(len(s.NODI) * 2) as ex:
        for n, (g, v) in enumerate(ex.map(uno, enumerate(da)), 1):
            fatto[g] = v
            if n % 200 == 0:
                salva()
                print(n, "di", len(da), flush=True)
    salva()
    print("fine", len(fatto), flush=True)


if __name__ == "__main__":
    main()
