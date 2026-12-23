# Difetti e cose da fare dell'area azioni (lista unica, dal 23 dicembre 2026)

Una riga per cosa, con il peso e dove è stata trovata. Quando si chiude, si toglie e si scrive in `STATO.md`.

## Codice degli ordini (un solo gruppo di correzioni, poi live-path-reviewer, poi l'ok del proprietario)
| Peso | Dove | Cosa | Trovato in |
|---|---|---|---|
| Alto | `demo2/` | il giro parte dentro una sessione e non sulla macchina (regola comune 6). Codice pronto e approvato il 23/12 (`demo2/macchina/`): manca l'installazione del proprietario | controllo dell'intento, 23/12 |
| Basso | `demo2/macchina/avvia.py`, `--prova` | con Yahoo o la Cboe fermi da molti giorni dice ancora «tutto a posto», con una nota: limitarla a un giorno di ritardo | `revisioni/2026-12-23-demo2-macchina.md` |
| Medio | `servizio/strategia_vix.py`, blocco «ordine non partito» | se la rete cade dopo che Alpaca ha accettato l'ordine, la cassa torna com'era e la regola resta ferma fino a un intervento a mano | `revisioni/2026-12-18-tetto-10k.md`, Medio B1 |
| Medio | `servizio/strategia_vix.py` | nessun allarme se l'ordine si esegue solo in parte; motivo di un ordine respinto non salvato | `revisioni/2026-12-16-ordine-day.md`, Medio 1; `2026-12-13-servizio-v2.md`, Medio 5 |
| Medio | `demo2/esegui.py`, righe del giornale | a borsa chiusa le righe portano la data della seduta dopo | controllo di qualità del 22/12 |
| Medio | `demo2/giro.sh` | se il salvataggio fallisce dopo un ordine, l'ordine resta fuori dal giornale | `revisioni/2026-12-17-secondo-demo.md` |
| Medio | `demo2/esegui.py`, fine del giro | se lo SPY è eseguito e poi cade l'ordine dell'IEF, la riga dello SPY non entra nel giornale (parti e posizione restano giuste) | `revisioni/2026-12-23-demo2-macchina.md`, Medio 4 |
| Medio | `demo2/` | dividendi e interessi sui contanti entrano nel conto ma non nelle cinque parti (circa 2,4 punti l'anno in meno per una parte sempre nello SPY, stima); prossimo stacco dello SPY a marzo 2027 | `revisioni/2026-12-21-leva-2.md`, Medio 3 |
| Medio | `demo2/` | `FERMO` blocca anche le vendite; manca un comando che venda tutto (decisione del proprietario) | idem, decisione 4 |
| Basso | `demo2/esegui.py`, `interessi` | contati dallo scambio e non dal regolamento | revisione della 153, trappola 54 |
| Basso | `demo2/esegui.py` | quote divise male fra le parti se la vendita «tutte ferme» si esegue in parte; piccole vendite di pochi dollari ogni giorno; controllo del potere d'acquisto solo dal campo di Alpaca; `assert 1.0 <= LEVA` | `revisioni/2026-12-21-leva-2.md`, R1, R2, Bassi 5 e 6 |

## Dashboard
| Peso | Cosa |
|---|---|
| Medio | le viste chieste dalla regola comune 7: guadagno a 7 giorni, 30 giorni e dall'inizio, giorno per giorno, per demo 1, demo 2 e paper; paper, demo e ricerca sugli stessi giorni (il mattone `CurveA100` esiste) |
| Medio | il paper mostra i numeri in avanti solo per la 13: aggiungere le altre dieci linee con lo SPY accanto |

## Ricerca
| Peso | Cosa |
|---|---|
| Alto | **56 bocciata dal revisore** (23/12): decisione del proprietario se toglierla dal demo e dal paper; il suo 2025-2026 usa anch'esso valori corretti dopo |
| Medio | strategie in corso mai passate dal revisore: 35, 60, 61 |
| Medio | 96 divisa su più giorni del mese (oggi dipende dal giorno di decisione): prova nuova con regole scritte prima |
| Medio | controllare le altre prove con serie FRED ricalcolate (trappola 61) e con lo SPY su giorni diversi (trappola 62) |
| Medio | la 50 nel 2025-2026 fa 12,5% l'anno con un giorno di attesa e 3,6% senza |
| Medio | da riaprire ora che il sito della SEC risponde: 25, 72, 79 |
| Basso | 118 e 120 hanno salvato serie del 2025-2026 senza registrarle (basi già aperte) |
| Basso | dalla 13 in poi il codice di salvataggio delle regole c'è in 31 righe del registro su 146: dalla 159 si scrive sempre |
| Basso | BATS e TXSE fuori dal filtro dei titoli della 13; 249 MB di file nel repository (in gran parte la 31) |
