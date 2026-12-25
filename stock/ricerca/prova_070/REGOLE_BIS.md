# Prova 70 bis: gli accordi per contanti che pagano più del debito, accanto allo SPY
Regole scritte il 25/12/2026 dalla sessione, prima di ogni rendimento. Le prove 70 e 77 erano «non misurabili» (simbolo trovato per il 41-44% degli eventi, soglia 60%): **nessun rendimento è mai stato calcolato** su questo elenco. La 66 (stessa idea, 70 accordi) sì: +2,4% per accordo in circa 79 giorni.

## Cosa cambia
1. **Il simbolo** viene dai moduli 3/4/5 degli amministratori (`prova_151/dati/form345`, campo del simbolo scritto da loro in quel momento): misurato oggi, solo conteggi, 89,6% dei 2.260 eventi (86-95% in ogni anno).
2. **Il prezzo dell'offerta** si legge dal testo del modulo: www.sec.gov ora risponde. Prima si indovinava dal titolo «inchiodato».
3. Si comprano solo gli accordi il cui guadagno atteso supera il costo del debito, e si mettono **accanto** allo SPY.

## Perché può rendere
Chi vende dopo l'annuncio non vuole aspettare né rischiare che l'accordo salti (Mitchell e Pulvino 2001, *Journal of Finance* 56; Baker e Savasoglu 2002, *Journal of Financial Economics* 64). Contro: Jetley e Ji 2010 (*Financial Analysts Journal* 66): lo scarto si è ridotto; a marzo 2020 gli accordi scendono con la borsa; con il debito al 6,75% resta poco.

## Eventi (come la 70, invariati)
Primo `SC14D9C`, `SC 14D9`, `PREM14A` o `DEFM14A` della società fra 1/1/2016 e 31/12/2023, senza un altro evento nei 180 giorni di borsa prima. Giorno `D` = seduta del deposito (dalle 16:00 di New York in poi: la seduta dopo). Elenco già pronto: `dati/p70_sec/eventi_simboli.csv` (2.260 righe; si ignora la sua colonna `simbolo`).
**Simbolo**: quello dell'ultimo modulo 3/4/5 con quel codice società depositato prima di `D`, non più vecchio di 540 giorni (`moduli()` in `prova_184/scarica.py`).
**Prezzi**: barre giornaliere Alpaca `raw` e `all` fino al 31/12/2024, scaricate dove mancano. Controlli (a)-(e) sui simboli riusati e sui frazionamenti: quelli della 70, invariati (codice in `prova_070/prova.py`, da riusare senza modificarlo).
**Copertura**: se gli eventi con simbolo e prezzi validi sono meno del 60% dei 2.260, ci si ferma: «non misurabile».

## Il prezzo dell'offerta
Si scarica il documento principale del modulo dell'evento (al massimo 5 richieste al secondo, «ricerca-azioni contatto@example.com»; si salva solo il testo estratto, non la pagina). Nei primi 60.000 caratteri di testo si cercano gli importi scritti come `$N` o `$N.NN` seguiti entro 120 caratteri da «per share» o preceduti entro 120 caratteri da «per share», con «cash» entro 200 caratteri. Vale l'importo **più frequente** (a parità, il primo) fra quelli compresi fra 0,90 e 1,60 volte la chiusura non aggiustata di `D`. Nessun importo: evento escluso e contato.
**Accordi con azioni**: escluso se nel testo cercato «exchange ratio» compare 3 volte o più. Contati.
Controllo prima dei rendimenti: 30 documenti a caso riletti a mano (importo giusto sì o no); sotto 25 su 30 ci si ferma e lo si scrive.

## Decisione
Alla chiusura di `D+1`: `scarto` = offerta / chiusura non aggiustata di `D+1` - 1. Giorni attesi fissi, scritti ora: 30 sedute per `SC14D9C` e `SC 14D9`, 60 per `DEFM14A`, 100 per `PREM14A`. `annuo` = scarto x 252 / giorni attesi.
Filtri noti a `D+1`: chiusura almeno 3 $; valore scambiato mediano delle 20 sedute fino a `D+1` almeno 1 milione di $.
**Ordine all'apertura di `D+2`.** Uscita: ultimo giorno con prezzo se il titolo esce dalla borsa (incasso, nessuna spesa), altrimenti chiusura della 180ª seduta dopo l'ingresso. Nessuno stop.

## Il conto
Quota base dello SPY ferma, riportata alla quota ogni primo giorno di borsa del mese. Accordi: ognuno pesa `min(5%, L/n)` del conto all'ingresso di ogni nuovo accordo, con `n` accordi aperti e `L` la quota massima agli accordi; **nessun numero massimo di accordi** (difetto della 70, dove il capitale non si divideva mai). Fra due eventi i pesi scorrono con i prezzi.
Debito sulla parte oltre il 100%: 6,75% l'anno su 360 giorni, giorni di calendario. Contanti fermi a `DTB3`. Spese: 0,07% per lato sugli accordi (accanto 0,15%), 0,01% sullo SPY.

## Versioni: 4
* **V0 fissata**: SPY 80% + accordi con `annuo` oltre 10%, `L` = 80%.
* V1: come V0 senza la soglia (tutti gli accordi con scarto positivo).
* V2: come V0 con soglia 20%.
* V3: solo accordi della V0, `L` = 100%, senza SPY e senza debito: dice quanto rende la fonte da sola.

## Esame e lettura, scritti prima
Sviluppo 4/1/2016 - 31/12/2024. Si riporta l'esame intero con `esame(x, confronto=SPY, contanti=contanti, sharpe_versioni=[le quattro], n_versioni=10)` (le 4 di qui più le 6 della 66; `prova_001/esame.py`).
La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa peggiore non superiore;
2. la parte accordi, al netto di spese e debito, è positiva in almeno 6 anni su 9 e resta positiva senza il 2020 e senza il 2021;
3. t robusto della differenza giornaliera V0 meno SPY almeno 2;
4. probabilità di battere lo SPY, con lo sconto, almeno 0,80.
V1, V2 e V3 si riportano e non sostituiscono la V0.
**Rimescolati**: lo `scarto` si rimescola fra gli eventi dello stesso anno e dello stesso tipo di modulo, 20 volte; si conta quante volte passano le condizioni 1-4 e dove sta la V0 vera. Vale solo se passano al massimo 1 volta su 20. Si eseguono solo se la V0 passa 1-4.

## Da riportare comunque
Eventi trovati, con simbolo, con prezzi, con offerta letta, comprati, per anno; accordi aperti in media; guadagno medio e giorni medi per accordo; accordi con perdita oltre il 15%; discesa a febbraio-aprile 2020; a che tasso di debito la V0 pareggia lo SPY; correlazione della parte accordi con lo SPY.

## Periodo chiuso
Una volta sola, dopo il PASS scritto di backtest-auditor, per la V0 senza cambiamenti; eventi dal 1/7/2024 in poi, moduli 3/4/5 e depositi estesi allora. Il 2025-2026 della 66 è già stato letto il 17/12: per questa famiglia non è un periodo pulito.

## Stima
+2 punti l'anno sopra lo SPY, probabilità 0,12. È una stima, non una misura. Può fallire perché gli scarti larghi sono larghi per una ragione (accordi che saltano) e perché nel 2020 tutto scende insieme.
