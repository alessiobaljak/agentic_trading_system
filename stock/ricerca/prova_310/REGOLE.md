# Prova 310: il premio dell'inquinamento (comprare chi emette più sostanze tossiche rispetto ai suoi beni)

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Chi inquina di più, rispetto ai suoi beni e ai suoi simili dello stesso settore, porta un rischio che molti investitori non vogliono: nuove leggi, multe, cause. Chi lo compra è pagato per tenerlo; chi lo vende per regole proprie (fondi «responsabili») accetta di rendere meno.

Fonte: Hsu, Li e Tsou, «The Pollution Premium», Journal of Finance 78(3), 2023, pp. 1343-1392: dentro ogni settore, alte emissioni meno basse emissioni rendono circa 4,4 punti l'anno (dati dal 1991). Regole pubblicate su dati vecchi spesso non reggono. Il dato (registro delle emissioni tossiche dell'agenzia per l'ambiente) è mai usato in questa ricerca.

## Dati e disponibilità (gratuiti, controllati il 31 dicembre 2026)
* EPA, «TRI basic data files», un file CSV per anno (circa 65 MB): `https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/AAAA_US/csv`, anni 2014-2022. Colonne usate: capogruppo («STANDARD PARENT CO NAME», poi «PARENT CO NAME»), totale dei rilasci in libbre. Le diossine, in grammi, si escludono. File scaricati in `stock/ricerca/dati/p310/`.
* Beni totali («Assets») e nome della società al momento del deposito: `dati/conti/` (usati solo dopo la data di deposito).
* Aggancio per nome normalizzato (senza forma societaria e punteggiatura), solo uguaglianza esatta. Controllo fatto sul file 2016: 541 società quotate agganciate. Se in un anno sono meno di 200, la prova si ferma.
* Prezzi: `barre_tutte.parquet`, `legame_tutte.parquet`, `serie_complete.attacca_serie()`, `rettifiche.correggi()`, barre a volume zero scartate.
* Limite detto prima: i file scaricati oggi contengono le correzioni arrivate dopo la prima pubblicazione.

## Universo
Società agganciate, chiusura grezza almeno 5 $, scambi mediani di 20 giorni almeno 1 milione di dollari, settore (prime due cifre del codice) con almeno 5 società.

## Segnale e ora in cui è noto
All'ultima seduta di ottobre dell'anno A si usa il file delle emissioni dell'anno A-1 (pubblicato entro ottobre dell'anno A). Misura: rilasci diviso beni totali dell'ultimo bilancio annuale depositato. Ogni società ha il suo posto in classifica dentro il settore (da 0 a 1). La prima formazione è ottobre 2015 (emissioni 2014), tenuta dal primo giorno di prezzi del 2016. L'ultima è ottobre 2024.

## Entrata, uscita, quote
Coerenza con l'esame: la V1 compra e vende per lo stesso valore dentro i settori, senza borsa sotto; in un anno di calo guadagna se le alte emissioni scendono meno delle basse.

Una volta l'anno, alla chiusura della prima seduta di novembre (nel 2016: la prima seduta dell'anno per la formazione 2015). Si tiene dodici mesi.
* «Alte»: le 40 con il posto più alto nel settore (a parità, rilasci su beni più alti).
* «Basse»: le 20 con il posto più basso fra quelle la cui quota intera sta nella posizione.
* V1: comprate le alte per il 90% del conto, vendute le basse per il 90% (esposizione 180%, tetto 200%). Pesi uguali dentro ogni gamba, riportati al peso solo alla formazione; resto in contanti con gli interessi (nessuno sul ricavato delle vendite).
* Titolo uscito dalla borsa: chiuso all'ultima chiusura con scambi, soldi in contanti fino alla formazione dopo (nelle versioni con lo SPY: nello SPY).
* Conto da 10.000 $: nella V1 comprate a frazioni (225 $ l'una), vendute solo a quote intere (450 $ l'una); il ricercatore dice quanto è venduta davvero la gamba.

## Spese (`stock/README.md`, tutte)
Commissione 0; tasse SEC e FINRA; scarto 0,02% sulle 100 più scambiate e SPY, 0,05% sulle altre; prestito 3% l'anno (accanto, informazione, zero); dividendi; interesse 6,75% l'anno sui comprati oltre il 100% del conto, senza compenso dei corti; margine dei corti.

## Versioni (tre, in `varianti.csv`)
* **V1, fissata**: alte al 90% e basse vendute al 90%, senza borsa sotto.
* V2: le 40 alte al posto dello SPY (100% del conto).
* V3: SPY al 100%, più alte al 40% e basse vendute al 40% (esposizione 180%).

## Lettura scritta prima
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80, contando solo le 3 versioni (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato, 100 giri: le emissioni su beni rimescolate fra le società dello stesso settore nello stesso anno. Il criterio 1 passa al massimo in 5 giri su 100.

## Esame intero (obbligatorio, `stock/ricerca/giudizio.py`)
Nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti); t robusto almeno 3; probabilità almeno 0,80. Si riportano anche i giorni efficaci mai sopra i veri e gli anni in perdita col guadagno composto.

## Secondo periodo
Solo dopo lettura, esame e PASS del revisore, stesso codice (file delle emissioni fino al 2024): dal 2025 in poi la V1 deve rendere più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la farebbe fallire
Anni in cui chi inquina è punito (soldi verso i fondi «responsabili», crollo di chimica e materie prime nel 2018 e 2020); scommessa di settore o di valore scambiata per premio; agganci per nome che perdono le società piccole.

## Parenti
Nessuna per nome nel registro.

## Stima onesta
Senza borsa sotto il premio dello studio (circa 4 punti, meno il prestito dei venduti) è più piccolo di un anno medio dello SPY: passa solo se oggi il premio è molto più grande. Probabilità di passare tutto circa 0,01; se riesce, circa 1-2 punti l'anno sopra lo SPY.
