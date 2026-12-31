# Prova 292: ambiguità chiuse prima di ogni rendimento

Ora: 31/12/2026, 10:52 UTC (nessun rendimento calcolato a quest'ora).

## Letture scelte
1. «Da 3 giorni prima a 2 giorni dopo il primo giorno»: **giorni di borsa** (sedute), sulla data di deposito del 424B4. Cambiata alle 12:15 UTC del 31/12, sempre prima di ogni rendimento: avevo scritto «di calendario», ma così uscivano le quotazioni del venerdì col prospetto depositato il lunedì (Uber, Chewy), che sono quotazioni vere (la SEC concede 2 giorni lavorativi).
2. «La stessa società»: il 424B4 è di chi ha quel simbolo (legame di `serie_complete.py`), oppure il prospetto scrive quel simbolo, oppure il nome della SEC e quello di Alpaca coincidono.
3. «Prima non ha mai depositato un 10-K o un 10-Q»: tutta la storia dei depositi della società, data di deposito prima del giorno 1.
4. «Estera»: ha depositato 20-F, F-1 o 40-F (o le correzioni) entro 2 giorni dopo il giorno 1.
5. «Veicolo, fondo, trust»: nome con «Acquisition», codice 6770, 6221, 6722, 6726, 6792, moduli N-2; «Trust» nel nome, salvo i fondi immobiliari (codice 6798) che sono società con azioni ordinarie.
6. «Azioni ordinarie»: fuori le quote di società in accomandita («common units») e le ricevute estere («American depositary»).
7. Prezzo almeno 5 $: chiusura non corretta del giorno 1. Scambi del giorno 1: colonna `dollari` delle barre.
8. Azioni in circolazione: la nota in fondo alle regole. Somma delle classi ordinarie nella frase «outstanding after this offering» (si legge il prospetto, non il frontespizio; il frontespizio serve solo a segnalare numeri da rileggere a mano nel prospetto, mai a scegliere).
9. Giorno 5: quinta seduta di mercato contando il giorno 1 (calendario di SPY). Senza barra: prima chiusura successiva; se non ce ne sono più, ultima chiusura. Senza barra al giorno 2: l'operazione non si apre e si conta.
10. Aste: `stock/README.md` chiede le aste per chi le usa; le uscite (e l'entrata di V2) usano l'asta di chiusura ufficiale di Alpaca, riportata al prezzo corretto col rapporto corretto/grezzo della barra; dove manca si usa la barra e si conta.
11. Quote: il 15% è del valore del conto alla chiusura precedente (V2: stesso); le posizioni aperte si contano al loro valore; nell'asta di chiusura quelle in uscita lo stesso giorno contano ancora come aperte (scelta prudente).
12. Quote intere arrotondate per difetto, sul prezzo grezzo; IWM per l'importo davvero comprato della matricola, arrotondato per difetto.
13. Segnale rimescolato: il mucchio è di tutte le quotazioni vere dello stesso anno che rispettano tutte le condizioni tranne il miliardo (quindi con prezzo, scambi e azioni note).
14. Serie che cominciano il 4/1/2016: sono quelle già quotate prima (in quel primo giorno di borsa dei dati non si distinguono): fuori.

## Dove sta ogni costo (`conto.py`)
- Entrata V1 e V3 all'apertura: 0,20% di scarto più 0,0043 $ per azione.
- Aste di chiusura (uscite, entrata V2): scarto 0, 0,0043 $ per azione per lato, anche per IWM.
- IWM all'apertura (fuori dall'asta di chiusura): 0,02% più 0,0043 $ per azione.
- Tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (tetto 8,30) su ogni vendita (uscita delle matricole, apertura del corto).
- Prestito di IWM 3% l'anno sui giorni di calendario (su 360); dividendi: prezzi corretti (chi è venduto li paga).
- Debito oltre il 100% di lunghi: 6,75% l'anno su 360, sui lunghi oltre il conto, senza compensare col ricavato del corto.
- Contanti (conto meno lunghi): interessi di `contanti.py`.
- Margine: ogni giorno conto almeno 25% dei lunghi più 30% del corto, altrimenti chiusura forzata (si conta).
- Commissione di Alpaca 0; adesione a operazioni volontarie: non ce ne sono (posizioni di 4 giorni).

## Aggiunte del 31/12, 13:45 UTC (ancora prima di ogni rendimento)
15. Asta di chiusura: si usa se dista al massimo il 5% dalla chiusura grezza della barra (IWM 1%), altrimenti la barra; si conta.
16. Quotazioni dirette senza la frase «after this offering» (Coinbase, Palantir, Roblox e simili): numero non trovato, quindi fuori, come dice la nota delle regole.
17. Numeri di azioni letti male dal programma: riletti a mano nello stesso documento del giorno (`azioni_a_mano.csv`, 17 casi), scelti confrontando col frontespizio e guardando i non trovati.
