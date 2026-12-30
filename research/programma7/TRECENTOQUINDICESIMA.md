# Prova 315 — ordine in attesa attorno al pagamento del funding, quando il funding è estremo (idea 348)

Regole scritte il 30 dicembre 2026 da strategy-scout, su richiesta del proprietario del 29 dicembre («questa idea degli ordini sotto XX ore mi piaceva, cercane altre così»),
**prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non guarda i
risultati di altre.

## Perché
* Al regolamento paga chi è dal lato affollato. Con un funding molto alto, chi paga ha un motivo preciso per uscire **prima** (e accettare un prezzo peggiore fino a quanto
  risparmia), e chi ha preso posizione solo per incassare ha un motivo per uscire **subito dopo**. Tutti e due hanno fretta e un orario fisso: noi aspettiamo con un ordine limite
  e torniamo indietro quando la spinta finisce.
* Perché «estremo» vuol dire almeno 0,10% per regolamento: uscire e rientrare a mercato costa 0,05% + 0,05%. Sotto questa soglia scappare non conviene.
* Chi può avere ragione contro di noi: il funding estremo arriva insieme a movimenti forti e a notizie, e l'ordine si riempie proprio quando il prezzo continua.

## Parenti (solo nomi) e domanda diversa
Prove 201, 26, 198, 312, 58, 60; idee 330, 331, 349. Domanda nuova: **nell'ora prima o dopo il regolamento, un ordine limite lontano dal prezzo viene riempito da chi ha fretta,
e il prezzo torna indietro?** Non si sta in posizione per incassare il funding.

## Dati, periodo, universo
* Sviluppo **1° gennaio 2021 - 31 dicembre 2024**. Nessun file con date dal 2025 si scarica né si legge.
* Universo e volatilità: `research/src/vault.py`, `pannello_sviluppo()`. Il giorno del regolamento, le **100 monete** con il volume mediano in USDT più alto nei 30 giorni prima
  (tutti e 30 con volume sopra zero). Escluse `BTCDOMUSDT`, `DEFIUSDT`, le monete stabili (USDC, BUSD, TUSD, FDUSD, USDP) e ciò che il pannello toglie già come non monete.
  I rilanci seguono `seconda.simbolo_base`. Le monete tolte dal listino restano.
* Regolamenti (ora e tasso): `research.programma6.seconda._regolamenti(base, api=False)`, solo archivio mensile.
* Candele da 1 minuto dei perpetui: file **giornalieri** pubblici di `data.binance.vision`, solo per le coppie moneta-giorno con un evento (e il giorno prima o dopo se la
  finestra passa la mezzanotte). Li scarica il codice della prova in `research/data/p315`; non si usa `research/src/dati.py` e non si toccano le cartelle esistenti.
* `s` = deviazione standard dei rendimenti logaritmici giornalieri di chiusura dei 30 giorni prima del giorno dell'evento, divisa per radice di 24 (un'ora normale).

## Evento e ordine
`T` = ora del regolamento. `F_prima` = tasso del regolamento precedente della stessa moneta (già pagato, quindi noto). `F_T` = tasso pagato a `T` (noto solo a `T`).
Distanza `d = |F| + s`: un'ora normale non deve riempirci; serve un'ora normale più quello che chi scappa è disposto a perdere. `P0` = chiusura del minuto di riferimento.

| | A (prima, si tiene oltre il pagamento) | B (dopo) | C (prima, si chiude prima del pagamento) |
|---|---|---|---|
| Evento | `\|F_prima\|` ≥ 0,10% | `\|F_T\|` ≥ 0,10% | come A |
| `F` in `d` | `F_prima` | `F_T` | `F_prima` |
| `P0` | chiusura del minuto che finisce a T−60 | chiusura del minuto che finisce a T | come A |
| Ordine attivo | da T−60 a T | da T+1 minuto a T+60 | da T−60 a T−5 |
| Funding positivo | compra a `P0×(1−d)` | vende allo scoperto a `P0×(1+d)` | compra a `P0×(1−d)` |
| Funding negativo | vende allo scoperto a `P0×(1+d)` | compra a `P0×(1−d)` | vende allo scoperto a `P0×(1+d)` |
| Uscita a tempo (a mercato) | T+60 | T+120 | T−3 minuti |

Perché questi tempi: la fuga e il rientro sono nell'ora accanto al pagamento; C chiude a T−3 perché anche con un minuto di ritardo non paghi il funding.

