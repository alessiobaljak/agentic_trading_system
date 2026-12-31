# Prova 273: ambiguità chiuse (lettura più ovvia)

## 2026-12-31 02:49 UTC, prima di ogni conteggio e di ogni rendimento

1. **Prezzi**: `dati/p176d_barre.parquet` (tutte le azioni, corrette «all», con chiusura grezza), completato come fa `prova_272/completa.py` e `lungo()` di `prova_272/dati.py` con `dati/p272/giorni_mancanti.parquet`;
   barre a volume zero tolte; `correggi()` con aperture e chiusure. Nessun giorno dopo il 31/12/2024. SPY (confronto, V2, riempimento) da `dati/SPY.csv` (Yahoo, con dividendi); l'apertura corretta dello SPY è Open x Adj Close / Close.
2. **«Azione comune», «niente fondi quotati»**: serie legata a una società della SEC (`legame.py`) e nome (se noto) che non ha le parole tipiche dei fondi e dei titoli non ordinari (stessa espressione di `prova_176/completo.py`).
   Le serie senza società (fondi, ricevute di deposito estere, simboli non riconosciuti) non entrano nemmeno nella classifica per scambi.
3. **Classifica**: si tengono le serie con chiusura grezza del giorno del segnale almeno 5 $, una sola per società (la più scambiata), poi le prime 1.500 per media dei dollari delle ultime 63 sedute (giorni senza barre = zero). Poi si tolgono i codici SIC 6000-6999 (SIC mancante: esclusa e contata).
4. **«Depositati prima di quel giorno»**: la data di accettazione (ora di New York) è di un giorno precedente a quello del segnale.
5. **Ultimo bilancio**: moduli 10-K, 10-Q, 20-F, 40-F (e le loro transitorie e rettifiche); la data di bilancio più recente fra quelli già depositati; vale il primo deposito di quella data, da non più di 130 giorni.
6. **«Valore come depositato la prima volta»**: per ogni data di bilancio si prende il primo deposito che contiene voci degli anticipi a quella data, e la gerarchia delle voci si applica dentro quel deposito. Attivo: primo deposito di quella data. Solo dollari.
7. **Parte non corrente mancante** (nei due casi «corrente più non corrente»): vale zero solo se manca anche all'altra data; se l'altra data usa la somma e la presenza differisce, G non si calcola.
8. **«Stessa data di un anno prima, tolleranza 20 giorni»**: la data di bilancio più vicina a un anno prima, entro 20 giorni.
9. **Lista**: le 50 con G più alto e maggiore di zero; pari merito per scambi. Ognuna pesa 1/50; i posti vuoti vanno in SPY.
10. **Periodo**: primo segnale l'ultima seduta di aprile 2016 (la prima fine mese con 63 sedute), primo acquisto il 2 maggio 2016; ultimo segnale novembre 2024. Lo SPY si conta dall'apertura dello stesso giorno.
11. **Asta d'apertura**: prezzo d'asta di Alpaca (scambio più grande con codice O o Q), portato ai prezzi corretti col rapporto corretto/grezzo dello stesso giorno; dove manca, l'apertura della barra giornaliera (contato). Un titolo nuovo senza barra nel giorno d'entrata non si compra (il posto resta in contanti).
12. **Titolo che smette di scambiare**: nessuna barra per più di 10 sedute dopo l'ultima: esce all'ultima chiusura vera, i soldi restano in contanti fino al ribilancio. Se la stessa società continua il giorno dopo con un'altra serie (cambio di nome) a un prezzo entro il 30%, si continua con quella. Buchi fino a 10 sedute: si tiene l'ultimo prezzo.
13. **Dividendi**: nelle barre corrette «all» (reinvestiti nello stesso titolo alla data di stacco, non in contanti).

## 2026-12-31 02:53 UTC, dopo il primo passo (conteggi e 20 G più alti), prima di ogni rendimento

14. **I 20 G più alti** (una riga per società e data di bilancio, `primi20.txt`), guardati sulle voci di bilancio come depositate (XBRL dei due depositi: tutte le voci degli anticipi, attivo, passività, avviamento, ricavi):
    **errori di dato 0 su 20**. ImmunoGen 2017 (incasso iniziale di un accordo), Hortonworks x4 (abbonamenti in crescita), Agios 2016 (Celgene), EyePoint 2023 (licenza), Myovant 2020 (licenza Richter, da zero),
    Novavax 2024 x2 (contratti dei vaccini, con riclassificazione fra corrente e non corrente), Beam 2022 (Pfizer), Array 2016 x2 (accordi), Fortinet x4, Nutanix 2019 (cambio di regola: voce nuova contro vecchia, la crescita c'è anche nella cassa e nelle passività),
    Alnylam 2020 (Regeneron), Exelixis 2017 (Ipsen). Nessuna unità sbagliata, nessuna acquisizione, nessuna somma doppia. Non ho aperto i documenti stampati dei bilanci. Nessuna regola di correzione aggiunta.
15. **Esecuzione dei casi non scritti**: il ribilancio vende e compra all'apertura i soli titoli con una barra quel giorno; le spese si tolgono prima di fissare i pesi; l'ultimo giorno (31/12/2024) il conto si valuta, non si liquida.
    Le tasse SEC e FINRA sono arrotondate al centesimo per eccesso per ogni ordine.
16. **Segnale rimescolato**: 100 giri, seme 273; ogni mese i valori di G si permutano fra le società ammesse; stessi prezzi, stessi costi di V1. «Il criterio 1 passa» = rendimento composto sopra lo SPY e discesa non peggiore.
17. **Seconda probabilità**: esame sulla serie differenza (versione meno SPY) con gli Sharpe delle due differenze e `n_versioni=2`. Accanto, per ogni numero, i giorni efficaci tagliati ai giorni veri.

### Dove sta ogni costo di `stock/README.md`
* Commissione Alpaca 0: nessuna voce.
* Tassa SEC 20,60 $ per milione venduto: su ogni vendita (anche per uscita dalla borsa), arrotondata al centesimo per eccesso, per ogni ordine.
* Tassa FINRA 0,000166 $ per azione venduta, al massimo 8,30 $ per ordine: idem.
* 0,0043 $ per azione per lato (chi usa le aste): su ogni acquisto e vendita, azioni contate al prezzo grezzo del giorno.
* Scarto e slittamento: 0 nelle aste (tutti gli ordini sono in asta d'apertura).
* Vendite allo scoperto, debito oltre il 100%, margine: non ci sono (solo comprati, niente leva).
* Dividendi: punto 13.
* Operazioni volontarie 100 $: non si aderisce a nessuna offerta (le uscite sono al prezzo di borsa).
* Contanti fermi: `contanti_giornalieri` (buoni del Tesoro a 3 mesi).
