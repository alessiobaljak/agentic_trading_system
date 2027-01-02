# Prova 362: risultati (solo 2016-2024), 2 gennaio 2027

## Riepilogo
**Esame intero: no, per tutte e due le versioni.** La versione fissata (A) rende quasi zero in nove anni (0,17% l'anno, con una discesa del 58%), lo SPY negli stessi giorni il 14,41% l'anno con discesa del 34%. Il 2025-2026 non è stato guardato.

## La prova come è scritta
`REGOLE.md`: comprare alla chiusura dopo che la società ha fissato il prezzo di un'offerta di azioni nuove (coppia di prospetti 424B), vendere dopo 7 sedute, IWM venduto per lo stesso importo, 20% del conto a posizione, al massimo 5. Versione B: solo dove il titolo era già sceso di almeno il 5%.

## Implementazione
Programmi in `stock/ricerca/dati/p362/tmp/` (nessun salvataggio in git fatto da chi calcola): `scarico.py` (indici e prospetti), `filtri.py`, `casi.py` (casi), `controlli.py`, `aste.py` (aste di Alpaca), `conto.py` (motore), `rendimenti.py` (versioni, esame, informazioni), `rendimenti_comune.py`, `rimescolato.py`, `estremi.py`, `doppioni.py`, `cuk2020.py`. Numeri interi in `risultati.json` e `rimescolato.json`. Limiti rispettati: un processore, 2 GB, `nice -n 10`; cartella dati 82 MB.

Controlli prima dei rendimenti: dieci casi del 2019 e dieci di tutti gli anni letti a mano (sbagliati 0 e 0); prezzo in copertina contro la serie (torna 1.372, non trovato 38, non torna 6); motore su un caso a prezzi fermi (perde esattamente spese e prestito).

## Casi
Per anno 2016-2024: 129, 178, 171, 151, 239, 225, 78, 114, 131 (1.416, di 795 società; media 157, minimo 78): **i minimi (media 100, mai sotto 50) ci sono**. Usati 1.412 (tolti 4 con la serie di prezzi sbagliata, `AMBIGUITA.md` punto 23). Con vendita anche di un socio 311; società di prestito alle imprese 4; con almeno una seduta fra annuncio e prezzo 91.

## Versioni provate
Due, le sole dichiarate: A e B. Registro: `varianti.csv` (con le righe di informazione, che non decidono).

## Risultati per versione
| | A (fissata) | B | SPY stessi giorni |
|---|---|---|---|
| casi / operazioni | 1.412 / 953 | 350 / 342 | - |
| rendimento l'anno | 0,17% | 2,77% | 14,41% |
| discesa più grande | -58,4% | -34,3% | -33,7% |
| Sharpe (252 giorni) | 0,10 | 0,29 | 0,84 |
| mesi in guadagno su cento | 54,6 | 60,2 | 71,3 |
| conto finale da 10.000 $ | 10.153 | 12.788 | - |
| spese / prestito IWM / debito / interessi incassati ($) | 1.117 / 1.673 / 15 / 767 | 515 / 665 / 1 / 1.798 | - |
| casi saltati a conto pieno | 459 | 8 | - |
| copertura IWM media (minima) | 96% (78%) | 97% (80%) | - |
| investito medio; giorni senza posizioni | 58%; 10% | 21%; 43% | - |
| comprato più venduto, massimo toccato | 222% | 203% | - |

Nessun caso saltato per il limite del 200% all'apertura né per quote intere. Il 200% è superato solo per il movimento dei prezzi. Margine: conto sempre almeno 1,6 volte il minimo.

## La lettura scritta prima
| condizione | A | B |
|---|---|---|
| più dello SPY con discesa non peggiore | no (0,17% contro 14,41%; -58% contro -34%) | no (2,77%; -34,3% contro -33,7%) |
| probabilità, Sharpe sopra lo SPY (almeno 0,80) | 0,011 (0,014 coi giorni veri) | 0,073 (0,073) |
| probabilità, differenza dallo SPY con sconto (almeno 0,80) | 0,059 | 0,049 |
| segnale rimescolato, giri che passano il criterio (al massimo 50 su 1.000) | 1 | 0 |
| netto positivo (oltre gli interessi) | no (-0,02% l'anno) | sì (1,48% l'anno) |
| nessun anno in perdita oltre gli interessi | no: 2017, 2018, 2020, 2021, 2022 | no: 2017, 2018, 2021, 2024 |
| t robusto almeno 3 | -0,00 | 0,29 |
| probabilità che non sia fortuna, con sconto (almeno 0,80) | 0,44 | 0,57 |
| rendimento medio per caso coperto, netto, almeno 0,5% | -0,095% (lordo 0,048%) | 0,28% (lordo 0,43%) |
| **esame intero** | **no** | **no** |

Giorni efficaci: A 2.440 contro 2.264 veri; coi giorni veri il t resta -0,00. Anni in perdita contati col guadagno composto: gli stessi. Il segnale rimescolato è superato solo in senso formale (il criterio non riesce quasi mai a caso, e non riesce nemmeno alla strategia). Società prese a caso: rendimento medio -2,4% (A) e 0,7% (B) l'anno; il 72% e il 76% dei giri rende meno della strategia.

## Per anno (conto / SPY / conto meno interessi / casi)
| anno | A | SPY | A meno interessi | casi A | B | B meno interessi | casi B |
|---|---|---|---|---|---|---|---|
| 2016 | 7,8% | 12,0% | 7,5% | 129 | 15,3% | 15,0% | 31 |
| 2017 | -2,3% | 21,7% | -3,2% | 178 | -2,1% | -3,0% | 53 |
| 2018 | -0,4% | -4,6% | -2,4% | 168 | -6,4% | -8,3% | 50 |
| 2019 | 21,3% | 31,2% | 19,2% | 151 | 5,5% | 3,4% | 32 |
| 2020 | -14,5% | 18,3% | -14,9% | 239 | 21,2% | 20,8% | 65 |
| 2021 | -25,3% | 28,7% | -25,4% | 225 | -21,2% | -21,2% | 66 |
| 2022 | -0,0% | -18,2% | -2,0% | 77 | 12,8% | 10,8% | 13 |
| 2023 | 16,4% | 26,2% | 11,2% | 114 | 10,2% | 5,0% | 19 |
| 2024 | 7,4% | 24,9% | 2,3% | 131 | -3,3% | -8,4% | 21 |

## Informazioni accanto (non decidono)
| rendimento l'anno (discesa) | A | B |
|---|---|---|
| senza i 10 migliori | -7,2% (-69%) | -3,9% (-50%) |
| scarto 0,05% per lato sulle azioni | -1,8% (-60%) | 2,1% (-36%) |
| prestito di IWM zero | 2,1% (-57%) | 3,5% (-33%) |
| prestito cinque volte | -5,8% (-63%) | 0,3% (-39%) |
| debito compensato | 0,18% (-58%) | 2,77% (-34%) |
| contanti a zero | -0,6% (-59%) | 1,1% (-34%) |
| tenendo i 4 casi di serie sbagliata | 0,28% (-58%) | uguale |
| senza anche il doppione CUK 2020 | -0,4% (-58%) | 2,2% (-34%) |

Nessuna cambia l'esito. «Senza i titoli non facili da prestare» non si applica: si vende solo IWM. Con le chiusure delle barre al posto delle aste: 0,17% (A) e 2,77% (B).

Offerte con almeno una seduta fra annuncio e prezzo (il caso dello studio): 91 casi, per caso coperto lordo 0,49%, netto 0,35%, mediana -0,22%. Offerte di una notte: 1.321 casi, lordo 0,02%, netto -0,13%.

## Sensibilità alle versioni vicine
Non provate oltre le due dichiarate. Il risultato dipende da pochi casi (riga «senza i 10 migliori»).

## Anomalie e possibili errori
1. **Alto, strumento comune (`legame_tutte.parquet`), non corretto**: alla vecchia Cadence Bancorporation è legata la serie oggi chiamata CADE, che nel 2018 era BancorpSouth (3 casi, tolti).
2. **Medio**: Carnival spa e plc depositano lo stesso prospetto con due numeri SEC, quindi un'offerta conta due volte e una volta con la serie dell'altro titolo (CUK). Il 2022 è stato tolto prima dei rendimenti; il 2020 è stato visto **dopo**, resta nel risultato che decide ed è in tabella quanto pesa. Nessun altro prospetto contato due volte.
3. **Basso**: 10 casi senza aste riconosciute (SRCI, VTLE, LUMO, CADE, AAIC, RVLP) usano le chiusure delle barre; in tutto 10 entrate e 13 uscite senza asta; IWM un giorno senza asta.
4. Il segnale rimescolato si è fermato due volte per memoria prima di finire; nessun numero era uscito, poi rifatto intero con lo stesso seme. Non sono versioni.
5. Nessun comando fermato dai controlli.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Il legame fra serie e società va corretto per Cadence (e controllato per chi ha preso il simbolo di un'altra dopo una fusione)? Decide chi tiene gli strumenti comuni.

## Non verificato
I 38 casi senza un prezzo leggibile in copertina; la vendibilità di IWM allo scoperto oggi su Alpaca; il revisore non ha visto niente; nessun dato 2025-2026.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-26). I punti 22-26 sono stati scritti dopo lo scarico e prima di ogni rendimento.

## Fatti per la scheda
* **Legame serie-società (2 gennaio 2027)**: in `legame_tutte.parquet` una società può avere la serie di un'altra che poi ha preso il suo simbolo (Cadence Bancorporation e BancorpSouth, CADE): si confronta il prezzo scritto nel documento con la serie.
* **Depositi congiunti (2 gennaio 2027)**: società gemellate (Carnival spa e plc) depositano lo stesso prospetto con due numeri SEC: i doppioni si tolgono anche per numero di deposito, non solo per società.
* **Chiusure (2 gennaio 2027)**: su 1.406 casi con l'asta riconosciuta, nei giorni di entrata, uscita e riporto nessuna chiusura d'asta di Alpaca dista oltre il 3% dalla chiusura della barra giornaliera.
