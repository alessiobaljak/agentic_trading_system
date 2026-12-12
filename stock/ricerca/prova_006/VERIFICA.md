# Prova 6: verifica delle regole (scritta PRIMA del calcolo, 12 dicembre 2026)

Le regole (`REGOLE.md`, con la «Correzione prima del calcolo») sono salvate e senza modifiche in sospeso (`git status` pulito). Non ho potuto
leggere `git log` (bloccato dall'area «stock» ripartita da zero): la verifica è fatta con lo stato pulito. Nessuna ambiguità sotto cambia in
modo evidente l'esito; dove la scelta può pesare, ho preso la più prudente e lo scrivo.

1. **Apertura aggiustata**: le regole dicono apertura × (chiusura aggiustata / chiusura). I dati di `giornalieri_universo(500)` hanno già Open e
   Close aggiustati da Alpaca («all»): si usa l'apertura così com'è, senza il fattore. (Come detto nel brief.)
2. **Finestra del segnale**: notti dei giorni t−W ... t−1 (la notte del giorno t−1 = apertura(t−1)/chiusura(t−2) è già nota alla chiusura di
   t−1). Nessuna notte del giorno t entra nel segnale.
3. **Notte e giorni mancanti**: la notte del giorno d è apertura(d)/chiusura(d−1 di borsa) − 1, dove «giorno di borsa» è la data di SPY. Se il titolo
   manca in d o nel giorno prima, la notte è mancante.
4. **Notti mancanti nella finestra**: servono almeno il 90% delle W notti valide (scelta mia, prudente) e almeno 60 giorni di storia del titolo
   (dal primo dato dell'archivio, 4 gennaio 2016). Per W=252 la serie quindi parte nel 2017.
5. **Universo del giorno**: il mese del giorno del segnale (t−1) decide le 500 azioni; poi la chiusura del giorno t−1 deve essere ≥ 5 $. Limite:
   la chiusura è quella aggiustata di Alpaca (può essere più bassa dell'originale per frazionamenti successivi: toglie qualche titolo in più;
   prudente). Il filtro mensile già fatto dal caricatore resta com'è.
6. **Condizione per scambiare**: il titolo deve avere la barra del giorno t−1 (per entrare alla chiusura). Servono almeno 100 titoli
   eleggibili: se meno, il giorno è saltato (rendimento 0, nessun costo, segnalato).
7. **Uscite dalla borsa durante la posizione / barra del giorno t assente**: l'uscita avviene all'ultima chiusura disponibile = la chiusura di
   t−1 (notte = 0 per quel titolo), il costo di uscita si paga comunque. Vale anche per i buchi dei dati (non distinguibili senza guardare il
   futuro). Prudente sul fatto che non si inventa un guadagno; però una vera uscita con perdita grande è sottostimata: si conta quante volte.
8. **Pesi**: 0,5/50 = 0,01 per titolo su 50 lunghi e 50 corti; esposizione lorda 1 sul capitale; i corti sono −0,01.
9. **Costo per titolo**: 2 lati (entrata e uscita) × peso 0,01 × tasso del titolo; tassi con le aste: 0,01% (prime 100 per valore scambiato) e 0,025%
   (altre). Costi pieni: 0,02% e 0,05%. Il valore scambiato = chiusura × volume del giorno, mediana sui 60 giorni fino a t−1 (almeno 30 valori),
   fra i titoli eleggibili del giorno; prime 100 = rapporto 0,02%. Tassa SEC: 0,00206% × valore venduto = lunghi in uscita (peso 0,5) + corti in
   entrata (peso 0,5) = 1,0 del capitale al giorno. Prestito: 3%/365 × giorni di calendario fra la chiusura di t−1 e l'apertura di t × peso corto
   totale 0,5.
   Tutto tolto dal rendimento del giorno t. Il risultato «con costi» del verdetto è quello a metà costi (come scritto); quello a costi pieni accanto.
10. **Confronto con lo SPY**: SPY comprato e tenuto sugli stessi giorni = rendimento chiusura-chiusura del giorno t (barre di Alpaca, aggiustate).
    Beta e alfa: regressione del rendimento netto del giorno t sul rendimento chiusura-chiusura di SPY del giorno t (la lettera delle regole);
    accanto la stessa regressione sulla notte di SPY (apertura(t)/chiusura(t−1)), che è l'allineamento temporale giusto. La condizione del beta
    è soddisfatta solo se **entrambi** sono tra −0,3 e +0,3 (prudente). T dell'alfa con ritardi di 20 giorni (errori robusti).
11. **«Tutte le famiglie nel registro (10)»**: non si può rifare V della dispersione con una famiglia sola; accanto (non ufficiale) calcolo la
    soglia di Bailey e López de Prado con N=10 e V = varianza degli Sharpe giornalieri delle 3 varianti. Etichettata «non ufficiale».
12. **Anni positivi**: la media per 252 come in `esame.py` (anni parziali compresi, 2016 incluso dall'inizio della serie).
13. **Periodi diversi per variante**: ogni variante parte quando ha il suo segnale (W=21 e 63: da circa aprile 2016; W=252: 2017); lo SPY di
    confronto è sugli stessi giorni. Le tre varianti non sono confrontabili alla pari sul primo anno: scritto.
14. **Tassa FINRA** trascurata (come scritto). **Dividendi**: già nei prezzi aggiustati.
15. **Parità**: ordine alfabetico del simbolo; segnale NaN escluso.
16. **Salti oltre il 40% in un giorno** (e notti oltre il 40%): si contano e si scrivono, non si tolgono.

Esito: nessuna scelta sopra, da sola, cambia in modo plausibile il passaggio o la bocciatura: nessuna fermata.
