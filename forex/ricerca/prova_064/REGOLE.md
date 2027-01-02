# Prova 64: il giorno di un annuncio americano che segue un'asta del Tesoro, il dollaro scende (a eventi)

Scritte il 2 gennaio 2027, prima di ogni calcolo. Nessun rendimento di questa idea è stato guardato: sono stati contati solo i casi (calendario delle aste) e le spese.

## Perché dovrebbe funzionare
Quando il Tesoro americano vende titoli, i grandi intermediari si riempiono di carta e hanno meno spazio per prendersi altro rischio. Se il giorno dopo esce un dato importante, chi vuole coprire il rischio paga di più chi se lo prende: nello studio le valute estere salgono contro il dollaro già dalla notte asiatica e fino al pomeriggio di New York. Paga chi è costretto a scambiare attorno al dato con intermediari a corto di spazio.

Fonte: Ingomar Krohn e Rishi Vala (Banca del Canada), «Auctions, Announcements, and Abnormal Returns», aprile 2025, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5207418 . Nove valute, 2000-2023: nei giorni di annuncio che seguono un'asta +7,85 punti base contro dollaro, zero negli altri giorni di annuncio. **Lo studio stesso dice**: nel 2018-2023 solo +2,88 punti base, non distinguibili da zero.

Parente nel registro: forex 28. La domanda qui è diversa: non le riunioni della banca centrale, ma l'incrocio fra calendario delle aste e calendario dei dati.

## Cosa non è lo studio
Lo studio usa anche inflazione, prodotto interno e indagine sulle industrie, con le date di un calendario a pagamento. Qui si usano **solo gli annunci la cui data si calcola con una regola**, perché le date degli altri non sono state verificate come scaricabili. La prova risponde quindi a una domanda più stretta.

## Dati
* Aste: `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query`, gratis, senza chiave (controllato il 2 gennaio 2027). Campi `auction_date`, `announcemt_date`, `security_type`, `security_term`, `bid_to_cover_ratio`, `inflation_index_security`, `floating_rate`. Solo `security_type` Note e Bond, date 2015-2024 (il 2015 serve alla versione B). La data dell'asta è annunciata giorni prima.
* Prezzi a un minuto 2016-2024 (`forex/ricerca/dati.py`), spese `forex/ricerca/spese.py`. Dati in `forex/ricerca/dati/p064/`.

## Il calendario degli annunci (calcolato)
* **Sussidi di disoccupazione**: ogni giovedì; se è festa federale americana, il mercoledì.
* **Occupazione privata**: due giorni di calendario prima dell'occupazione del governo.
* **Occupazione del governo**: il terzo venerdì dopo il sabato che chiude la settimana che contiene il giorno 12 del mese prima (la domenica di quella settimana più 5 giorni più 21); se è festa federale, il giorno prima.
* **Fiducia dei consumatori**: l'ultimo martedì di ogni mese.
Feste: `pandas.tseries.holiday.USFederalHolidayCalendar`. Le date calcolate possono differire di qualche giorno da quelle vere (chiusure del governo, dicembre): si usa il calcolo così com'è, senza correggere a mano.

**Giorno valido D**: giorno di annuncio tale che il giorno lavorativo prima (lunedì-venerdì) ha almeno un'asta di titoli a cedola. Conteggio 2016-2024: **282 giorni** (27, 29, 26, 26, 30, 36, 37, 38, 33), di cui 231 con i sussidi, 40 con la fiducia, 9 con l'occupazione privata, 3 con quella del governo (un giorno può averne due).

## Gruppo, entrata e uscita
* **Gruppo deciso prima (le sette principali)**: si **compra la valuta estera contro dollaro**: compra EURUSD, GBPUSD, AUDUSD, NZDUSD; vende USDJPY, USDCHF, USDCAD. Scelte le sette e non le nove dello studio per le spese, prima di ogni rendimento.
* **Entrata**: alle **19:00 di New York** del giorno lavorativo prima di D (la domenica se D è lunedì), a mercato. Il segnale è noto da giorni.
* **Uscita**: alle **16:00 di New York** di D. Nessuna protezione, nessun obiettivo, **nessuna notte**: si entra e si esce nello stesso giorno di scambio, quindi niente interessi.
* Ogni posizione vale 4/7 del conto: **leva totale 4**.
* **Prezzo mancante**: si entra solo se c'è entro 5 minuti; si esce al primo prezzo dopo (se passano le 17:00 si conta la notte).
* Orari con l'ora legale di New York.

## Spese
Differenza fra acquisto e vendita all'ora in cui si compra (19:00 per chi compra; 16:00 per chiudere le vendite) e scarto su ogni ordine. Le 16:00 e le 19:00 non cadono nelle finestre con la spesa per 3. Media 2016-2024 fra le sette a queste ore: circa 2,3 punti base a giro.

## Versioni (al massimo tre)
* **A (fissata)**: tutti i giorni validi, 19:00 - 16:00.
* **B**: solo se almeno un'asta del giorno prima è andata male: rapporto domanda/offerta sotto la media delle 12 aste precedenti con la stessa scadenza (solo titoli nominali a tasso fisso, cioè `inflation_index_security` e `floating_rate` uguali a «No»; scadenza arrotondata all'anno intero più vicino). Noto dalle 13:05 di New York del giorno dell'asta. Lo studio trova l'effetto più forte con domanda debole.
* **C**: come A ma si esce alle **8:20 di New York** di D, prima dei dati (la parte dello studio chiamata corsa prima dell'annuncio).
Accanto, senza decidere: A sulle nove dello studio (con USDNOK e USDSEK); tutte le coppie con il dollaro fra le 48, ognuna da sola; A nei giorni di annuncio che **non** seguono un'asta (controllo: lo studio dice zero). Le coppie senza dollaro non hanno un perché e non si calcolano come gruppo.

## Il conto a mente
Circa 31 operazioni l'anno per posizione. Con la media dello studio (7,85 punti base) meno 2,3-3 di spese: circa 5 punti base netti × 31 × leva 4 = **circa 6% l'anno**. Con il 2018-2023 dello studio (2,88) si resta a zero. Rapporto guadagno/oscillazione stimato 0,5, t su nove anni circa 1,6. **Passare l'esame è molto improbabile (stima nostra: 3 su 100)**; si prova perché il dato (le aste) è nuovo e il meccanismo è scritto.
Come può chiudere in guadagno ogni anno: solo se l'effetto è tornato dopo il 2020, con il debito americano cresciuto e più aste grandi.

## L'esame
Sul 2016-2024, versione A: guadagno netto positivo dopo tutte le spese; nessun anno in perdita; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando solo A, B e C. Lo fa `forex/ricerca/esame.py`.
Accanto: mesi in guadagno su 100; perdita peggiore dentro il giorno; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (e il 15 gennaio 2015 se è un giorno valido); differenza doppia; quota del guadagno da una sola valuta; quanti giorni saltati per prezzo mancante.

## Il 2025-2026 (solo se passa e col sì del revisore)
Stesso codice e versione A: guadagno netto positivo, rapporto almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte, e media per giorno valido più alta che nei giorni di annuncio senza asta.

## Cosa la farebbe fallire
Media per operazione sotto le spese; nessuna differenza fra giorni con e senza asta; guadagno solo nel 2020; il fatto che mancano inflazione e prodotto interno può togliere la parte forte dell'effetto.
