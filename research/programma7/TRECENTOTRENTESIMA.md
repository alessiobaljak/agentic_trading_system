# Prova 330 — Le sorelle di chi esplode (idea 371)

Scritta il 30 dicembre 2026, prima di ogni calcolo di rendimento. Metodo e costi: `programma7/METODO_PROVE.md`.

## Perché
Quando una moneta esplode, chi non ha fatto in tempo compra quella che le somiglia («la prossima»), e chi è venduto sulle somiglianti si affretta a ricoprire. Le esplosioni si raggruppano nelle settimane in cui F5 perde sul lato venduto. Le sorelle si scelgono da come si sono mosse insieme, non da un elenco di settori.
Parenti: prova 181 (monete che si somigliano per il testo), prova 195 (ritardo di prezzo), scheda I-007, prova 249 (coppie nello stesso settore). Domanda diversa: evento (un'esplosione con volume) e acquisto delle compagne di movimento ancora ferme.

## Dati
Pannello di sviluppo giornaliero, funding vero. Nessuno scarico nuovo. Periodo 2021-2024.

## Universo
Ogni giorno le 100 monete più scambiate (media del volume dei 30 giorni prima di quel giorno), con 30 giorni di storia, senza non monete e senza Bitcoin.

## Segnale
Alla chiusura del giorno d:
* **Esplosa** X: rendimento del giorno (chiusura su chiusura) meno quello del Bitcoin ≥ **20 punti** e volume in USDT ≥ **3 volte** la sua mediana dei 30 giorni prima.
* **Sorelle** di X: le **5** monete con la correlazione più alta con X dei rendimenti giornalieri tolto il Bitcoin, sui 90 giorni fino a d−1 (almeno 60 osservazioni), fra quelle che il giorno d hanno fatto meno di **+10 punti** sul Bitcoin (non ancora partite) e non sono già in posizione.

Perché: 20 punti e 3 volte il volume sono un fatto fuori dal comune; 90 giorni perché le somiglianze cambiano; 10 è metà della soglia. Se più monete esplodono lo stesso giorno si parte dalla più grande salita.

## Posizione e varianti (tre)
Entrata all'apertura del giorno dopo, sorelle comprate e Bitcoin venduto per lo stesso valore. Durata: **A 3 giorni**, **B 1 giorno**, **C 7 giorni** (lo slancio da imitazione è breve; 7 è il passo di F5). Uscita all'apertura.

## Esecuzione e conto
Ordini a mercato (0,05% + scarto 0,01% / 0,02%). Conto 1.000 USDT, 50 USDT a sorella, al massimo 20 sorelle aperte (1.000 comprati e al massimo 1.000 di Bitcoin venduto, netto su un solo ordine). Oltre il tetto si salta e si conta. Minimo del Bitcoin su Binance: se la vendita netta richiesta è sotto il minimo si arrotonda al minimo e lo scarto si dichiara. Nessuno stop di prezzo (posizione coperta, breve); si riporta la perdita peggiore con i minimi. Candela mancante: la moneta non si sceglie; all'uscita, prima apertura disponibile.

## Controlli scritti prima
1. **Riferimento**: la A comprando le 5 monete con la correlazione **più bassa** (stesse altre condizioni). Se rende uguale, è solo «mercato caldo» e il motivo non regge.
2. **Ritardo**: la A con entrata un giorno dopo.
3. Rendimento medio settimanale in tre gruppi: F5 sotto −5%; fra −5% e 0; da 0 in su.

## Casi (esplosioni; giorni con almeno una)
2021: 469; 226. 2022: 152; 100. 2023: 173; 117. 2024: 222; 132. Il tetto di 20 posizioni ne salta una parte.

## Esame e consegna
Come la prova 328: esame da sola in vigore e **come compagna** (80/20, basi F5, F5 con la tendenza e G1); punto 4 di `METODO_PROVE.md` per variante e per anno; i tre controlli; le entrate saltate. Nota: al 20% di un conto da 1.000 la vendita di Bitcoin può stare sotto il minimo di Binance: si riporta quante volte.

## Limite dichiarato
L'idea è scelta per le settimane in cui F5 perde nel 2021-2024; la prova pulita è il 2025-2026.

## Il periodo chiuso (scritto ora dalla sessione principale, prima di ogni calcolo)
Si apre solo se una variante passa come compagna di almeno una base (o da sola) e il revisore dà PASS, con lo stesso codice, una volta sola. Variante e base: se più di una passa, quella con il guadagno di Sharpe più alto nello sviluppo, scritta prima di aprire. Sul 2025-2026 passa se la miscela 80/20 ha netto positivo, batte in Sharpe sia la base da
sola sia la base + 20% Bitcoin, ha una discesa non peggiore della base **e** la strategia da sola guadagna in media nelle settimane in cui F5 perde più del 5%. Solo allora il paper.

## Come si leggono i tre gruppi di settimane
F5 sotto −5%; fra −5% e 0; da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, è un no anche se i cinque criteri passassero.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.

1. **Universo** al giorno d: media del volume da d−30 a d−1, prime 100; 30 giorni pieni (candela e volume sopra zero). Le monete rilanciate sono monete separate.
2. **Rendimento** solo fra due giorni consecutivi, così un buco non sembra un'esplosione; «tolto il Bitcoin» = sottrazione semplice. Volume di d almeno 3 volte la mediana da d−30 a d−1. Soglie: almeno 20 punti; sorelle sotto 10.
3. **Correlazione** ordinaria da d−90 a d−1, almeno 60 giorni in comune, nessun valore minimo; sorelle prese dall'universo di d.
4. **Più esplose**: dalla salita sul Bitcoin più grande. Una sorella già presa si salta e si scende alla successiva; un'esplosa non può essere sorella.
5. **Già in posizione** = aperta alla chiusura di d. Le uscite liberano posto prima delle entrate; oltre 20 si tronca in ordine e si conta. Senza apertura in d+1 non si entra e non si rimpiazza.
6. **Uscita** all'apertura di d+1 più la durata; se manca, la prima dopo; moneta finita: ultimo prezzo. Ritardo: stessa scelta, entrata in d+2. Riferimento: le 5 correlazioni più basse; il motivo cade se rende quanto o più di A.
7. **Bitcoin**: ogni sorella porta la sua quantità (50 USDT all'entrata), senza ribilanci; un solo ordine netto per apertura. Vendita netta sotto 100 USDT: se ne vendono 100 e l'eccesso si compensa dopo. Riacquisti liberi. Niente passo di quantità.
8. **Capitale** fisso: 50 USDT a sorella, rendimento = guadagno / 1.000, valutato alle aperture delle 00:00; funding vero su monete e Bitcoin.
9. **Periodo**: segnali dal 3 gennaio 2021; al 30 dicembre 2024 si chiude tutto; 208 settimane.
10. **Perdita peggiore**: moneta al minimo del giorno e Bitcoin alla chiusura. Le spese nette del Bitcoin si contano a parte, nel conto.
11. **Tre gruppi**: F5 sotto −5%, da −5% a sotto 0, da 0 in su; settimane senza posizioni a zero.
12. **Buco del 2022** (backlog P72): pannello com'è; se una variante passa, o manca un solo criterio con una base, si rifà con i giorni pieni prima della revisione.
13. **Cancello**: esplosioni e giorni 470 e 226, 152 e 100, 172 e 117, 223 e 133 nel 2021-2024 (scarto dal testo entro l'1%). Entrate attese: A 1.430 / 595 / 700 / 795, B 2.020 / 686 / 770 / 990, C 845 / 460 / 525 / 550.
