# Prova 343 — ordine in attesa appena sotto il minimo di 20 giorni, dove stanno le chiusure automatiche (idea 397)

Regole scritte da strategy-scout il 31 dicembre 2026 (giro delle 20:17), **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo
dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre prove.

## Fonte e perché
* Laurence Connors e Linda Raschke, «Street Smarts» (1995), schema «zuppa di tartaruga» (il contrario delle rotture delle «tartarughe»): quando il prezzo buca un minimo di 20
  giorni vecchio di almeno 4 sedute, spesso torna indietro. Qui presa da conoscenza del libro, non riletta sul testo: le soglie sotto sono fisse e scelte da me.
* Carol Osler, «Stop-loss orders and price cascades in currency markets», Journal of International Money and Finance, 2005: le chiusure automatiche si ammassano oltre i
  livelli visibili e, quando scattano, muovono il prezzo in fretta.
* Video (visti solo titolo e riassunto, i guadagni dichiarati non contano): https://www.youtube.com/watch?v=rZnjkZ_JV2o , https://www.youtube.com/watch?v=b7r2T7byLPE .
* Chi paga: chi ha la chiusura automatica o la liquidazione appena sotto un minimo che tutti vedono, e deve vendere a qualunque prezzo. Chi ha un ordine fermo lì sotto
  compra da lui e rivende quando la spinta finisce.
* **Vista esterna, da dichiarare**: la ricerca web ha mostrato riassunti di conti di siti di trading sul rientro dopo la rottura di un minimo (entrata alla chiusura, non con un
  ordine fermo) vicini al caso: https://stoic.ai/blog/liquidity-sweep-trading/ , https://patternswizard.com/liquidity-sweep/ . Abbassa la stima; nessun numero qui ne è stato tratto.

