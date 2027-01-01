# Prova 345: ambiguità chiuse prima di ogni rendimento

Scritte il 2027-01-01 alle 14:18 UTC, prima di leggere un solo prezzo per questa prova.

## Dati e universo
1. **La copia dei cambi dell'S&P 500 era rotta** (`sp500_cambi_wikipedia.csv`: 11 righe senza date, era il riquadro in fondo alla pagina). La pagina di Wikipedia ha spostato la tabella dei cambi in «Historical components of the S&P 500». Stessa fonte, letta il 1° gennaio 2027 (418 cambi); composizione di oggi dalla pagina principale; ricostruzione all'indietro: un cambio con data effettiva dopo il giorno della telefonata si disfa. Il file viene riscritto con le colonne data, entra, esce.
2. **Confronto per simbolo** come dicono le regole; si contano le società dell'indice che il file non ha sotto quel simbolo.
3. **Telefonata valida**: `company_check` diverso da `not_this_company`, nessuna delle tre segnalazioni, almeno una parola dei dirigenti nella parte usata dalla versione. La «precedente» è l'ultima telefonata valida della stessa società (stesso numero SEC) in un giorno prima; se non è fra 60 e 120 giorni prima, il caso si salta. Due righe della stessa società lo stesso giorno contano una volta.
4. **Serie di prezzo**: dal numero SEC e dalla data con `legame_tutte.parquet`; fra più classi la più scambiata nelle 60 sedute prima. Prezzo grezzo dell'ultima seduta prima della telefonata almeno 5 $.
5. **Soglie**: decimo e nono decile dei cambi delle telefonate dell'universo con data in [t-90, t-1], ogni versione con i suoi cambi; compra se il cambio è <= decimo, vende se >= nono. Per le telefonate del 2015 (prima dei prezzi in casa) il riferimento usa tutte le condizioni tranne quelle di prezzo. Servono almeno 30 telefonate di riferimento.
6. **Parole**: parole intere minuscole (il trattino lega la parola); forme regolari in -s, -es, -ed, -d, -ing, -ies, -ied, con la e che cade e la consonante che raddoppia (cut, drag, drop, lag, win). La negazione si cerca nelle 3 parole prima, nello stesso turno: solo «no», «not», «without». Parole totali = tutte le parole dei turni `management` della parte usata.
7. **Quando si opera**: telefonata del giorno t, entrata alla chiusura della prima seduta dopo t; uscita alla chiusura 60 sedute dopo l'entrata. Si parte con le telefonate dal 4 gennaio 2016. Le posizioni aperte a fine 2024 restano valutate all'ultima chiusura.

## Conto
8. Posto = 5% del valore del conto. Quote intere decise sul prezzo grezzo della chiusura del giorno prima; se il risultato è zero la posizione non si apre. Posti pieni: il caso si salta; a parità di giorno prima il cambio più estremo. Una società già in portafoglio non si raddoppia (il caso si salta).
9. Il primo giorno di borsa di ogni mese, alla chiusura, tutte le posizioni tornano al 5% (quote intere).
10. Copertura: posizione in SPY pari a (venduto - comprato) delle azioni, rifatta a ogni chiusura, quote intere, in asta. Se comprato + venduto (SPY compreso) supera il 200% del conto, la gamba di azioni più grande si riduce quella sera, un'azione intera alla volta dalla posizione più grande (precisato alle 14:19 UTC, prima del primo conto).
11. **Contanti**: il conto incassa il tasso dei buoni del Tesoro a 3 mesi su (valore del conto - comprato, SPY compreso), se positivo. Il ricavato dei corti non rende niente. Accanto, solo come informazione, la versione senza interessi sui contanti.
12. Prezzi di entrata e uscita: aste di chiusura vere di Alpaca, portate nella scala corretta con il rapporto corretta/grezza del giorno; dove l'asta manca o dista oltre il 5% dalla barra si usa la chiusura della barra (contato). Valutazione di ogni giorno sulle chiusure corrette (dividendi compresi: chi compra li incassa, chi vende li paga). Barre a volume zero buttate, `correggi()` applicata. Titolo sparito: si chiude all'ultima chiusura.
13. Regola SEC 201: se il titolo è sceso del 10% (chiusura su chiusura) nel giorno dell'entrata o in quello prima, la vendita allo scoperto si salta (lo stesso per gli aumenti del ribilanciamento).
14. Segnale rimescolato: i cambi di tono si permutano fra le telefonate dell'universo dello stesso mese di calendario, poi si rifanno soglie e conto; 200 giri, seme 345. I giri usano le chiusure delle barre, e si confrontano con la versione fissata calcolata allo stesso modo.

## Costi di `stock/README.md`: dove stanno (in `prova.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | niente da togliere |
| Tassa SEC 20,60 $ per milione venduto | `spese()`, su ogni vendita, tutti gli anni |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ | `spese()` |
| Registro degli scambi 0,000003 $ per azione | `spese()`, per lato |
| Asta 0,0043 $ per azione per lato | `spese()`, SPY compreso |
| Scarto e slittamento | 0 (tutto in asta) |
| Prestito 3% l'anno sui corti, SPY compreso | costo di ogni giorno sul valore vero, giorni di calendario / 360 |
| Dividendi | dentro i prezzi corretti (Alpaca «all», SPY da Yahoo) |
| Debito 6,75% l'anno su 360 giorni | sui comprati oltre il 100%, il ricavato dei corti non lo riduce |
| Margine minimo | controllo ogni chiusura (comprati 25%, fondi comprati 30%, corti 30% o 5 $ a quota; sotto 5 $ 100% o 2,50 $); sotto il minimo si chiude tutto |
| Adesione a operazioni volontarie | nessuna adesione |
| Tetto 200% | punto 10 |
