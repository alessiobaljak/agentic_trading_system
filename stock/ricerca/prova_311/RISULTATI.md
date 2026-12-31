# Prova 311: società che si sciolgono e restituiscono i soldi ai soci

31 dicembre 2026. **La prova si ferma: non misurabile.** I casi sono 13, meno dei 20 chiesti dalle regole. Nessun rendimento calcolato.
**Esame intero: no** (non eseguito: troppo pochi casi; nessun anno e nessuna condizione misurati). Il 2025-2026 non è stato guardato.

## La prova come è scritta
`REGOLE.md`: «Attesi 30-60 casi; sotto 20 la prova si ferma come non misurabile».

## Il conteggio
| Passo | Numero |
|---|---|
| Documenti trovati dalle due frasi, 2016-2024 | 3.557 documenti, 1.229 società |
| Tolte: società veicolo / fondi (senza codice di settore) | 294 / 30 |
| Restano / con una serie di prezzi | 905 / 775 |
| Con prezzo almeno 1 $ e scambi almeno 100.000 $ al giorno in almeno una data | 676 (2.385 documenti, tutti letti) |
| Con «plan of ... liquidation o dissolution» nei primi 30.000 caratteri | 18 |
| Che chiedono davvero di approvarlo (lettura, `scelte.csv`) | 15 |
| **Con prezzo e scambi al primo documento (casi di V1 e V2)** | **13** (12 senza Sohu, che non restituisce contanti) |
| Casi di V3 (dal documento definitivo) | 11 |

Casi per anno (V1): 2018 1, 2019 2, 2020 1, 2021 1, 2022 1, 2023 1, 2024 6; 2016 e 2017 nessuno.
Quasi tutti gli altri documenti contengono la frase solo nelle clausole di cambio di controllo dei piani di compenso.
Anche contando tutte le 22 società con un qualunque accenno (compreso «to dissolve» senza piano), tolte le tre lette come false, si arriva al massimo a 19: sotto 20 in ogni lettura.

## Implementazione
`comune.py`, `cerca.py`, `candidati.py`, `leggi.py`, `segna.py`, `conta.py`. Non salvati in git. `motore.py` e `dati.py` sono scritti ma **mai eseguiti né controllati**.
Testi dei documenti in `stock/ricerca/dati/p311/` (49 MB). Si rifà con gli stessi comandi, nell'ordine sopra.

## Versioni
Tre, registrate in `varianti.csv`, nessuna eseguita.

## Risultati per versione e per anno, sensibilità
Non ci sono.

## Anomalie e possibili errori
* La ricerca usa solo le due frasi scritte nelle regole: un piano chiamato «plan of liquidation and dissolution», senza nessuna delle due frasi, non viene trovato. Così mancano probabilmente dei casi (per esempio società immobiliari in liquidazione).
* Il tetto di 80 società delle regole contava la presenza della frase ovunque, non la proposta ai soci.
* La serie di prezzi non c'è per 130 società: non ho controllato se fra loro ci sono scioglimenti veri.

## Versioni non previste che proporrei (non eseguite)
Aggiungere la frase «plan of liquidation» (e «plan of liquidation and dissolution») alla ricerca. È una prova con dati diversi: la decide la sessione principale, prima di ogni rendimento.

## Cosa non è verificato
Il controllo a mano delle somme restituite (10 casi) non è stato fatto. Le operazioni societarie di Alpaca non sono state scaricate. La lettura a mano è di una sola persona e solo sulle società segnate.

## Domande aperte
Vale la pena riscrivere la ricerca con la frase «plan of liquidation», in una prova nuova o con un'aggiunta datata alle regole, prima di ogni rendimento?

## Letture scelte
In `AMBIGUITA.md`.
