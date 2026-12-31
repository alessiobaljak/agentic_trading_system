"""Passo 4 bis: dove le azioni non si trovano, gli S-1 precedenti (fino a 6, il più recente prima) o il 424B4 intero se era stato accorciato. Una richiesta ogni 2 secondi."""
import gzip, json
import pandas as pd
from stock.ricerca.prova_292 import sec, eventi


def main():
    e = pd.read_parquet(sec.D / "eventi_tutti.parquet"); e = e[e.motivo == "azioni non trovate"]
    for n, r in enumerate(e.itertuples()):
        o = json.loads((sec.D / "storia" / f"{int(r.cik)}.json").read_text()); g = str(r.d0.date())
        if r.fonte == "424B4":
            t = eventi.leggi(r.acc)
            if t and len(t) == 200000:
                (sec.T / f"{r.acc}.txt.gz").unlink(); sec.documento(int(r.cik), r.acc, next(z[3] for z in o["moduli"] if z[2] == r.acc))
        else:
            prima = sorted([z for z in o["moduli"] if z[0] in ("S-1", "S-1/A", "S-11", "S-11/A") and z[1] <= g], key=lambda z: (z[1], z[2]))
            for z in prima[::-1][:6]:
                sec.documento(int(r.cik), z[2], z[3]); t = eventi.leggi(z[2])
                if t and eventi.azioni(t)[0]: break
        if n % 20 == 0: print(n, len(e), flush=True)
    print("FINE")


if __name__ == "__main__":
    main()