## Parenti (solo nomi) e domanda diversa
Prova 171 (supporti e resistenze come li usa un trader), 305 (ordini d'acquisto molto sotto il prezzo), 312 (ordine dove scatta la liquidazione dei compratori a leva),
313 (ordini sulle monete appena quotate), 112 (cascate di vendite forzate), idea 395 (ordine al fondo dello spillo del giorno prima). Qui la domanda è diversa: il livello non è
una distanza fissa dal prezzo né una stima della leva, è il **minimo di 20 giorni vecchio di almeno 4 giorni**, e l'uscita è a ore.

## Dati
* `research/src/vault.py`: `pannello_sviluppo()` (candele giornaliere, volume, funding) e `ore_sviluppo(simbolo)` (candele a 1 ora, ora UTC). Gratuiti, già nel progetto.
* Controllato il 31 dicembre 2026: le ore esistono anche per monete poi tolte dal listino (per esempio LUNA, FTT, SRM). Solo dati fino al 31 dicembre 2024.

## Universo
Ogni giorno t le 40 monete con il volume medio in USDT più alto nei 30 giorni fino a t−1 (servono tutti i 30, con volume sopra zero, e i 20 minimi e massimi prima di t),
tolte `non_monete`, le stablecoin (`trentesima.STABILI`), `USTUSDT`, `BTCDOMUSDT`, `DEFIUSDT`.

## Segnale (noto alle 00:00 UTC del giorno t)
* `M` = il più basso dei minimi giornalieri da t−20 a t−1. Si usa solo se l'ultima volta che è stato toccato è il giorno t−4 o prima.
* Ordine d'acquisto limite a `M × 0,99`, messo alle 00:00, valido fino alle 23:59 di t, solo se `apertura[t]` è sopra quel prezzo. Una sola entrata per moneta al giorno e
  nessun ordine su una moneta già in posizione.
* Riempito nella prima ora di t con minimo **strettamente sotto** il prezzo dell'ordine; il prezzo d'entrata è quello dell'ordine, o l'apertura di quell'ora se è già più bassa.

## Quote
Ogni posizione vale 1/20 del capitale. Al massimo 20 posizioni aperte: arrivati a 20, gli ordini restanti si cancellano. Nella stessa ora entrano prima le monete con il volume più alto.
Lordo mai sopra 1. Capitale composto.

## Varianti (tre, fisse, tutte riportate)
* **A** (principale): solo acquisto; uscita a mercato all'apertura della 24ª ora dopo quella del riempimento.
* **B**: come A, ma dall'ora dopo il riempimento c'è una vendita limite a `M` (il ritorno sopra il livello bucato), riempita se il massimo di un'ora la supera strettamente;
  altrimenti uscita come A.
* **C** (lo schema intero del libro, nei due versi): A, più lo specchio in vendita: `X` = il più alto dei massimi da t−20 a t−1, toccato l'ultima volta a t−4 o prima; vendita limite a
  `X × 1,01`, stessa validità, stessa tenuta. Acquisti e vendite dividono gli stessi 20 posti.

## Costi
Entrata (e uscita di B al livello) con ordine limite 0,02%, senza scarto. Uscita a mercato 0,05% più scarto 0,01% (BTC, ETH, SOL) o 0,02% (le altre). Funding vero dei regolamenti
che cadono con la posizione aperta; se per una moneta c'è solo la somma del giorno, si conta in proporzione alle ore di posizione in quel giorno, e si dichiara.
Se la moneta finisce di essere scambiata, si chiude all'ultima chiusura disponibile. Minimi di Binance: conto da 1.000 USDT, filtri di `METODO_PROVE.md`; la posizione sotto il minimo
si salta e si conta.

Colonna severa, non ufficiale: entrata riempita solo se il prezzo passa dello 0,20% oltre l'ordine, e solo il funding che si paga.

## Casi contati (solo conteggi, prima del limite di 20 posti e dal pannello giornaliero)
Ordini d'acquisto riempiti, 2021 / 2022 / 2023 / 2024: **331 / 460 / 345 / 355**, in 56 / 111 / 85 / 87 giorni; monete diverse 74 / 95 / 97 / 94; giorni con 20 o più: 3 / 3 / 4 / 0.
Ordini di vendita di C riempiti: **412 / 243 / 368 / 368**.
**Cancello**: ogni anno almeno 150 entrate in A; niente dati oltre il 2024. Se la conta del ricercatore differisce da questa di oltre il 5%, si capisce perché prima di calcolare.

## Esame
Sviluppo 1° gennaio 2021 - 31 dicembre 2024, serie giornaliera netta a valore di mercato (posizioni aperte valutate alla chiusura del giorno), `controlla_serie`. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`: netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie.
La regola di prima accanto, non ufficiale. Il 2018-2020 non si fa: a pronti ci sono solo candele giornaliere.

## La farebbe fallire
Le rotture che continuano (la moneta che va a picco) pesano più dei rientri; il guadagno sta tutto in pochi giorni di crollo comune; in B le vincite piccole non coprono le perdite intere.
Nel risultato: quota dei primi 10 giorni sul netto totale.

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame passato e PASS del revisore, con lo stesso codice, una volta. Variante che decide: quella passata con il t più alto nello sviluppo, scritta prima di aprire.
Passa se il conto composto è positivo nel 2025 e nel 2026 e lo Sharpe annuo dei due insieme è almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentoquarantatreesima.py`, `RISULTATI_TRECENTOQUARANTATREESIMA.md` (per variante e anno: netto, lordo, spese, funding, t, probabilità, entrate, durata, quota vinte, vincita e
perdita medie, peggiore discesa, colonna severa), le tre varianti in `research/trials/`.

## Adottata dalla sessione principale (31 dicembre 2026, prima di ogni calcolo)
Regole come scritte. Il giudizio è sul 2021-2024; un anno in perdita basta per il no.

## Chiuso prima del calcolo (sessione principale, 31 dicembre 2026, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
Cancello superato: acquisti riempiti 331 / 460 / 345 / 355 (identici alle regole); entrate di A con i 20 posti 299 / 444 / 333 / 348.
1. **Prezzo d'entrata: sempre quello dell'ordine**, anche se l'ora apre già più in basso (per le vendite di C, più in alto). Cambia la riga delle regole che usava l'apertura: un ordine fermo si esegue al suo prezzo, e l'apertura sarebbe un prezzo migliore di quello vero. Si conta quante volte succede.
2. Settimane dell'esame: 208 intere, dal 4 gennaio 2021 al 29 dicembre 2024; gli altri giorni solo nella serie giornaliera; il 31 dicembre 2024 le posizioni aperte si chiudono all'ultima chiusura.
3. Universo: le prime 40 dopo le esclusioni. «Toccato» vuol dire minimo (o massimo) identico in uno dei giorni da t−3 a t−1.
4. Moneta ancora in posizione dopo le uscite delle 00:00: nessun ordine quel giorno. Arrivati a 20 posizioni gli ordini si cancellano per tutto il giorno. In C, se i due lati si riempiono nella stessa ora vale l'acquisto, e si conta.
5. Quota: 1/20 del capitale delle 00:00, quantità arrotondata verso il basso; moneta senza filtri: minimo 5 USDT; entrata saltata se il lordo supererebbe 1. Bitcoin (minimo 50 USDT) sarà quasi sempre saltato: si conta.
6. In B si esce esattamente a M, anche se l'ora apre sopra. Ora d'uscita senza candela: ultima chiusura.
7. Funding: regolamenti veri dopo l'ora d'entrata fino all'uscita compresa; dove c'è solo la somma del giorno, un ventiquattresimo per ora. Colonna severa: 0,20% solo sull'entrata, funding solo quello pagato.
8. «La regola di prima accanto» non si riporta: userebbe le serie di altre prove.
