# Prova 318: ambiguità chiuse prima di ogni rendimento

Scritto il 31 dicembre 2026 alle 23:40 (ora universale), prima di scaricare i prezzi delle operazioni e prima di ogni calcolo di guadagno. Si è sempre presa la lettura più ovvia.

## Segnale
1. **Deposito**: un comunicato 8-K (o 8-K/A) con il suo allegato conta come un documento solo. La ricerca parte dal 2014; il silenzio di 365 giorni si misura dall'ultimo deposito della stessa società con una delle frasi, anche se poi scartato. Più depositi nello stesso giorno sono uno solo.
2. **Accordo firmato**: scarto se il deposito ha la voce 1.01 e il testo principale contiene «merger agreement» o «definitive agreement» (alla lettera, senza guardare chi compra).
3. **Avvertenze**: l'evento vale se almeno un paragrafo con la frase non contiene «forward-looking statement(s)».
4. **Valutazione conclusa**: scarto se uno dei paragrafi rimasti contiene «concluded» o «completed its review» (alla lettera).
5. **Fondi, società veicolo, fiduciarie**: settore della SEC 6770, 6722, 6726, 6792, 6189, oppure nome (SEC o Alpaca) da fondo o veicolo (ETF, ETN, Fund, iShares, ProShares, Acquisition Corp, Blank Check, Royalty Trust). Gli immobiliari quotati con «Trust» nel nome restano. Il settore SEC è quello di oggi (limite).
6. **Testo non leggibile o frase non ritrovata** nel documento: evento scartato e contato.
7. **Ora**: `acceptanceDateTime` letta in ora universale e portata a New York. Deposito prima delle 9:30 di una seduta: quella seduta; altrimenti la successiva.

## Universo e prezzi
8. Serie di `barre_tutte.parquet` e società da `legame_tutte.parquet`; prezzo di chiusura non corretto almeno 5 $ e mediana degli scambi delle 20 sedute fino alla vigilia almeno 2 milioni di dollari. I prezzi di casa cominciano il 4 gennaio 2016: le prime entrate possibili sono di febbraio 2016. Se la società ha più serie, la più scambiata. Il filtro «NYSE, Nasdaq, NYSE American» è quello di `barre_tutte` (la borsa di oggi non si usa: guarderebbe il futuro).
9. **Regola del calo del 10% (201)**: vale nella seduta d se il minimo di d, o quello di d-1, è almeno il 10% sotto la chiusura della seduta prima. I minimi si scaricano da Alpaca.
10. **Aste**: entrata e uscita al prezzo d'asta di chiusura letto da Alpaca, riportato sulla serie corretta col rapporto fra asta e chiusura grezza del giorno; dove l'asta manca si usa la chiusura della barra (si conta quante).

## Uscita
11. **Accordo di vendita**: comunicato 8-K della società dopo il deposito dell'evento che (voce 1.01 con «merger agreement» / «definitive agreement», oppure contiene «definitive merger agreement») e in cui la società è quella **venduta**, riconosciuta dal testo (frasi come «to be acquired», «will be acquired», «will be merged with and into» detto della società; controllo a mano di un campione). Uscita alla chiusura della prima seduta dopo il deposito. Se l'accordo arriva prima dell'entrata, non si entra.
12. **Fine della serie**: ultima chiusura disponibile. Posizioni ancora aperte il 31/12/2024: chiuse quel giorno.
13. «126 sedute»: chiusura della 126ª seduta dopo quella d'entrata.

## Conto
14. **Quota**: 4% del conto del giorno prima (400 $ all'inizio), azioni intere al prezzo non corretto; si salta chi costa più della quota. Al massimo 25 società aperte; una società già aperta non si raddoppia. Se più entrate lo stesso giorno, prima le più scambiate.
15. **Copertura IWM**: a ogni entrata si compra IWM per il valore venduto, a ogni uscita si rivende IWM per il valore di oggi della posizione chiusa; l'ultima seduta della settimana si riporta al valore di tutte le vendite aperte.
16. **V3**: rendimento del titolo dalla chiusura precedente l'ora del deposito alla chiusura d'entrata, meno quello di IWM, sopra zero. Alla lettera: usa il prezzo d'entrata per decidere (un ordine in asta andrebbe mandato pochi minuti prima).
17. **Rimescolato**: stesse date d'entrata, titolo a caso fra quelli che quel giorno passano universo e regola 201, nella stessa fascia di scambi (2-10, 10-50, 50-250, oltre 250 milioni di dollari), senza fondi; uscita a 126 sedute o a fine serie (l'accordo di vendita è notizia della società vera).

## Dove sta ogni costo di `stock/README.md` (`conto.py`)
| Voce | Dove |
|---|---|
| Commissione 0 | nessuna riga di commissione |
| Tassa SEC 20,60 $ per milione venduto | `spese()`, ramo vendita |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `spese()`, ramo vendita |
| Registro degli scambi 0,000003 $ per azione | `spese()` |
| Asta: 0,0043 $ per azione per lato, senza scarto | `spese()` |
| Scarto 0,05% (azioni) e 0,02% (IWM) | ordini fuori asta: uscita per fine serie e chiusura forzata. Entrate, uscite e venerdì sono in asta (scarto 0). Accanto, solo informazione, lo scarto anche in asta |
| Prestito 3% sul valore vero, giorni di calendario su 360 | `simula()`; accanto 0%, 15%, senza i non facili di oggi |
| Dividendi pagati e incassati | prezzi corretti di tipo «tutto» (azioni e IWM) |
| Interessi sui contanti | `simula()`, sul conto meno i lunghi |
| Debito 6,75% sui lunghi oltre il conto, senza compenso dal ricavato | `simula()`; accanto il debito compensato |
| Margine dei corti e dei fondi (30%), chiusura forzata | `simula()` |
| Tetto del 200% all'apertura | `simula()` |
| Adesioni volontarie 100 $ | la prova non aderisce a offerte: non si applica |
| Quote intere allo scoperto | `simula()` |

## Aggiunta del 1 gennaio 2027, 02:17 (ora universale)
Controllo dei 50 non superato (20 annunci veri, minimo 40): prova fermata, nessun rendimento calcolato. Le letture sul conto qui sopra non sono mai state applicate. «Annuncio vero» = la società che deposita annuncia che sta cercando alternative per sé o (generoso) per un suo ramo, non una ripetizione.