## Uscita (uguale nelle tre)
* **Obiettivo**: ordine limite al prezzo `P0` (si torna dov'era il prezzo), contato **al livello**, mai a un'apertura più favorevole; riempito solo se il prezzo passa oltre.
* **Stop a mercato** a distanza `d` oltre il prezzo d'entrata, con scarto; se il minuto apre già oltre lo stop, al prezzo d'apertura.
* **A tempo**: all'apertura del minuto che comincia all'ora scritta sopra.

## Regole del minuto (senza interpretare)
* Entrata riempita solo se il minimo (compra) passa **sotto** il livello, o il massimo (vende) **sopra**; al livello, anche se il minuto apre già oltre.
* Nel minuto d'entrata vale lo stop (se il minimo o massimo lo raggiunge, è preso), **non** l'obiettivo. Dopo, se in un minuto ci sono stop e obiettivo, vale lo stop.
* Un solo ordine per moneta e per regolamento. Minuto mancante o senza volume: nessun riempimento; se mancano i dati dell'evento, evento saltato e contato.
* Le finestre finiscono il 31 dicembre 2024 alle 23:59: oltre, niente.

## Dimensione (conto da 1.000 USDT)
Ogni ordine vale il **20% del capitale del momento** (200 USDT all'inizio; minimo di BTC 100 e di ETH 20 rispettati). Per lo stesso `T` al massimo **5 ordini**, quelli con
`|F|` più alto (a parità, volume più alto): anche se si riempiono tutti, l'esposizione è al massimo 1 volta il capitale. Ordine sotto il minimo di Binance: non si manda, si conta.

## Costi
Ordine limite 0,02% senza scarto. A mercato (stop e uscita a tempo) 0,05% più scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre. **Funding vero**: in A, se la posizione è
aperta a `T`, si paga o incassa `F_T` sul valore della posizione; B e C non attraversano nessun regolamento (B: se la moneta ne ha uno prima di T+120, si conta).

## Controlli scritti prima
1. **Un minuto di ritardo** in tutte le nostre azioni: ordine attivo un minuto dopo, obiettivo e stop attivi dal secondo minuto dopo quello del riempimento, cancellazione e
   uscita a tempo un minuto dopo. Si riporta accanto, per le tre.
2. **Riempimento severo**: entrata e obiettivo contati solo se il prezzo passa oltre il livello di almeno lo 0,05%.
3. **Riferimento senza funding**: stesse regole, stesse monete e distanze, un'ora che non è di regolamento (tutto spostato di 2 ore più tardi). Dice se il guadagno viene dal
   pagamento o da un qualsiasi ordine lontano. Non è una variante e non entra nell'esame.
4. Divisione dei risultati per funding positivo e negativo e per lato comprato e venduto (solo descrittiva).
5. Cancello: conteggi uguali a quelli sotto (scarto ammesso 1%, spiegato); eventi senza candele al minuto non oltre il 5% per anno, altrimenti ci si ferma.

## Casi contati (solo conteggi, nessun prezzo dopo l'evento)
| anno | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A e C: eventi (`\|F_prima\|` ≥ 0,10%) | 12.287 | 1.414 | 1.114 | 1.080 |
| A e C: ordini con il tetto di 5 per regolamento | 2.091 | 1.283 | 1.113 | 831 |
| B: ordini con il tetto | 2.087 | 1.277 | 1.105 | 810 |
| di cui eventi (senza tetto) con funding positivo, A e C | 11.259 | 4 | 20 | 504 |

Quanti ordini si riempiano **non è contato** (serve guardare i prezzi dopo). Il 2021 è quasi tutto funding positivo, il 2022-2023 quasi tutto negativo: i due lati si vedono
in anni diversi.

## Esame
Serie giornaliera netta del conto, `controlla_serie`; settimane dal 4 gennaio 2021 al 29 dicembre 2024. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non
sia fortuna da 0,80 sulla sola serie della strategia. Si riportano tutte e tre. I numeri che leggono serie di altre prove non si guardano.

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame superato e PASS del revisore, con lo stesso codice. Variante: quella passata (se più di una, il t più alto nello sviluppo, scritta prima di aprire).
Passa con netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentoquindicesima.py`, `RISULTATI_TRECENTOQUINDICESIMA.md` (per variante e per anno: netto, lordo, spese, funding, ordini messi e riempiti, durata media, quota vinte,
vincita e perdita medie, uscite per tipo, perdite peggiori, discesa più grande, i controlli), le tre varianti in `research/trials/`.

## Cosa non si guarda
Risultati di altre prove, registro (tranne i nomi), diario, leve, misure in avanti; niente dal 2025. Le soglie (0,10%, `d`, tempi) non si ritoccano dopo aver visto i numeri.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti e senza prezzi dopo l'evento; scelte adottate dalla sessione principale prima del calcolo. Dove correggono il testo sopra, valgono queste.

1. **Giorno dell'evento (corregge un errore che guardava avanti)**: in A e C universo, volume e `s` si prendono dal giorno in cui cade **T-60**, non dal giorno di `T` (con `T` alle 00:00 la giornata prima non è ancora chiusa quando si manda
   l'ordine). B resta sul giorno di `T`. Conteggi di A e C con questa regola: eventi 12.269 / 1.406 / 1.108 / 1.073, ordini con il tetto 2.091 / 1.275 / 1.107 / 824; il cancello dell'1% si misura su questi. Per B valgono quelli scritti sopra.
2. **Regolamento precedente**: la riga prima nell'archivio della stessa moneta, con l'ora arrotondata (scarto massimo visto 47 millesimi). Un tasso con `T` dal 2025 si scarta. I caricatori ufficiali possono leggere un file intero e tagliare
   il 2025 in memoria, come fanno già. L'ordine delle 23:00 del 31 dicembre 2020 per il regolamento delle 00:00 si tiene. Gli intervalli presenti sono di 8, 4, 2 e (due casi) 6 ore, mai di 1 ora: le finestre della stessa moneta non si accavallano.
3. **Finestre** per minuto di apertura: A da T-60 a T-1; B da T+1 a T+59; C da T-60 a T-6.
4. `s`: 30 rendimenti fino all'ultimo giorno chiuso prima del giorno dell'evento; se ne manca uno, evento saltato e contato, **non sostituito** nel tetto dei 5. Lo stesso se manca il file o il minuto di `P0`.
5. **Capitale del momento**: solo il guadagno chiuso (spese e funding compresi), letto quando si manda l'ordine, dopo le uscite dello stesso minuto; le posizioni aperte non contano.
6. **Ordine delle azioni nel minuto**: uscita a tempo all'apertura; nuovi ordini; stop; obiettivo; entrate (nel minuto d'entrata solo lo stop). Se all'uscita a tempo il minuto apre già oltre `P0`, si conta l'obiettivo **al livello `P0`**, ordine limite.
7. **Stop**: comprato `E×(1-d)`, venduto `E×(1+d)`, con `E` prezzo d'entrata; raggiunto basta. Se il minuto d'entrata apre già oltre lo stop, entrata al livello e uscita all'apertura.
8. **Un minuto di ritardo**: ordini attivi A da T-59 a T, B da T+2 a T+60, C da T-59 a T-5; con `m` minuto d'entrata, stop e obiettivo attivi da `m+2`; uscite a tempo a T+61, T+121, T-2. In A l'ordine riempito nel minuto `T` non attraversa il regolamento.
9. **Riempimento severo**: entrata e obiettivo contati solo se il prezzo supera il livello di almeno lo 0,05%, al prezzo del livello; stop invariato.
10. **Riferimento** spostato di 2 ore: stesse monete, `F` e `s`; le monete con regolamenti ogni 2 ore si tolgono dal riferimento e si contano.
11. **Funding**: in A si paga o incassa `F_T` sul valore all'apertura del minuto `T`, se l'entrata è prima di `T` e la posizione è ancora aperta. In B e nel riferimento ogni regolamento attraversato si paga o incassa e si conta.
12. **Minimi di Binance**: BTC 100, ETH 20, le altre 5 USDT; prezzi e quantità senza arrotondamento (i passi storici non sono nei dati: si dichiara). Ordine sotto il minimo: contato, non sostituito.
13. Minuto mancante o senza volume: niente riempimenti; l'uscita a tempo va al primo minuto con volume dopo, o all'ultima chiusura se non ce n'è più. Alle 23:59 del 31 dicembre 2024 si chiude tutto.
14. **Serie**: guadagno nel giorno di uscita diviso per il capitale a inizio giorno; settimana composta; settimane senza operazioni a zero. Di `esame` si legge solo `in_vigore` della candidata.
15. `P0`: chiusura del minuto T-61 (A e C) o T-1 (B), cioè l'ultimo scambio prima del confine; l'ordine parte dopo.

File attesi: 4.896 coppie moneta-giorno (222 monete), 264 MB circa; mancano solo `1000BTTCUSDT` 2022-04-12 e `DOTECOUSDT` 2021-02-20.
