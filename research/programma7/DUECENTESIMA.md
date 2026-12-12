# Prova 200 (CH) — i perpetui annunciati in chiusura, con le date vere e i file giornalieri pubblici

Regole di strategy-scout del 12 dicembre 2026 (sera), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (sera), **scritte prima di ogni calcolo**; il numero lo assegna la sessione principale. La esegue strategy-researcher
(prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **La prova 71 (G13) non ha risposto**: solo 7 eventi usabili su 55 contratti (72 annunci, 32 senza sigle nel titolo, per 44 contratti le candele scaricate non mostravano
  la chiusura entro 21 giorni): −13,19% a evento (p 0,91), senza l'uscita +0,82%. Il registro dice «la prova dice poco: servono le date di chiusura vere (testo degli annunci)».
  Qui si rifà con quelle.
* **Chi perde dall'altra parte**: quando Binance annuncia la chiusura di un perpetuo i market maker si ritirano, i grandi chiudono e i piccoli restano con un contratto
  che sparisce a prezzo di regolamento: ogni ora in più c'è meno gente a comprare. Per questo l'ultimo tratto è il più mosso, in genere al ribasso; il rischio opposto
  è lo squeeze degli short affollati (G13 lo temeva).
* **Non è già provata con i dati giusti**: `--cerca delist` 0 righe; 71 (G13, 7 eventi) e 165 (PC, prevede le chiusure prima dell'annuncio: altro evento e altro momento).
  Nota di PC: 87 chiusure annunciate da maggio-giugno 2024 a ottobre 2026; **fino al 31 dicembre 2024 ne restano solo i pochi mesi del 2024**: al cancello 0 si dice il numero
  vero (stima: 20-35). Per questo **la prova ha pochi casi per costruzione** e il suo valore principale è fissare un'ipotesi che poi si misura in avanti (il paper a eventi può
  prendere gli annunci nuovi senza costo).
* **Stima onesta**: se riesce, +6% a evento (nelle ore finali), 30 eventi l'anno, 5% del conto a operazione: **+9 punti l'anno (+90 USDT su 1.000)**; per operazione +4-8%.
  **Probabilità 0,05** (G13 fatta male; poco campione; il perpetuo delle monete che muoiono costa spesso un funding negativo a chi è short). **Atteso circa 4 USDT**.

## Periodo di sviluppo e periodo chiuso
* **Sviluppo: annunci fino al 31 dicembre 2024 la cui chiusura cade entro il 31 dicembre 2024** (gli altri si scartano e si dice quanti). Dal 1° gennaio 2025 periodo chiuso
  (`research/VAULT.md`): per passare lì media positiva dopo i costi e almeno metà dello sviluppo; con pochi casi l'apertura vale solo se lo sviluppo ha almeno 30 eventi.

## Dati (già disponibili o da scaricare, nessun costo)
* Titoli degli annunci: `research/data/annunci` (`programma6/scarico_annunci.py`, sezione «Delisting»; le righe «Binance Futures Will Delist … on AAAA-MM-GG …» hanno la data e
  l'ora di chiusura **nel titolo**; per quelle senza sigle nel titolo, il testo dell'articolo si legge dal sito pubblico: stessa pagina di `scarico_annunci`, solo gli
  articoli delle chiusure dei future, e si scrive quanti sono).
* Candele di contratti chiusi: i file giornalieri e orari di `data.binance.vision` (pubblici, senza registrazione) coprono anche i contratti già chiusi; sono quelli che nella 71
  mancavano. Se per un contratto la candela dell'ora dell'entrata non c'è, l'evento resta fuori e si conta.
* Cancello 0: quanti annunci, quanti con sigla, quanti con data di chiusura letta, quanti con candele, quanti eventi per anno e per mese fino al 31 dicembre 2024. **Se gli eventi
  usabili sono meno di 25, la prova si ferma e si scrive «inconcludente, solo in avanti».**

## La regola (fissata)
* Evento: ogni perpetuo USDT di cui Binance annuncia la chiusura, con la data e l'ora di chiusura lette dal titolo o dal testo; tra annuncio e chiusura almeno 6 ore. Non
  Bitcoin né Ether. Un evento per contratto.
* **Entrata**: all'apertura della prima ora piena che comincia dopo l'annuncio. **Uscita**: A un'ora prima della chiusura; B 24 ore prima della chiusura (o A se mancano meno di 24 ore). Short la moneta
  e long il Bitcoin per lo stesso valore; uscita anticipata a +30% contro (massimo orario, come N3). Costi 0,05% a mercato, scarto 0,02% (0,01% sul Bitcoin), funding vero.
* Le 2 varianti sono A e B; nessun'altra.

## Esame (con pochi casi, scritto prima)
* Media a evento > 0 con p ≤ 0,01 diviso il numero di prove a eventi (lo scrive la sessione principale), bootstrap sulle settimane dell'annuncio, positiva nelle due metà e senza
  i 3 migliori (con meno di 60 eventi si usano 3, non 5).
* **Con pochi casi**: si riportano anche il test dei segni (quanti eventi su quanti sono positivi; serve almeno il 65% e p ≤ 0,05 a una coda), l'intervallo al 95% della media, e il
  confronto con **lo stesso contratto in un'ora di entrata a caso nei 60 giorni prima dell'annuncio** (stessa tenuta). Se gli eventi sono tra 25 e 59, l'esito massimo possibile è
  «promettente: da misurare in avanti», mai «valida».
* **Promettente solo se** media > +3% dopo i costi, test dei segni passato, senza i 3 migliori positiva e il guadagno non viene solo dall'uscita a +30% (si guarda anche la versione senza uscita, descrittiva).

## Conto delle prove
Famiglia «chiusure di Binance» (con 71 e 165), 2 varianti: +2; la sessione principale conferma.

## Cosa si consegna
`research/programma7/<nome>.py`, `RISULTATI_<NOME>.md`, `risultati_<nome>/` (eventi_A.csv, eventi_B.csv, `cancello0.json`), varianti in `research/trials/`. A schermo al massimo 20 righe.
Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`200: CH: i perpetui annunciati in chiusura con le date vere: short la moneta (long il Bitcoin) dall'ora dopo l'annuncio fino a 1 ora (A) o 24 ore (B) prima della chiusura, uscita a +30%; sviluppo fino al 31 dicembre 2024.`
