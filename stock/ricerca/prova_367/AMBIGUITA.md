# Prova 367: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 10:41 UTC. Nessun rendimento era stato calcolato. Nessuna scelta cambia la domanda.

## Universo e segnale
1. Fondi tolti col nome: l'espressione di `prova_367/scout_conta.py` (quella dei casi contati) sui nomi di `dati/titoli_alpaca.csv`. Eccezione per i simboli riusati scritti in `stock/README.md`: BITA fino al 2020, ULTI fino al 2019, SDC fino al 2023, INFO fino al febbraio 2022 restano (erano società).
2. Titoli di prova: tutte le serie CBX, IGZ, ZBZX; IBO fino al 2018.
3. Barre: `dati/barre_tutte.parquet`, dati fino al 31/12/2024, via quelle a volume zero. La stessa società sotto due nomi (stesso giorno, stesso prezzo grezzo, stessi scambi) conta una volta.
4. Posto per scambi: media di `dollari` delle ultime 20 barre della serie fino a T-1, classifica fra tutti i titoli rimasti, **prima** del filtro di prezzo (come il conteggio). Serve la barra di T-1 nella seduta di borsa subito prima di T.
5. Prezzo grezzo di T-1 almeno 5 $.
6. Dividendo o frazionamento in T (noto prima): operazioni societarie di Alpaca (dividendi in contanti e in azioni, frazionamenti, raggruppamenti, scorpori) con data di stacco T; in più, per sicurezza, T fuori se il rapporto fra prezzo corretto e grezzo di casa salta di oltre lo 0,5% fra T-1 e T, e se T (o T-1) è in `rettifiche_sbagliate.csv`.
7. Apertura di T = apertura della barra giornaliera. Fra i 20 scelti, chi non ha una barra al minuto delle 9:30 (apertura non nota alle 9:31) si salta senza sostituirlo, e si conta.
8. La barra giornaliera di Alpaca di T-1 deve tornare con quella di casa (scambi in dollari entro il 10%), se no il titolo-giorno è scartato e contato.

## Entrata, uscita, quote
9. Prezzo alle 9:31 = apertura della barra delle 9:31; se manca, chiusura della barra delle 9:30. Si salta se è **sopra** il minimo di T-1 (uguale non si salta).
10. Acquisto: prima barra dalle 9:31 alle 15:59 con massimo >= minimo di T-1; prezzo = il più alto fra livello e apertura della barra. Gli acquisti dopo le 15:50 si tengono come scritto e si contano (nella realtà l'ordine per l'asta di chiusura non si può più mandare).
11. Quote intere = il 10% del conto di fine giorno prima diviso il prezzo **grezzo** del livello (l'ordine si scrive prima di conoscere l'esecuzione), arrotondato per difetto. Zero quote = titolo non aperto, si conta.
12. Uscita: asta di chiusura di T (`/v2/stocks/auctions`, scambio più grande, come `scarica_aste.py`); il prezzo grezzo si riporta alla base corretta col rapporto di T-1. Se l'asta manca: ultima barra al minuto, e si conta.
13. Versione B: stop = minimo delle barre di T prima di quella d'acquisto, compresa l'apertura della barra d'acquisto; controllato dalla barra **successiva**; scatta con minimo <= stop, prezzo = il più basso fra stop e apertura della barra, con lo stesso scarto dell'entrata. Si conta quante barre d'acquisto hanno un minimo sotto lo stop.

## Conto, confronto, esame
14. Serie giornaliera = guadagno netto del giorno diviso il conto di fine giorno prima; giorni senza operazioni = zero. Parte dalla prima seduta con 20 barre di storia (inizio febbraio 2016). Discesa contata sulle chiusure giornaliere.
15. Interessi sui contanti: nel conto che decide la strategia **non ne incassa** (le regole non li prevedono, il conto demo non li paga); l'esame sottrae il tasso dei buoni a strategia e SPY (`contanti.py`). Accanto, solo come informazione: gli interessi incassati sui contanti.
16. SPY: rendimento totale da `dati/SPY.csv` (`Adj Close`), stessi giorni.
17. Le due probabilità: (a) Sharpe della strategia sopra quello dello SPY (`probabilita_di_battere_lo_spy`); (b) serie differenza strategia meno SPY con lo sconto per 2 versioni. Si riporta anche la probabilità con lo sconto della serie oltre i contanti (quella del giudizio).
18. Segnale rimescolato: 200 giri, seme 367. Per non scaricare i minuti di 1.000 titoli, ogni giorno si estrae un gruppo di 25 titoli a caso (seme fisso più data) dell'universo, senza dividendi o frazionamenti, con apertura >= minimo di T-1 e scambi di T-1 che tornano; ogni giro pesca da lì tanti titoli quanti gli acquisti veri del giorno, senza ripetizioni. Acquisto all'apertura della prima barra al minuto dal minuto dell'acquisto vero, stesse quote e spese, uscita in asta.

## Dove sta ogni costo di `stock/README.md` (in `conto.py`)
* Commissione Alpaca: 0.
* Tassa SEC 20,60 $ per milione venduto (su tutto il periodo); FINRA 0,000166 $ per azione venduta, al massimo 8,30 $ per ordine; registro 0,000003 $ per azione comprata e venduta.
* Scarto e slittamento: 0,02% posti 31-100, 0,05% gli altri, sul prezzo d'acquisto (e sulla vendita a stop di B); 0 in asta. Asta: 0,0043 $ per azione.
* Dividendi: non toccano (si esce in giornata, i titoli che staccano in T sono fuori).
* Prestito e margine dei corti: non servono (solo acquisti). Debito 6,75%: zero, niente di notte (in giornata al massimo 200%, dentro il limite). Regola SEC 201: riguarda solo le vendite allo scoperto. Adesioni volontarie: nessuna. Quote frazionarie: non usate.
* Accanto, solo come informazione: scarto doppio.

## Controlli dei dati, fissati prima (se falliscono ci si ferma)
* Righe dell'universo con barra giornaliera di Alpaca che torna (punto 8): almeno 97%.
* Fra i 20 scelti: asta di chiusura presente almeno nel 97% degli acquisti.
* Acquisti 2019 vicini al tetto contato nelle regole (2.326): non sopra, e non meno della metà.
