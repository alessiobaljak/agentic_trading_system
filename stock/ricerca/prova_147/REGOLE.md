# Prova 147: una quota comprata prima di un raggruppamento che arrotonda le frazioni all'intero, regole scritte prima, 22 dicembre 2026

## Perché
In un raggruppamento 1 a N molte società scrivono che le frazioni di azione sono «rounded up» all'intero: chi ha una quota sola ne riceve una intera, che vale fino a N volte di più. Vale solo per chi è piccolissimo (un fondo non può). Non dipende dalla borsa. Fonti: video youtube.com/watch?v=vWpGtj-5pCg e watch?v=v0njHdujmAI (visti solo titolo e descrizione, date non note; i guadagni detti non sono una prova); strategia nota nei forum dal 2023 circa (considerare già visti gli anni prima). Mai provata (la 109 vende allo scoperto i raggruppamenti).

## Dati e primo passo (se uno fallisce, fermarsi)
1. **Il broker**: trovare un documento scritto di Alpaca (o del broker scelto) che dica cosa riceve il cliente quando la società arrotonda in su (quota intera o contanti). Il demo non lo fa. Se il broker paga in contanti, la prova dice «non eseguibile».
2. Elenco: ricerca nel testo di EDGAR (efts.sec.gov, gratis) di «rounded up» con «reverse stock split» nei moduli 8-K e 6-K 2016-2024 (189 moduli 8-K nel solo 2023 con la frase esatta «rounded up to the nearest whole share»): documenti con data, salvati nel loro giorno.
3. Lettura di rapporto e data di efficacia; controllo a mano di 50 casi: almeno 90% giusti. Scartare «cash in lieu» e arrotondamento solo al livello dei depositari (DTC), se il testo lo dice.
4. Prezzi grezzi Alpaca (anche società uscite); più del 20% senza prezzo: «non misurabile».

## Regole
Il modulo deve essere depositato almeno un giorno intero prima dell'ultimo giorno utile. Si compra **1 quota** in asta di chiusura dell'ultimo giorno prima dell'efficacia; si vende la quota ricevuta all'apertura della 5ª seduta dopo. Costo: 2% per lato sul prezzo pagato e incassato (titoli da centesimi), nessuna commissione. Serie = conto da 40.000 $ (accanto: 10.000 $); il guadagno per evento non cresce col conto.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | SPY 100% più tutti gli eventi (pagati con i pochi contanti) |
| V2 | contanti più tutti gli eventi |
| V3 | come V1, solo se prezzo × N è almeno 5 $ |
| V4 | come V1, vendita alla 10ª seduta |
| V5 | prudente: come V1, ma per le società con numero SEC dispari non si riceve l'intera (solo la frazione in contanti) |
| V6 | come V1 con conto da 10.000 $ |

Versione **fissata ora** per il periodo chiuso: **V5** (prudente). Accanto: eventi l'anno, guadagno in dollari per anno (la misura che conta), mediana per evento. Il criterio del proprietario qui si passa quasi per costruzione: si dicono **i punti in più sopra lo SPY**, e sotto 1 punto l'anno l'idea non vale il lavoro.

## Periodo, esame, costi, consegne (come le prove 134-143)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre, salvo dove le regole sopra dicono di più; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, non ridotto dal ricavato dei corti; corti: prestito 3%, dividendi pagati, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.

## Aggiunta del 28/12/2026 (prima delle 20:00 UTC; l'ora 20:15 scritta all'inizio era sbagliata, corretta dopo), prima di ogni calcolo
Il proprietario: «fai tu questi calcoli o queste prove senza e-mail». La conferma scritta dell'intermediario non si chiede più: si è cercata nei documenti pubblici e **non c'è per Alpaca** (la stessa domanda sul suo forum, 14/4/2021, non ha risposta: https://forum.alpaca.markets/t/how-does-alpaca-handle-reverse-splits-that-round-up/5422); Interactive Brokers secondo la ricerca web scrive che non sostiene le operazioni con arrotondamento in su (pagina oggi non raggiungibile); l'associazione degli intermediari americani a dicembre 2025 consiglia alle società di smettere di arrotondare (https://www.sifma.org/resources/guides-playbooks/reverse-stock-splits-fractional-shares-best-practices-for-issuers/).
La prova diventa quindi **la misura del massimo possibile**: quanto varrebbe se l'intermediario desse sempre l'azione intera. Serve a decidere se vale la pena di provarla un giorno con un'azione vera.
1. Il passo 1 (documento dell'intermediario) non ferma più la prova; al suo posto l'esito dice sempre «massimo possibile, non un guadagno atteso».
2. **Conto base 10.000 $** (non 40.000), perché il guadagno è in dollari fissi; accanto 40.000 $. La V6 sparisce (è diventata la base): versioni **V1-V5**, `n_versioni=5`. Fissata: V5.
3. Se il testo dice che l'arrotondamento vale per ogni titolare effettivo (beneficial owner) lo si segna, se dice «at the participant level» (livello dei depositari) si scarta, se non dice niente si tiene e si conta a parte: tre gruppi, con dollari l'anno per ciascuno.
4. Un'azione si compra solo se si può: prezzo dell'ultima chiusura prima dell'efficacia, titolo quotato in borsa (non fuori borsa), scambiato quel giorno con volume sopra zero (barre di Alpaca a volume zero buttate).
5. **Lettura**: sotto 1 punto l'anno in più dello SPY (100 $ l'anno su 10.000 $) nella V5 l'idea si chiude per sempre. Sopra, resta «da provare con un'azione vera quando ci sarà un conto vero», mai promossa. Il periodo chiuso non si apre in nessun caso.
6. In più: numero di eventi e dollari per anno, per vedere se il guadagno sta sparendo.
