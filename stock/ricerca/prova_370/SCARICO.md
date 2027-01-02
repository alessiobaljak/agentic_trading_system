# Prova 370: tempo di addestramento e riduzione proposta (2 gennaio 2027, prima di ogni rendimento)

## Misura (`tempo.py`, un processore, macchina carica: circa 7 programmi per 4 processori)
* Per immagine: addestramento 19,10 ms di orologio (18,17 di processore); controllo sul 30% 7,77 ms (7,18).
* Un'altra disposizione dei dati in memoria (canali in fondo), stessi conti: circa 15% in meno (15,3 ms contro 17,5-18,5). Non messa in `rete.py`.
* Rete: 708.866 pesi. Memoria massima del programma 1,2 GB.

## Totale con le regole come sono scritte
27 modelli (anni 2016-2024, semi 1-3); immagini per modello da 127.268 (2016) a 534.268 (2024), somma 2.944.412 per seme.
* Un giro di tutti i modelli: **36,5-38,5 ore**.
* Il minimo possibile è 3 giri per modello (il migliore e due senza miglioramento): **110-116 ore**.
* Con 5 giri 183-193 ore; con 10 giri 365-385 ore.
Il numero vero di giri non si conosce prima di addestrare. Con due processori il tempo scende, ma non è stato misurato; anche dimezzato resta oltre 30 ore.

**Quindi l'addestramento NON è stato lanciato.**

## Riduzioni possibili, da decidere prima di ogni rendimento (nessuna fatta)
Ore di processore con un processore, 14,87 ms per immagine in media.

| | Cosa cambia | Un giro | 3 giri | 5 giri | 8 giri |
|---|---|---|---|---|---|
| 1 (proposta) | tre modelli (2016 per 2016-18, 2019 per 2019-21, 2022 per 2022-24), un solo seme (1) | 3,4 | 10 | 17 | 28 |
| 2 | tre modelli come sopra, tre semi | 10,3 | 31 | 52 | 83 |
| 3 | un modello l'anno, un solo seme | 12,2 | 37 | 61 | 98 |

Proposta: la 1. È la sola che sta sotto 30 ore con un processore anche se servono 8 giri. Il prezzo: un seme solo (risultato più esposto al caso dell'avvio) e modelli vecchi fino a tre anni (lo studio addestra una volta e misura 19 anni). Con due processori liberi dopo le 14:00 la 2 potrebbe starci con 3-5 giri: non misurato.
Il modello 2016 seme 1 (solo fondi, circa 0,5 ore a giro) è uguale in tutte le scelte: lanciato per primo dice quanti giri servono.

## Per riprendere
`immagini.py` (fatto, `dati/p370/vero/`) poi `rete.py tutto` (riprende da dove è, un salvataggio a giro). Per le riduzioni vanno cambiati `ANNI`, `SEMI` e gli anni dei punteggi in `rete.py`. Il programma dei risultati (versioni, rimescolato, esame) non è ancora scritto; il conto è in `conto.py`.
