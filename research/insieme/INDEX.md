# Le strategie del paper tutte insieme: la memoria del regista (crypto)

Aperta il 30 dicembre 2026, dalle parole del proprietario: «serve creare un altro agente separato sia per crypto che per stock che lavori cercando di usare le strategie in paper tutte insieme per provare a massimizzare i risultati, come se fosse un
altro step del nostro flusso». La tiene **strategy-combiner** (`.claude/agents/strategy-combiner.md`); regole del passo in `REGOLE_COMUNI.md`, sezione 4b. Le azioni hanno la loro, in `stock/insieme/`.

## Le strategie di oggi (30 dicembre 2026)
Nel paper: F5, F5 con la tendenza, con il tetto al 30%, con il tetto al 50%, con la tendenza solo sulle comprate; G1, G1 con la tendenza, G1 con la tendenza a metà, G1 neutra, G11; gli eventi. Sul demo: G1 e F5 con la tendenza e il tetto al 50%.
Non ci sono più: i due conti con gli ordini sotto il prezzo (tolti il 29 dicembre).

## Già provato (non si rifà uguale)
| Prova | Cosa | Esito |
|---|---|---|
| 168 | G1, G11, G1 neutra e F5 a un quarto ciascuna, con i conti separati o le posizioni unite | quasi la stessa cosa di G1 da sola, discesa un po' più piccola |
| 228 | ogni lunedì solo la strategia andata meglio di recente | no: scegliere dal passato recente non batte il caso |
| 239 | F5 e G11 metà e metà | promettente, in misura nel paper a tavolino dal 15 dicembre |
| 256 | quote secondo il rischio fra F5, G1, G11 e G1 neutra | no: si somigliano troppo, vengono quasi parti uguali |
| 284 | F5, G1 e G11 con la tendenza a quote fisse | discesa più piccola di 5-10 punti a guadagno pari |

Mai provate insieme: tutte quelle che sono nel paper oggi, con F5 con la tendenza solo sulle comprate dentro.

## Le prove del regista
| 323 | tutte quelle del paper in un conto solo, 3 versioni (A conto unico con eventi, B solo dove le famiglie sono d'accordo, C leva secondo l'agitazione) | **no tutte e tre** (30 dicembre 2026): 163% / 137% / 148% l'anno contro 226% della migliore da sola; Sharpe 2,31 / 1,91 / 2,28 contro 2,57 delle parti uguali; caso 77°, 51°, 58° percentile. 2025-2026 non aperto. Proposta: parti uguali (`RISULTATI_323.md`) |
| 324 | le sole strategie con la tendenza, una per famiglia: A F5 tendenza solo sulle comprate + G1 con la tendenza, B F5 con la tendenza + G1 con la tendenza, a metà, conto unico da 1.000 USDT (`PROVA_324.md`) | **no tutte e due** (30 dicembre 2026): 209% / -35,0% e 201% / -27,4% contro 226% / -34,3% della migliore da sola; caso 100° percentile; 2025-2026 non aperto. Versioni in tutto 17 (`RISULTATI_324.md`) |
| 357 | «Comprare i crolli» sopra F5 tendenza solo sulle comprate, 2 versioni (A sopra, q 1/30; B 80/20) (`PROVA_357.md`) | **Corretta** (F5 ferma fino al lunedì): A 313% / -36,4% contro 226% / -37,5% di F5TL, **non passa** il criterio 5 per 0,29 punti di discesa senza i 10 giorni migliori; B no; 2025-2026 non aperto (1° gennaio 2027; il primo calcolo, 328% / -29,4%, era sbagliato). Versioni in tutto 19. Lezione per il regista: rifare F5 con il suo motore a settimane, mai pesi del lunedì ripetuti ogni giorno (`RISULTATI_357.md`) |

**In avanti** (il proprietario, 2 gennaio 2027: «Sì, misurala»): la 357 A a tavolino ogni lunedì, `misura_357.py` → `MISURA_357.md`, dal 4 gennaio 2027, dai due conti paper.

## Misure di partenza (2021-2024, `misure_323.py`)
* Versioni già provate su strategie insieme negli stessi anni: 12 (168, 228, 239, 256, 284); con la 323 sono 15.
* Le dieci strategie sul funding si somigliano (settimane: da 0,49 in su; F5T e F5TB sono quasi la stessa, 0,999); solo gli eventi sono diversi (fra −0,05 e 0,02). Unendo i conti si annulla l'1,2% delle posizioni e circa il 9% delle spese (16,3% → 14,9% l'anno).
* Nelle 67 settimane in cui F5 e G1 perdono entrambe, perdono in media tutte le altre tranne gli eventi.
* La migliore da sola per guadagno annuo: F5 con la tendenza solo sulle comprate.
* Eventi rifatti giorno per giorno: 23% l'anno, discesa -19%, Sharpe 1,14 (la serie spalmata dice 3,52: non usarla per il rischio).
* Per rifare il calcolo in una macchina nuova: possono mancare candele e giorni del pannello di monete nuove (vedi `PROVA_323.md`, «Chiuso prima del calcolo»).
