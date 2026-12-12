# Prova 18: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Ambiguità trovate e come le chiudo (sempre la scelta più prudente, o la lettura alla lettera quando non c'è una scelta più prudente).

**Problema principale (riportato alla sessione principale)**
1. **I segnali scritti sono 37, non 43.** Contati famiglia per famiglia: rimbalzo 5, tendenza 4, notte e giorno 12 (3 forme × 4 finestre), volatilità 2,
   lotteria 2, asimmetria 2, volume insolito 2, salto 2, distanza dal massimo 2, stagione 2, beta 1, combinazione 1 = **37 segnali = 111 varianti**
   (non 129). Non invento i 6 segnali che mancano. Chiusura: eseguo le 111 varianti scritte; per lo sconto del conto delle prove tengo **N = 129**
   (il numero scritto nelle regole, più severo di 111); accanto, non ufficiale, scrivo il conto con N = 111. Se i 6 segnali mancanti esistono, vanno
   scritti e sono una prova nuova (la griglia non si allarga). Non cambia il giudizio sulle 111 varianti eseguite.

**Segnali**
2. **Tendenza (K, S)**: «somma di r da t−K a t−S» alla lettera, estremi compresi: K−S+1 termini (22 per (21,0); 232 per (252,21)).
3. **Finestre**: tutte rigide (servono tutti i K valori; un buco dentro la finestra rende il segnale non disponibile per quel titolo). I buchi interni
   nei dati sono 55 su 2,8 milioni di giorni-titolo: non contano.
4. **Volume insolito**: V(t) diviso la media di V sui 63 giorni **precedenti** (da t−63 a t−1, senza t); nella seconda forma il numeratore è la media di V
   sugli ultimi 5 giorni (da t−4 a t), il denominatore resta quello dei 63 giorni precedenti a t. Segno: +1 se r(t) > 0, altrimenti −1 (r = 0 è negativo).
   Se la media è 0 (giorni senza scambi) il segnale non c'è.
5. **Stagione, a quale mese e giorno si riferisce**: alla lettera, lo stesso mese di calendario e lo stesso giorno della settimana **del giorno t**
   (non del giorno che si guadagna). Mese: media di r su tutti i giorni dello stesso mese di calendario degli anni prima (solo mesi finiti), serve
   almeno 2 anni con almeno 10 giorni validi in quel mese. Giorno della settimana: media di r sulle ultime 52 occorrenze dello stesso giorno della
   settimana (t compreso), almeno 40 valide. La lettura «del giorno guadagnato» (t+1) è una variante non prevista, la propongo e non la eseguo.
6. **Distanza dal massimo**: massimo delle chiusure su K giorni compreso t (il segnale vale 1 al massimo).
7. **Beta**: regressione dei r del titolo su quelli dello SPY (da `barre_alpaca`, stesse date), ultimi 252 giorni, finestra rigida; segnale = −beta.
8. **Combinazione**: media dei tre rango percentuale (0-1, fra i soli titoli ammessi del giorno); serve che i tre segnali ci siano tutti.
9. **Classifica**: i titoli ammessi con segnale e chiusura valida; k = parte intera del 10% degli ammessi (almeno 1); comprati i k più alti, venduti i k più
   bassi; parità spezzate con un ordine casuale a seme fisso (18). Si opera solo se gli ammessi sono almeno 50.
10. **Ammessi**: nell'universo del mese di t (`universo_mensile(500)`) e almeno 63 chiusure valide prima di t. Per entrare serve anche la chiusura di t.

**Come si opera**
11. **Portafogli sovrapposti**: ogni giorno entra 1/H del capitale (metà in lungo, metà in corto, ogni lato pesi uguali sul proprio lato); ogni parte
    resta H giorni e non si ribilancia (stesse azioni, quote fisse). Capitale di riferimento = 1 e rendimento giornaliero aritmetico (non si
    reinveste dentro la serie).
