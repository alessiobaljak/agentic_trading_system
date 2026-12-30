# Prova 259: i sei giorni delle vendite di fine mese (regole scritte il 30 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare
Chi deve avere contanti a fine mese (fondi, pensioni, chi paga uscite e distribuzioni) vende qualche giorno prima, per i tempi di consegna, e vende
soprattutto i titoli che gli pesano meno: quelli **molto sotto il massimo dell'ultimo anno**. In quei giorni il mercato rende poco, i titoli lontani dal
massimo perdono contro quelli vicini. Chi paga: il venditore costretto dal calendario.
Fonti: D. Nathan e M. Suominen, «Anomalies on a Schedule: Month-End Liquidity Demand and the Factor Zoo», SSRN 6909918, giugno 2026 (finestra di sei
sedute che finisce quattro sedute prima della fine del mese; circa metà del premio di 153 anomalie cade lì; lo spostamento di un giorno dopo il passaggio
alla consegna in un giorno). Meccanismo di base: Etula, Rinne, Suominen e Vaittinen, «Dash for Cash», Review of Financial Studies 2020.
**Detto onestamente**: il campione dello studio (1963-2025) contiene il nostro 2016-2024. La nostra prova non è un fuori campione sul fatto: misura se
si può incassare con 10.000 $, sulle grandi, con i costi veri.
Parenti nel registro (solo i nomi): 16 (vicino al massimo dell'anno, tenuto tutto il mese), 45, 88, 146 (fine mese). Domanda diversa: la distanza dal
massimo usata **solo** nei sei giorni delle vendite, e lo SPY tolto in quei giorni.

## Dati
Alpaca giornaliere gratuite (file in `stock/ricerca/dati/`, controllati il 30 dicembre 2026), passate da `rettifiche.correggi()`, barre a volume zero
buttate; società dal legame `legame.attacca()`; simboli da `simboli.simboli_noti()`; SPY rendimento totale da `dati/SPY.csv` (Yahoo); contanti da
`contanti.py`. Solo fino al 31/12/2024. Aste di `aste.py` se la prova le ha per questi titoli; altrimenti chiusura giornaliera, e si scrive.
Casi (solo contati): 108 mesi nel 2016-2024; con un anno di storia per il massimo la prova va da **febbraio 2017** a dicembre 2024, 95 mesi, circa 570 sedute di finestra.

## Universo
A fine di ogni mese: azioni di società con legame SEC (fuori fondi quotati, chiusi, privilegiati, quote), 252 sedute di storia, chiusura non rettificata
almeno 10 $; le **500** con la mediana più alta del controvalore scambiato nelle ultime 63 sedute. Una sola classe per società. Di chi esce dalla borsa
si tiene l'ultimo prezzo vero.

## Segnale
Rapporto = chiusura rettificata / massimo delle chiusure rettificate delle ultime 252 sedute, all'ultima seduta del mese M-1 (noto alle 16:00 di quel
giorno, molte sedute prima di ogni ordine). Vicini = i 30 col rapporto più alto; lontani = i 30 col più basso (a pari merito: controvalore maggiore).
Lo studio usa i decili: qui 30 per parte perché con 10.000 $ posizioni più piccole non si aprono.

## Finestra ed esecuzione
τ = ultima seduta del mese M. Fino al 27 maggio 2024: rendimenti delle sedute da τ-9 a τ-4 (entrata all'asta di chiusura di τ-10, uscita all'asta di
chiusura di τ-4). Dal 28 maggio 2024 (consegna in un giorno): da τ-8 a τ-3. Il calendario è noto in anticipo. Pesi uguali all'entrata, nessun ritocco dentro.

## Versioni (tre, fissata la V1)
* **V1 (fissata)**: fuori dalla finestra 100% SPY. Nella finestra SPY venduto, 100% lunghi i vicini e 100% venduti allo scoperto i lontani.
* **V2**: SPY 100% sempre; nella finestra in più 50% vicini e 50% corti lontani.
* **V3** (senza corti): fuori dalla finestra 100% SPY; nella finestra 100% vicini al posto dello SPY.

## Spese (`stock/README.md`)
Commissione 0; tassa SEC sulle vendite; 0,0043 $ per azione per lato nelle aste (scarto zero; se si usa la chiusura giornaliera, 0,02% per lato sui
titoli e sullo SPY); prestito 3% l'anno sui corti (accanto, solo informazione, 0%); dividendi incassati e pagati; 6,75% su 360 giorni sui lunghi oltre
il 100% del conto (il ricavato dei corti non riduce il debito; accanto, solo informazione, compensato); margine dei corti controllato ogni giorno.
Conto 10.000 $: i corti a quote intere (i nomi che non si possono aprire si saltano, il peso va agli altri lontani, e si dice quanti); i lunghi anche a frazioni.

## Lettura scritta prima (versione V1; V2 e V3 riportate)
1. **Criterio del proprietario**: rende più dello SPY degli stessi giorni con discesa massima non peggiore.
2. **Due probabilità almeno 0,80**: (a) Sharpe sopra quello dello SPY (`confronto_spy.probabilita_di_battere_lo_spy`); (b) la serie differenza V1 meno SPY
   con lo sconto per 3 versioni (`esame(differenza, sharpe_versioni=[le tre differenze], n_versioni=3)`, `esame.sconto.probabilita`).
3. **Esame intero**: `esame(x, confronto=spy, contanti=c, sharpe_versioni=[le tre], n_versioni=3)` e poi `giudizio.giudizio()`: al massimo un anno in
   perdita oltre gli interessi (il 2017 conta da febbraio), t robusto almeno 3, probabilità almeno 0,80.
4. **Rimescolato**: 1.000 giri in cui ogni mese la finestra è di sei sedute di seguito a partenza a caso nel mese e i due gruppi di 30 sono estratti a caso
   dai 500: il criterio 1 passa al massimo in 5 giri su 100.
5. Da riportare: la gamba fra vicini e lontani da sola, dentro e fuori la finestra; anno per anno; i giorni peggiori (i rimbalzi violenti dei titoli caduti:
   aprile 2020, gennaio 2021).

## Cosa la farebbe fallire
La gamba non guadagna nella finestra più che fuori; il guadagno sta solo nelle piccole (qui escluse); un rimbalzo dei titoli caduti porta una discesa
peggiore dello SPY; prestito e quote intere si mangiano il margine; t sotto 3 (probabile: 570 sedute di segnale sono poche).

## 2025-2026
Si apre solo se passano 1-4 e l'esame e il revisore scrive PASS; una volta, stesso codice. Passa se la V1 rende più dello SPY degli stessi giorni con
discesa non superiore, netto positivo, Sharpe almeno la metà e discesa non oltre 1,5 volte quelli del 2017-2024.
