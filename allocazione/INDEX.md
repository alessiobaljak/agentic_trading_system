# Allocazione: quale strategia usare in produzione (portfolio-allocator)

Creato l'8 novembre 2026 su richiesta del proprietario: «serve un altro agente [...] come usare diverse strategie in produzione (ora
ne abbiamo G1, G11, G1 neutra e F5) che potrebbero tutte andare live ma il sistema a decidere quale è meglio».

- `REGOLE.md`: le regole di scelta. **Proposta del 9 nov, non ancora approvata**: il primo compito dell'agente è proporle; fino all'ok del proprietario
  si riportano solo le misure.
- `LOG.md`: una riga per ogni giro (voci aperte e ultime 10).
- `reports/`: i rapporti completi, `AAAA-MM-GG.md`.

Quando: ogni lunedì dopo gate2-reconciler, e prima di ogni proposta di demo combinato o di soldi veri.
Regola dell'8 novembre: nessuna strategia del paper o del demo si spegne; si sceglie quale usare in produzione, non quale tenere viva.
- `reports/2026-11-09.md`: primo rapporto (solo misure).
- `reports/2026-11-16.md`, `reports/2026-11-23.md`: giri successivi (TIENI).
- `reports/2026-11-30.md`: giro prima dei soldi veri (G1 a 250, condizioni).
- `reports/2026-12-07.md`: giro sul 300% (TIENI; F5 al 300% non adatta al conto vero).
- `reports/2026-12-14.md`: giro del 14 dic (TIENI; parità di F5 non verificata, A19/A24/A25; prove 212-222 tutte no).
- `reports/2026-12-18.md`: confronto per il conto vero di gennaio (TIENI F5 al 300%; la metà e metà F5 + G11 prima sfidante, con le condizioni); misure in `reports/2026-12-18_misure.py` e `.json`.
- `reports/2026-12-21.md`: giro per la decisione del 4 gennaio (TIENI F5 oggi; sfidante F5 con la tendenza e tetto 50%, condizioni, cosa manca).
- `reports/2026-12-28.md`: giro settimanale (TIENI F5; prove 302 e 305; conti paper sul mercato vero consigliati, da approvare).
