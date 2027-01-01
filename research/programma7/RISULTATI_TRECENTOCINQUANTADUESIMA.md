# Prova 352: ordine in attesa sul contratto a tre mesi, coperto sul perpetuo (2021-2024)

## Riepilogo
Nessuna delle tre versioni passa l'esame. Periodo chiuso mai letto. Nessuna discesa da rileggere per l'esame (la discesa è comunque calcolata minuto per minuto sull'intero periodo).

| versione | netto composto | somma | annuo | discesa al minuto | Sharpe 52 sett. | t | probabilità | esito |
|---|---|---|---|---|---|---|---|---|
| A | +7.20% | +7.02% | +1.75% | 7.51% | 0.92 | 1.97 | 0.985 | NON PROMETTENTE: t robusto 1.97 sotto 3 |
| B | +3.54% | +3.54% | +0.87% | 7.25% | 0.50 | 1.09 | 0.874 | NON PROMETTENTE: anni non positivi 2023; t robusto 1.09 sotto 3 |
| C | +8.61% | +9.09% | +2.08% | 11.33% | 0.34 | 0.66 | 0.803 | NON PROMETTENTE: anni non positivi 2022,2023,2024; t robusto 0.66 sotto 3 |

Condizioni: A netto positivo sì, ogni anno positivo sì, t da 3 **no** (1,97), probabilità da 0,80 sì (0,985). B netto sì, anni **no** (2023), t **no** (1,09), probabilità sì (0,874). C netto sì, anni **no** (2022, 2023, 2024), t **no** (0,66), probabilità sì (0,803).

## La prova come è scritta
`TRECENTOCINQUANTADUESIMA.md`, con la sezione «Chiuso prima del calcolo» (commit 9b1d88b6). A: limite 1% sotto il riferimento, uscita a scadenza. B: 2%, a scadenza. C: 1%, uscita alla convergenza, con rientro. Gambe al 25% del conto.

## Implementazione
`research/programma7/trecentocinquantaduesima.py`, già nel commit 4391f5c6 (non fatto da me); la modifica descritta sotto non è salvata. Seme 352. Risultati in `risultati_trecentocinquantaduesima/` (riassunto.json, dati.json, operazioni, settimane e giorni per versione). Dopo il calcolo ho tolto una condizione ridondante sul funding (equivalente, numeri invariati).

## Versioni provate
Tre (A principale, B, C), una riga ciascuna in `research/trials/trecentocinquantaduesima.csv`. Nessun'altra versione.

## Risultati per versione e per anno
Netto composto sui giorni veri; lordo, spese e funding sono le somme delle operazioni chiuse nell'anno, in quota del conto alle 00:00 del giorno d'entrata. Vincita, perdita e peggiore in quota del conto.

| v | anno | netto | lordo | spese | funding | entrate BTC/ETH | ore medie | vinte | vincita media | perdita media | peggiore | uscite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | +4.99% | -1.90% | +0.40% | +7.21% | 4/4 | 1384 | 75% | +0.84% | -0.06% | -0.10% | scadenza 8 |
| A | 2022 | +0.30% | -0.07% | +0.37% | +0.75% | 4/4 | 1884 | 62% | +0.16% | -0.17% | -0.27% | scadenza 8 |
| A | 2023 | +1.50% | -1.46% | +0.43% | +3.40% | 4/4 | 1567 | 75% | +0.46% | -0.62% | -0.87% | scadenza 8 |
| A | 2024 | +0.29% | -2.51% | +0.37% | +3.16% | 4/4 | 1175 | 62% | +0.14% | -0.13% | -0.36% | scadenza 8 |
| B | 2021 | +3.36% | -0.20% | +0.31% | +3.82% | 4/3 | 1014 | 100% | +0.47% | +0.00% | +0.04% | scadenza 7 |
| B | 2022 | +0.06% | +0.34% | +0.32% | +0.04% | 4/3 | 1301 | 57% | +0.31% | -0.39% | -0.72% | scadenza 7 |
| B | 2023 | -1.20% | -1.90% | +0.30% | +1.00% | 2/4 | 886 | 33% | +0.30% | -0.45% | -0.63% | scadenza 6 |
| B | 2024 | +1.34% | -1.02% | +0.34% | +2.69% | 3/4 | 974 | 71% | +0.36% | -0.24% | -0.30% | scadenza 7 |
| C | 2021 | +20.29% | +19.12% | +2.75% | +3.00% | 39/18 | 86 | 67% | +0.57% | -0.13% | -0.46% | convergenza 53, scadenza 4 |
| C | 2022 | -8.99% | +4.58% | +13.74% | -0.19% | 66/212 | 9 | 42% | +0.09% | -0.12% | -1.13% | convergenza 277, scadenza 1 |
| C | 2023 | -0.37% | +1.17% | +1.92% | +0.41% | 16/23 | 108 | 67% | +0.10% | -0.22% | -0.99% | convergenza 36, scadenza 3 |
| C | 2024 | -0.43% | -0.25% | +0.94% | +0.76% | 9/11 | 184 | 50% | +0.18% | -0.23% | -0.80% | convergenza 17, scadenza 3 |

| v | entrate (a mercato) | spese | funding | lordo | costo medio sulla gamba | Sharpe 365 | discesa ai prezzi peggiori | discesa a fine giorno | peggior perdita aperta di una coppia | tempo con posizione |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 32 (0) | +1.56% | +14.52% | -5.94% | 0.204% | 0.92 | 11.91% | 1.76% | -6.09% | 74% |
| B | 27 (0) | +1.27% | +7.55% | -2.77% | 0.196% | 0.50 | 11.72% | 2.63% | -5.90% | 52% |
| C | 394 (6) | +19.35% | +3.98% | +24.61% | 0.201% | 0.34 | 14.14% | 10.97% | -6.09% | 35% |

Spese per anno e per operazione nei file delle operazioni. I giorni fuori esame (1-3 gennaio 2021, 30-31 dicembre 2024) valgono zero. La serie dell'esame ha 203 settimane, dal primo lunedì con dati dei contratti.

## Controlli scritti prima (informano)
| v | controllo | entrate | netto composto | discesa | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| A | riempimento severo 0 10 | 32 | +6.26% | 7.51% | +5.03% | +0.27% | +0.61% | +0.29% |
| A | conto severo scarto 0 10 | 32 | +4.05% | 7.65% | +4.47% | -0.22% | +0.04% | -0.22% |
| A | copertura t piu 2 | 32 | +6.14% | 9.39% | +3.36% | +0.48% | +0.26% | +1.93% |
| A | copertura t piu 61 | 32 | +12.29% | 9.25% | +8.45% | +0.88% | -0.50% | +3.15% |
| A | senza funding | 32 | -7.30% | 10.19% | -2.35% | -0.45% | -1.86% | -2.83% |
| A | senza cinque migliori | 32 | +1.11% | 5.02% | +0.63% | +0.31% | -0.12% | +0.29% |
| A | solo bitcoin | 16 | +1.78% | 5.02% | +0.49% | +0.36% | +0.80% | +0.12% |
| A | solo ether | 16 | +5.25% | 6.57% | +4.50% | -0.07% | +0.62% | +0.17% |
| B | riempimento severo 0 10 | 27 | +2.19% | 7.25% | +3.36% | -1.24% | -1.21% | +1.34% |
| B | conto severo scarto 0 10 | 27 | +0.36% | 7.34% | +2.85% | -1.66% | -1.62% | +0.87% |
| B | copertura t piu 2 | 27 | +5.13% | 7.43% | +4.40% | +0.02% | -2.20% | +2.95% |
| B | copertura t piu 61 | 27 | +8.41% | 8.28% | +7.66% | -1.17% | +0.54% | +1.35% |
| B | senza funding | 27 | -4.11% | 8.08% | -0.56% | -0.01% | -2.18% | -1.40% |
| B | senza cinque migliori | 27 | -0.18% | 5.35% | +1.46% | -0.52% | -1.22% | +0.12% |
| B | solo bitcoin | 13 | +0.31% | 5.35% | +1.00% | -0.13% | -0.70% | +0.14% |
| B | solo ether | 14 | +3.08% | 5.91% | +2.25% | +0.15% | -0.52% | +1.19% |
| C | riempimento severo 0 10 | 325 | +3.23% | 14.83% | +19.29% | -11.52% | -1.78% | -0.42% |
| C | conto severo scarto 0 10 | 325 | -16.96% | 29.35% | +15.20% | -23.73% | -3.85% | -1.71% |
| C | copertura t piu 2 | 385 | +10.77% | 13.47% | +21.37% | -10.96% | -0.89% | +3.42% |
| C | copertura t piu 61 | 293 | +7.36% | 19.41% | +17.49% | -11.78% | +1.58% | +1.97% |
| C | senza funding | 394 | +4.08% | 11.78% | +16.52% | -8.89% | -0.75% | -1.23% |
| C | senza cinque migliori | 394 | -3.30% | 11.34% | +7.31% | -9.05% | -0.38% | -0.53% |
| C | solo bitcoin | 130 | +6.54% | 4.52% | +9.01% | -2.68% | +0.04% | +0.39% |
| C | solo ether | 264 | +2.19% | 8.46% | +10.61% | -6.46% | -0.38% | -0.85% |

Controllo a caso (200 estrazioni, somma dei netti in quota del conto; entrate a mercato):

* A: vera +7.02%, media a caso +1.54%, 95° percentile +4.13%, estrazioni sotto la vera 100%, entrate non piazzate in media 0.0.
* B: vera +3.51%, media a caso +1.61%, 95° percentile +3.96%, estrazioni sotto la vera 91%, entrate non piazzate in media 0.0.
* C: vera +9.24%, media a caso -20.50%, 95° percentile -18.65%, estrazioni sotto la vera 100%, entrate non piazzate in media 0.5.

Filtro di prezzo: nessun livello sotto il 97% del perpetuo. Ordini saltati per i minimi: nessuno.

## Conteggi delle regole rifatti
A e B tornano tutti. C (Bitcoin/Ether): 2021 39/18 (scritto 40/18), 2022 66/212 (scritto 66/222, **non torna**: 10 casi, 4,5%), 2023 16/23 (scritto 16/24), 2024 9/11. Pochi casi: A e B in tutti gli anni, C nel 2024.

## Sensibilità alle versioni vicine
Da 1% (A) a 2% (B): meno entrate (32 contro 27), netto da +7,20% a +3,54%, il 2023 diventa negativo. Uscita anticipata (C): 394 entrate, spese 19% del conto, 2022-2024 negativi.

## Anomalie e possibili errori
* 18 aprile 2021, 03:25: il contratto di Ether di giugno chiude il minuto 24,5% sotto il perpetuo (-8% il minuto prima e dopo). È la causa della discesa al minuto di A (7,5% contro 1,8% a fine giorno). Dato letto com'è.
* A scadenza, alle 07:59, contratto e perpetuo non coincidono sempre: fino a 1,3% (settembre 2021). In tre casi il contratto non scambia alle 07:59 e vale la regola 6. La consegna vera usa una media dell'indice dell'ultima ora, qui non simulata.
* Il lordo dei prezzi di A e B è negativo: in media la copertura si vende sotto il livello d'acquisto (A: -0,84% in media, -0,58% mediana), cioè il perpetuo è già sceso quando l'ordine viene riempito. Il netto viene dal funding (senza funding A -7,30%, B -4,11%).
* `minuti` non dà il volume del perpetuo: «scambi» sul perpetuo vuol dire candela presente (nessun minuto mancante nel 2021-2024).
* Liquidazione non simulata. Il tocco in un minuto può non essere riempibile.
* Non fatto: la prova col pannello tagliato per lo sguardo nel futuro (il segnale usa solo t-1 e ore già chiuse per costruzione); la rilettura indipendente del codice.
* Un controllo dei dati a parte, nella fase di verifica, era stato negato dai permessi e non è stato rifatto allora; qui i dati sono letti dal programma della prova, come da incarico, senza blocchi. Dopo il calcolo un piccolo programma nella cartella temporanea ha riusato le funzioni della prova per guardare il minuto del 18 aprile e le scadenze.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte
* Per «scadenza» il valore è scritto all'indice 07:59 (istante 08:00); gli ordini ripartono dal minuto 08:01.
* Valore del conto alle 00:00 = chiusure del minuto 23:59, con il funding di mezzanotte.
* Apertura sotto L: prezzo L, commissione 0,05% e scarto 0,01%.
* «Conto severo» (scarto 0,10% e passaggio 0,10%) aggiunto dal metodo, punto 60.
* Controllo a caso: minuti fra quelli del contratto da operare con M valida, senza sovrapposizioni; quantità sul conto di partenza.
* Tabelle per anno: netto per giorno, operazioni per anno d'uscita, entrate per anno d'entrata.

## Fatti per la scheda
* Il 18 aprile 2021 alle 03:25 UTC il contratto di Ether a giugno 2021 chiuse il minuto circa 25% sotto il perpetuo.
* Alle 07:59 del giorno di scadenza la chiusura del contratto a tre mesi di Bitcoin o Ether può distare oltre l'1% da quella del perpetuo.
