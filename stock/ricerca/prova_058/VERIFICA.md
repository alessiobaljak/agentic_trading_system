# Prova 58: verifica delle regole (14 dicembre 2026, PRIMA di calcolare ogni rendimento di strategia)

Letti: `REGOLE.md` (commit 98897e3 dato dal brief; il log di git è bloccato dal controllo dell'area, quindi non l'ho verificato io), `vault.py`,
`prova_001/esame.py`, `prova_018/conto.py`, la prova 34 (segnale e conto), la prova 56 (modello di esame e registro). Prima di questo file ho guardato solo
date, conteggi e i salti dei prezzi (`risultati/controllo_dati.md`), mai rendimenti di strategia. Dati: Yahoo UVXY e SVXY scaricati con `scarica.py`
(una richiesta per serie: 3.332 giorni ciascuno, 4/10/2011-31/12/2024, nessun `Close` vuoto); VIX e VIX3M dai file della prova 34; SPY da `dati/SPY.csv`.

## Controlli dei dati (risposta alla richiesta del brief)
* **Prezzi corretti per frazionamenti e raggruppamenti: sì.** `Close` di UVXY arriva a 5,1e11 (Yahoo ricalcola tutta la storia indietro con ogni
  raggruppamento) e non ha nessun salto di dimensione da raggruppamento: il massimo salto in su è +66,2% (5/2/2018), poi +58,3% (5/8/2024), +57,5% (16/3/2020),
  +50,2%, +49,7%, +43,8%, tutti eventi veri. Un raggruppamento non aggiustato darebbe salti di -75% o +300% e più: non ce ne sono.
  Per SVXY il solo salto oltre il 60% è -83,0% il 6/2/2018. `Adj Close` = `Close` in ogni giorno (nessun dividendo): si usa `Close`.
* **Il 5 febbraio 2018 c'è, com'è stato.** SVXY: 2/2 211,20; 5/2 143,64 (-32,0%); 6/2 24,48 (-83,0%): la perdita di oltre l'80% in un giorno è registrata
  sul 6 febbraio (la chiusura di Yahoo del 5 febbraio non contiene ancora la perdita del dopo-borsa), il 5 febbraio perde il 32%. UVXY: +66,2% il 5/2. Si usano i dati così.
  Il cambio di leva del 28/2/2018 non è un salto nei prezzi: nessun intervento (le regole lo dicono: «il prodotto è quello com'è»).
* Attesi 9-12 marzo 2020: nel dato di marzo 2020 non c'è nessun salto oltre il 60%; il massimo è UVXY +57,5% il 16 marzo (SVXY -19,5% il 16/3): nessun errore, le attese delle regole erano più alte della realtà.
* Calendario: UVXY, SVXY e SPY hanno gli stessi 3.332 giorni dal 4/10/2011; VIX e VIX3M hanno `Close` su tutti. Nessun valore dopo il 31/12/2024.
* Le regole dicono «il VIX ha 83 aperture vuote nel 2016-2024»: nel file `p34_yahoo_VIX.csv` ne trovo 0 (né vuote né a zero). Non incide: si usa solo `Close`.

## Letture scelte (ambiguità chiuse prima di ogni rendimento)
1. **Tempi.** Segnale con le chiusure del giorno t; ordine alla chiusura di t+1; il rendimento del giorno d usa la posizione decisa con il segnale di d-2
   (la stessa convenzione della prova 34). VIX e VIX3M di t sono noti alle 16:15 di t, prima dell'ordine di t+1. Nessun valore dopo t entra nel segnale.
2. **Posizione «tenuta fino al cambio di segnale».** Conto in dollari: al cambio si compra il 25% (SVXY) o il 20% (UVXY) del valore del conto alla chiusura di t+1;
   poi **nessun ribilanciamento** (il peso si muove con il prezzo); in uscita si vende tutto. Costo 0,05% sul valore comprato e 0,05% + tassa SEC (0,00206%) sul valore venduto.
   Passaggio da un prodotto all'altro: vendita intera e acquisto nuovo nello stesso ordine. Il resto in denaro senza interesse.
3. **Stato della tempesta**: acceso se S≥1,00; acceso resta finché S<0,95; **stato iniziale spento il 4/10/2011** (primo giorno comune), e il calcolo parte da lì (non da gennaio 2016),
   così l'isteresi è già in marcia all'inizio dell'esame. Valori S esattamente 0,95 o 1,00: ≥1,00 accende, <0,95 spegne, come scritto.
4. **SPYs(t)**: SPY (`Adj Close`, come la prova 34) sotto la media semplice dei 200 giorni che finisce in t (t compreso), media calcolata sull'intera storia dello SPY.
5. **Variante 4, entrata e uscita**: dentro se tempesta accesa e (già dentro il giorno prima oppure SPYs); fuori quando la tempesta si spegne (S<0,95). Quindi se la tempesta è accesa
   da prima e SPYs diventa vero dopo, si entra in quel momento; se SPYs diventa falso mentre si è dentro, si resta dentro («l'uscita è la stessa»).
6. **VIX3g(t)** = VIX(t)/VIX(t-3)-1 sui giorni di borsa del pannello (tre giorni di borsa); nei primi 3 giorni del 2011 non vale (condizione falsa), prima dell'esame.
7. **Miscele 5 e 6**: a ogni giorno di segnale: se vale la protezione (3 per la 5, 4 per la 6) UVXY 20%, altrimenti se vale la 2 SVXY 25%, altrimenti fuori. Le condizioni non si sovrappongono (la 2 richiede S<0,90, la tempesta è spenta sotto 0,95).
8. **Periodo e esame**: l'esame sul 4 gennaio 2016 - 31 dicembre 2024 (stesso inizio della prova 56); il conto è eseguito dal 2011, le serie sono tagliate al 2016 solo per le misure.
   Sharpe e t robusto con `esame.py`; sconto N = 12 con `conto.sharpe_corretto`; la dispersione V è quella delle 12 (le 6 di questa prova + le 6 della parte A della prova 34 ricalcolate sugli stessi giorni 2016-2024,
   serie `A ...` di `prova_034/risultati/serie_nette.csv.gz`), con `v_simmetrica` come nella prova 56 (fuori dalla dispersione quelle con |t|>3). Il numero senza sconto si scrive accanto.
9. **Anni positivi**: come `esame.py` (rendimento medio giornaliero dell'anno > 0); un anno senza nessuna posizione conta come non positivo (zero non è positivo) e si scrive a parte come «anno senza posizione».
10. **Batte lo SPY**: probabilità ≥ 0,80 **oppure** Sharpe più alto dello SPY (regole), senza il requisito «con parte fuori» della prova 56 (le regole non lo scrivono).
11. **Registro**: `risultati/varianti.csv` (percorso del brief), in sola aggiunta, 6 righe; colonne come la prova 56 con `prob_sconto12`.
12. **Correlazioni**: sulla serie netta giornaliera, con le 6 della parte A della 34, le 2 della 36 e la B3 della 50, sui giorni in comune (≥250).

Nessuna ambiguità cambia l'esito in modo ovvio. Nessuna variante nuova eseguita.
