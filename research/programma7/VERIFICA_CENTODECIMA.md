# Verifica della prova 172 (GH) — 4 dicembre 2026 (strategy-researcher, modalità verifica)

Regole: `research/programma7/CENTODECIMA.md`, committate (81aad90, poi unite nel 295ad53 senza differenze). Nessun segnale, rendimento o Sharpe calcolato.
Script di controllo (solo conteggi di dati e date): `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/ver.py` e `ver2.py`.

## Esito: eseguibile SÌ, dopo aver chiuso le scelte qui sotto (nessuna blocca; la 2 e la 8 vanno decise prima del calcolo)

## 1. Volume in dollari (volume × chiusura)
Altre fonti nei dati: solo il volume di Binance (non confrontabile, altra borsa) e il volume in monete di Hyperliquid. Confronto con volume × media di apertura, massimo, minimo, chiusura: rapporto mediano 0,998 (5%-95%: 0,955-1,043). Universo del lunedì (100 più scambiate, sopra 1 milione) con le due definizioni: sovrapposizione media 99,5% (minimo 96,8%), in media 0,3 monete diverse a settimana.
Proposta: volume × chiusura, come scritto. Lo scarto è trascurabile.

## 2. Storia (200 giorni) e monete valide (universo: 213 abbinate, soglia 1 milione, volume della sera prima sopra zero)
* Con 200 giorni: prima 20 valide il 18 nov 2023, **prime 40 il 27 dic 2023**. Ma poi **scende sotto 40 per 84 giorni del 2024** (ultimo il 28 set 2024); 14 lunedì su 144 sotto 40 (minimo 35). Mai sotto 20.
* Con 100 giorni: 20 valide dal 15 nov 2023, 40 dal 21 dic 2023; sotto 40 solo 2 giorni (ultimo 6 feb 2024); 1 lunedì su 144 sotto 40.
* Il periodo parte il 1° gen 2024, cioè **non dopo marzo 2024**: la condizione della regola non scatta. Non si cambia 200 in 100.
* Le 100 monete **non si raggiungono mai**: massimo 78 valide (200 giorni) o 83 (100 giorni), mediana 50 (54). Il taglio a 100 non conta; conta solo il milione (senza soglia la mediana sarebbe 129). Banda 20% = circa 10 monete per lato.
* Giorni dell'esame: 1.008 (da 1° gen 2024 al 4 ott 2026), sopra la soglia di arresto di 250.
Proposta: tenere 200 giorni. Ambiguità: la regola dice «almeno 20 valide» e «il primo giorno con 40», ma non cosa fare quando dopo la partenza si scende a 20-39. Chiusura proposta: si opera come scritto (soglia 20, quindi i giorni 20-39 si operano), si riportano nel rapporto i 84 giorni (14 lunedì) con 20-39 valide e si dà un controllo descrittivo senza di essi. Alternativa da scegliere prima: fermarsi sotto 40 (come «primo giorno»). La sessione principale decide.

## 3. Monete mancanti e scarico
* Nel file degli abbinati: nomi su Hyperliquid 235, abbinati 213, **senza abbinato 22** (HPOS, RLB, UNIBOT, OX, FRIEND, SHIA, CANTO, REQ, NFTI, PANDORA, MNT, BLAST, kDOGS, kNEIRO, PURR, JELLY, PAXG, LAUNCHCOIN, YZY, APEX, CASHCAT, XTEN). **HYPE è già fra le 213**: l'esempio della regola è sbagliato. Se esistono ritirati già tolti dalla lista `meta`, non si possono scaricare e non si sanno contare (limite da scrivere).
* Lo script di 163 (`centounesima_dati.py`) non li scarica: `fase_hl` e `abbina` lavorano solo sugli abbinati. Serve uno script nuovo (come scritto nella sezione 8), con gli stessi invii (`fundingHistory` a pagine di 500 ore, `candleSnapshot` 1d), senza candele orarie e senza Binance.
* Tempo: a 1,8 s a richiesta, circa 60 pagine di funding al massimo per moneta (circa 2-2,5 minuti) + 1 candela: **22 monete ≈ 30-50 minuti**, non 6 ore (le 6 ore sono per tutte e 213). Non lanciato.
* Se non si scaricano: prova sulle 213, con limite scritto (mancano PURR, PAXG, LAUNCHCOIN, YZY e altre solo di Hyperliquid, più probabilmente poco scambiate). Con la soglia di 1 milione e il tetto di 100 non raggiunto, l'effetto è di poche monete per giorno.
* Tempo di calcolo atteso: leggero (giorni × monete: circa 1.200 × 235; il cuore di G1 ha già un conto giornaliero); la lettura dei file e il conto stanno sotto i 5 minuti.

