# Prova 110: il debito di margine dei clienti (FINRA), fuori dalla borsa quando la leva dei risparmiatori si ritira, regole scritte prima del calcolo, 19 dicembre 2026

## Perché
Dato **mai usato** nella ricerca delle azioni (cercato «margin», «margine», «debito», «FINRA» nel registro: la 51 e la 62 usano le vendite allo scoperto FINRA, non il debito di margine). Fonte del dato: FINRA, «Margin Statistics» (mensile dal gennaio 1997: debito dei clienti nei conti con margine e saldi liberi in contanti), `https://www.finra.org/sites/default/files/2021-03/margin-statistics.xlsx`, risponde da questa macchina (controllato il 19 dicembre: 359 mesi, 1997-01 / 2026-11).
Fonti dell'idea: Hardouvelis e Peristiani, «Margin requirements, speculative trading, and stock price fluctuations: the case of Japan», *QJE* 1992; Jylhä, «Margin requirements and the security market line», *Journal of Finance* 2011; Adrian, Etula e Muir, «Financial intermediaries and the cross-section of asset returns», *Journal of Finance* 2014 (la leva degli intermediari come rischio; a memoria, da ricontrollare). Video (commenti non test: Lance Roberts e Michael Lebowitz «Margin Debt Myths Investors Should Ignore»/«7-6-26», https://www.youtube.com/watch?v=qz2YPAd-qPI; altri video sul debito di margine record, tutti senza regole precise: **i video non danno regole, quelle di sotto sono nostre**).
Chi paga: chi compra a debito è costretto a vendere quando i prezzi scendono (richieste di integrare il margine): la vendita forzata si autoalimenta; il debito che cala dal massimo segnala il ritiro della leva e può precedere altre discese. Contro: il debito segue il prezzo (è lui stesso funzione dei prezzi): per questo la prova lo confronta con la semplice tendenza del prezzo.
**Guadagna anche quando lo SPY scende?** Sta in contanti nei periodi di ritiro della leva: l'obiettivo è evitare le discese lunghe (come 2000-2002, 2007-2009, 2022); nel 2016-2024 ce ne sono poche (2018, 2020, 2022): campione piccolo, dichiarato.
Stima nostra, non misura: 1-3 punti l'anno meno discesa se il segnale anticipa; probabilità 0,05; **guadagno atteso circa 0,1**. Entra in coda per il dato nuovo, non per il guadagno.

## Dati e data di uscita (niente sguardo nel futuro)
Debito D_M (colonna «Debit Balances in Customers' Securities Margin Accounts») e saldi liberi in contanti F_M («Free Credit Balances», le due colonne sommate, dove esistono) del mese M. FINRA pubblica il mese M a metà-fine del mese M+1 e il file ha solo il mese (nessuna data di uscita storica, e i valori possono essere rivisti: **il file è la versione di oggi, limite dichiarato**). Regola prudente: il valore del mese M si usa **dal primo giorno di borsa dopo la fine del mese M+1** (ritardo pieno di un mese in più). SPY: `dati/SPY.csv` (Yahoo, dal 1993, AdjClose); contanti: `contanti_giornalieri` (tasso a 3 mesi); nessun dato dal 2 gennaio 2025 (`vault.taglia`).

## Segnali (solo dati fino al mese usabile)
G12 = D_M / D_{M−12} − 1. DD = D_M / massimo(D degli ultimi 12 mesi, compreso M) − 1. R = D_M / F_M, con z di R = (R − media dei 60 mesi prima) / scarto dei 60 mesi prima. Il segnale si calcola a fine di ogni mese di borsa con l'ultimo valore usabile; ordine **all'apertura del primo giorno di borsa del mese dopo** (quota 100% SPY o 100% contanti).

## Varianti (7, tutte e sole queste)
1. Fuori (contanti) se DD ≤ −10%; dentro altrimenti.
2. Fuori se DD ≤ −5%.
3. Fuori se G12 < 0.
4. Fuori se G12 > +40% (leva da euforia: direzione dichiarata contraria a 1-3).
5. Fuori se z di R > +1 (debito alto rispetto ai contanti liberi).
6. Fuori se G12 < 0 oppure G12 > +40% (solo la zona sana).
7. **Controllo a caso**: come la 1 con la sequenza dei mesi fuori sfasata (1.000 sfasamenti di almeno 12 mesi, seme 110).
Accanto, senza giudicare: **SPY sopra la sua media a 10 mesi** (stessi tempi, regola della prova 28 B) per vedere se il debito aggiunge qualcosa alla semplice tendenza; correlazione dello stato fuori con quello della tendenza; SPY sempre tenuto; lo stesso calcolo della V1-V6 su **1998-2015** come seconda storia (contanti dal 2006; prima del 2006 contanti a zero, dichiarato), solo riportata; mesi fuori per anno; anni 2018, 2020, 2022.

## Costi
Commissione 0,05% a mercato (0,02% a limite) per gamba; scarto 0,01% su SPY; solo quando lo stato cambia.

## Esame
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; giudizio 2016-2024; t robusto da 3; probabilità non fortuna con sconto (N = 7; accanto N = 7 + vicine 75, 82 e 28, e N = tutte) almeno 0,80; ogni anno positivo; batte lo SPY tenuto con probabilità almeno 0,80. Promozione: Sharpe oltre i contanti più alto dello SPY (0,73) nel 2016-2024 e nel 2025-2026 (0,46), rendimento positivo in entrambi; il 2025-2026 si apre una volta sola per chi passa (`stock/ricerca/vault.py`).
**Non passa** se: meno di 6 cambi di stato in 2016-2024 per la variante migliore (non misurabile come segnale); un anno non positivo; t robusto sotto 3; la migliore sta sotto il 95° percentile del controllo; **la migliore non batte lo Sharpe della semplice tendenza a 10 mesi accanto** (il debito non aggiunge); nella seconda storia 1998-2015 la V1 non evita nessuna delle due discese del 2000-2002 e 2007-2009 (almeno metà della perdita dello SPY).

## Cosa si consegna
`scarica.py` (file FINRA, con copia in `dati/p110_finra_margine.csv`), `prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (7 righe), test: il valore del mese M non entra prima del primo giorno di borsa dopo la fine di M+1; nessun dato dal 2025; seme 110; la V4 è il contrario dei segni di 1-3; z usa solo i 60 mesi prima.
