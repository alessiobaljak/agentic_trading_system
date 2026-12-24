# Prova 169: offrire liquidità all'asta di chiusura con ordini limite (regole scritte prima del calcolo, 24/12/2026)

**Perché dovrebbe rendere**: gli studi sull'asta di chiusura (Bogousslavsky e Muravyev 2023) trovano che i fondi che devono comprare o vendere alla chiusura spostano il prezzo e che lo spostamento torna indietro in gran parte entro la mattina dopo.
Un ordine limite di chiusura compra solo quando il prezzo d'asta è stato spinto in giù (o vende allo scoperto quando è stato spinto in su). **Pilota già visto (dichiarato)**: sui 225 giorni campione, scarti d'asta sotto −0,3% (contro il prezzo
15:55-15:59) seguiti da una notte migliore della mediana di 0,10-0,12%, sotto −1% di 1,3% (30 casi); quei giorni sono esclusi dal giudizio.
**Regole**: universo dei 500. Riferimento P1 = prezzo medio pesato 15:40-15:44 (dati della prova 162), noto prima delle 15:50. Ordini limite di chiusura a P1 × (1 − x) per comprare e, nelle versioni a due lati, a P1 × (1 + x) per vendere allo scoperto.
Eseguito se il prezzo ufficiale d'asta tocca il limite; si paga il prezzo d'asta. Uscita: asta ufficiale d'apertura del giorno dopo (prezzo corretto per dividendi e frazionamenti con il rapporto fra serie aggiustata e non). Prestito 3% l'anno sui venduti, tassa SEC.
**Quali titoli**: capacità di notte 2 volte il conto: 20 ordini da 1.000 $ (10.000 $), 200 ordini (100.000 $); scelti per scarto medio assoluto fra asta e P1 nelle 21 sedute prima.
**Versioni**: x = 0,3 0,5 1,0% × un lato, due lati × 20, 200 ordini = 12. **V0 fissata: x = 0,5%, due lati, 200 ordini.** Letture obbligate, lettura finale ed esame: come la 168. Accanto: guadagno coperto con lo SPY (meno la notte dello SPY per l'esposizione netta).
