# Prova 348: la notte con lo SPY al posto dei venduti. Fermata alle parità (1° gennaio 2027)

**Nessun risultato delle versioni**: il controllo dei prezzi dello SPY scritto nelle regole non torna. Le regole dicono di fermarsi. Nessuna delle sette condizioni è stata calcolata, nessuna variante registrata. Solo dati fino al 31/12/2024.

## Controlli fatti (`python3 -m stock.ricerca.prova_348.conto parita`, esito in `parita.json`)
| Controllo | Esito |
|---|---|
| 1. il codice rifà `originale_G1` della 258 (con 0,01% di scarto) | sì: 1.760 giorni, differenza massima 1e-16 |
| 2. comprati di V0, V1, V2 uguali all'originale | sì (serie calcolate in memoria solo per il confronto, non stampate né salvate) |
| Notte dello SPY (Yahoo con dividendo) contro `nspy` della tavola | **no**: 20 notti oltre 0,10% (ammesse 17), somma con segno 3,8 punti (ammesso 1) |

## Perché non torna
Confronto dei due prezzi con le aste ufficiali dello SPY (`dati/aste1500`, 1.760 notti 2018-2024), solo prezzi, nessun rendimento della strategia:
| Fonte | Notti oltre 0,10% dalle aste | Somma con segno | Sulle 20 notti discordi, vicine alle aste |
|---|---|---|---|
| `SPY.csv` di Yahoo | 10 | −2,25 punti | 17 |
| `nspy` (barre giornaliere di Alpaca) | 29 | −5,92 punti | 1 |

Il termine di paragone scritto nelle regole (`nspy`) è il più lontano dalle aste. Anche Yahoo però supera la soglia di 1 punto contro le aste: con il segno di Yahoo la vendita dello SPY sembrerebbe un poco migliore o peggiore di quella vera per 2,25 punti di notte in sette anni, su metà del conto.

## Cosa serve per ripartire (decide la sessione principale, prima di ogni rendimento)
Proposta: la gamba SPY usa i **prezzi ufficiali delle aste** di `dati/aste1500` (la stessa fonte dei titoli), con il dividendo da `SPY.csv`; il controllo diventa: tutte le 1.760 notti presenti, confronto con Yahoo solo informativo. È un cambio della sezione 3 delle regole. Nessuna versione è stata vista, quindi il cambio non è scelto sui risultati.

## Non verificato
Versioni, condizioni, rimescolati, esame: non calcolati. Il 2025-2026 non è stato aperto.

## Fatti per la scheda
* (1/1/2027) Le barre giornaliere di Alpaca non danno i prezzi d'asta dello SPY: sulle notti 2018-2024, 29 su 1.760 distano oltre 0,10% dalle aste ufficiali (`dati/aste1500`, che contiene anche lo SPY 2016-2024); `SPY.csv` di Yahoo 10.