## 4. Fine dello storico
* Funding: tutti i file completi (213/213), ultimo pagamento il 1° nov 2026 00:00 per tutte, vive e ritirate. Ma per **tutte le 41 ritirate il funding continua dopo l'ultima candela con valore esattamente zero** (in media circa 10.100 ore dopo). Non è un dato vero: non crea guadagno, ma «ora senza pagamento vale zero» e queste righe valgono zero uguale; nessun effetto, solo da sapere.
* Candele giornaliere: le vive arrivano al 21 nov 2026 (scaricate dopo il 1° nov; il caricatore taglia al 31 ott), nessun buco dentro le serie. Le **41 ritirate** (non 31 come scritto in 7.3) hanno l'ultima candela fra il 15 mar 2024 (STRAX) e il 26 ago 2026, quindi la candela dell'ultimo giorno **c'è**. Nessuna senza candele né funding.
* 9% delle candele ha volume zero (17.697 su 188.243): sono tolte dal filtro «volume della sera prima sopra zero».

## 5. Spese e scarto
Applicabili: `terza.conto(W, R, F, costo)` prende un vettore di costi; basta costruirlo come 0,00045 + scarto invece di `seconda.costi_moneta` (che ha il 0,05% fisso e non si cambia). Il dizionario degli scarti (`motore5.scarto`) usa i simboli di Binance: per le 213 si usa il simbolo abbinato (BTCUSDT, ETHUSDT, SOLUSDT = 0,01%; le altre 0,02%); per le 22 mancanti non c'è simbolo: tutte 0,02% (BTC, ETH e SOL sono fra le abbinate). Chiusura proposta come scritto. Nota: «le 30 col volume più alto» del controllo severo non è definito: proposta, le prime 30 per mediana dei 30 giorni dell'universo del lunedì.
Il motore di G1 (`terza.universo_lunedi`) usa 2 milioni e 200 giorni scritti nel codice (`seconda.VOLUME_MIN`): per 1 milione serve una copia dello stesso calcolo nel file della prova (non si tocca `seconda`). Lo si dice nel rapporto.

## 6. Variante B: stesse settimane?
Serie di G1 (`settimane_G1.csv.gz`, colonna `netto`, settimane indicate col numero del giorno del lunedì): dal 1° gen 2024 (19723) al 28 set 2026 (20724) **144 settimane, tutte di fila, senza buchi**. L'esame di A ha lo stesso intervallo (la regola dice «circa 143»: sono 144). A ha dati su tutti i lunedì (mai sotto 20 monete): nessuna settimana senza dati attesa. Proposta se capitasse: una settimana senza posizione di A vale 0 (capitale fermo), non si toglie dalla serie di B.
**Ambiguità reale: il costo di 1 USDT.** Se è pagato ogni lunedì su 1.000 USDT sono 0,1% a settimana (circa 5% l'anno, 14% su 144 settimane): non è trascurabile come scritto. Proposta: calcolare B con il costo ogni lunedì (lettura letterale, valore principale) e, accanto, B senza costo; il giudizio «migliora la strada» si dà sul principale. Da decidere.

## 7. Altre ambiguità e chiusure proposte
* **Prima ora**: il regolamento delle 00:00 sta nella tenuta del giorno prima (minuto − 1): uguale a Binance; l'orario dei pagamenti di Hyperliquid ha 0-30 millisecondi di scarto, cancellati dal minuto. Funding orario sommato: è già l'importo di un'ora; nessun fattore. Nessuna ambiguità.
* **Banda e primo giorno**: la banda si ricorda da un giorno all'altro; sotto 20 monete valide si azzera (come `pesi_banda`). Il «primo giorno di decisione» è il 27 dic 2023 (200 giorni): il giorno si scrive prima dei risultati, come chiesto.
* **Moneta ritirata**: la regola dice «chiusura all'ultimo prezzo disponibile». Con la riga `R = apertura(D+1)/apertura(D) − 1` l'ultimo giorno non ha apertura: nei motori di G1 diventa 0 e la perdita sparisce. Proposta: nell'ultimo giorno si usa la chiusura al posto dell'apertura del giorno dopo e il peso si azzera il giorno seguente (spese pagate). Da fissare nel codice.
* **Un'apertura del giorno senza candela** (nessun buco nelle serie): la moneta resta fuori dall'universo.
* **Storia di 200 giorni**: contati come candele esistenti dalla prima (anche a volume zero); la prima candela di molte monete è del 28 mar 2023 (prima dell'inizio del funding del 13 mag 2023): non conta, ma il filtro parte da lì. Proposta: come scritto.
* **Asticella**: `asticella.esame` vuole serie settimanali con indice lunedì e `settimane_G1` ha già il formato; per A e B bisogna scrivere le stesse colonne (nome e formato in `risultati_<nome>/`). Nessuna ambiguità.
* **Correzioni al testo delle regole (non blocca)**: le ritirate sono 41 e non 31; HYPE è già abbinata; lo scarico delle mancanti costa circa 30-50 minuti e non 6 ore; le settimane sono 144.

## Tempi
Scarico delle 22 mancanti: 30-50 minuti (non lanciato). Calcolo di A e B: sotto i 5 minuti.
