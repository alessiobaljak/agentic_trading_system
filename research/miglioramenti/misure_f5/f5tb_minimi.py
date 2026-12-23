"""I minimi degli ordini di Binance per la strategia ESATTA del 4 gennaio: F5 con la tendenza e il tetto al 50% per moneta, con 1.000 USDT.

Domanda aperta della revisione del 23 dicembre 2026 (`reviews/reports/2026-12-23-tendenza-conto-vero.md`): la prova 283 copriva F5 con la tendenza ma non il tetto.
Stesso motore della 283 (`motore`: capitale che cresce, filtri del listino del 6 novembre 2026, chiusure come il bot, senza stop), importato e non modificato; cambia
solo il tetto (`duecentottantaduesima.tetto`). Capitali di partenza: 1.000 USDT e, per il caso «dopo uno stop a -35%», 650 e 500 (il minimo del conto vero).
Misura dell'esecuzione sul solo sviluppo 2021-2024: nessuna variante, nessuna scelta. Lancio: `python3 -m research.miglioramenti.misure_f5.f5tb_minimi`."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

QUI = Path(__file__).resolve().parent


def main() -> int:
    from research.programma7 import duecentosettantacinquesima as d275, duecentottantaduesima as d282, duecentottantatreesima as d283
    t0 = time.time()
    cx = d275.contesto()
    giorni = cx["giorni"]
    assert giorni[-1] == d283.GIORNO_FINE_SVILUPPO                    # mai oltre il 2024
    dt = d283.prepara_dati(cx)
    con_tetto = np.repeat(d282.tetto(dt["pes"]["F5 T1_s"][::7], 0.50)[0], 7, axis=0)
    out = {}
    for nome, W1, decide in (("F5", dt["pes"]["F5"], dt["decide"]["F5"]), ("F5 con la tendenza", dt["pes"]["F5 T1_s"], dt["decide"]["F5 T1_s"]),
                             ("F5 con la tendenza e il tetto al 50%", con_tetto, dt["decide"]["F5 T1_s"])):
        for inizio, testo in ((0, "2021-2024"), (52 * 7, "2022-2024")):
            s = slice(inizio, None)
            arg = (W1[s] * d283.MM, cx["R"][s], cx["F"][s], dt["O"][s], decide[s])
            fil = (dt["vmin"], dt["passo"], dt["qmin"], dt["Cb"][s], dt["Cs"][s])
            rif = d283.misure(d283.motore(*arg, 1000.0, *fil, minimi=False), giorni[s], 1000.0)
            riga = {"senza_minimi": {k: rif[k] for k in ("rendimento", "sharpe_365", "discesa_fine_giorno")}}
            for cap in (1000.0, 650.0, 500.0):
                m = d283.misure(d283.motore(*arg, cap, *fil, minimi=True), giorni[s], cap)
                riga[str(int(cap))] = {k: m[k] for k in ("rendimento", "sharpe_365", "discesa_fine_giorno", "quota_ordini_saltati", "fuori_dai_pesi_media")} \
                    | {"saldo_con_minimi_su_senza": (1 + m["rendimento"]) / (1 + rif["rendimento"])}
            out[f"{nome}, {testo}"] = riga
    (QUI / "f5tb_minimi.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for k, v in out.items():
        print(f"{k}: senza minimi {100 * v['senza_minimi']['rendimento']:+,.0f}% | " + " | ".join(
            f"{c}: saldo x{v[c]['saldo_con_minimi_su_senza']:.3f}, saltati {100 * v[c]['quota_ordini_saltati']:.1f}%, discesa {100 * v[c]['discesa_fine_giorno']:.0f}%"
            for c in ("1000", "650", "500")))
    print(f"{time.time() - t0:.0f} secondi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