12. **Costi «sul valore cambiato»**: lo scambio di un titolo in un giorno è la differenza fra la posizione di oggi e quella di ieri (le parti che
    escono e quelle che entrano sullo stesso titolo si compensano: è il valore che cambia davvero). Più severo sarebbe non compensare; dichiaro la
    compensazione perché le regole dicono «sul valore cambiato». Aliquota: 0,02% per lato se il titolo è fra i primi 100 per dollari scambiati nel
    mese prima di quello del giorno (la classifica già usata per l'universo, nota in anticipo); 0,05% per gli altri (compresi i titoli usciti
    dall'universo). Tassa SEC 0,00206% sul valore venduto (anche per aprire un corto). Prestito: 3% l'anno sul valore di mercato dei corti di ieri,
    per i giorni di calendario passati / 365.
13. **Uscite dalla borsa**: se manca la chiusura di un giorno si tiene l'ultima chiusura disponibile (rendimento zero da lì in poi); la parte esce
    alla scadenza a quel prezzo con i costi del giorno. Non c'è modo di sapere se l'ultimo prezzo è quello vero di una fusione o di un fallimento: limite.
14. **Periodo di ogni variante**: parte dal primo giorno di formazione con segnale (almeno 50 ammessi) più H giorni (portafoglio pieno) e finisce il 31
    dicembre 2024. Le varianti con finestre lunghe o con la stagione partono più tardi (la stagione dal 2018): il numero dei giorni è nella tabella.
    Accanto conto quante candidate resterebbero sul periodo comune 2018-2024 (solo informativo, non decide).
15. **Entrata alla chiusura di t con segnale di t**: come dicono le regole (limite dichiarato: i prezzi delle 15:50 non si usano).

**Esame**
16. **`esame.py` non modificato**: serie giornaliera netta della variante contro lo SPY tenuto sugli stessi giorni (chiusura su chiusura, aggiustato).
    Sharpe su 252 giorni, anni positivi = media giornaliera × 252 positiva (anche l'anno parziale), t robusto «in vigore» (20 ritardi).
17. **Conto delle prove**: sconto di Bailey e López de Prado (come `terza.sharpe_corretto`, usato anche da `asticella.py`), con N = 129 e la dispersione V
    degli Sharpe di **tutte** le varianti eseguite (nessuna esclusa: più severo che togliere le estreme), giorni = giorni efficaci dell'esame.
    Accanto, non ufficiale: con N = 111, e con il metodo a famiglie di `asticella.py` (gruppi per correlazione con `TAGLIO` e V simmetrica senza i
    gruppi con |t| > 3), adattato ai giorni, in un file mio (`conto.py`).
18. **Beta della variante** = pendenza della regressione dei suoi rendimenti giornalieri netti sui rendimenti dello SPY, stessi giorni.
19. **Candidata** = passa `esame.py` senza motivi (netto positivo, ogni anno positivo, t robusto ≥ 3, probabilità ≥ 0,80), probabilità con sconto ≥ 0,80,
    beta in [−0,3; +0,3], Sharpe più alto dello SPY e probabilità di battere lo SPY ≥ 0,80 (la probabilità senza sconto di `esame.py` è un controllo in più, non una scelta mia: è già nell'esame).
20. **Sharpe senza costi**: stessa serie con costi e prestito a zero (la tassa SEC resta nei costi).

**Dati**
21. **Rendimenti assurdi**: 241 rendimenti giornalieri sopra +100% (fino a +52.600% su GPOR il 18/05/2021, 2 dopo fallimento; LINE; AQB con 142 azioni scambiate) e 923
    sopra +50%: sono per lo più nomi con pochi scambi o simboli riusati dopo il fallimento, entrati nell'universo del mese. Non li correggo né li tolgo
    (non si cambiano i dati). Registro nel rapporto quanto pesano: accanto alla serie ufficiale calcolo una sensibilità che azzera il rendimento di
    un titolo in un giorno se |r| > 100% (solo informativa, non decide). Se una candidata dipende da questi salti lo scrivo.
22. `PrezzoMedio` = 0 in 25.746 righe (giorni senza scambi): V = 0, nessun cambio.
23. Periodo chiuso: tutto da `dati_comuni` (tagliato al 31/12/2024); `vault.controlla_serie` prima di salvare.
24. Ritardi del git: il comando `git log` sulla storia dell'area non è consentito all'agente (blocco dell'area stock); la data delle regole (commit d4f177e)
    è quella scritta nel brief.
