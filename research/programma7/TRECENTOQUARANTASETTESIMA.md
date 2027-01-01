# Prova 347 — chi compra in contanti contro chi compra a leva, fra le monete, a settimana (idea 402)

Regole scritte il 1° gennaio 2027 da strategy-scout (giro delle 08:17), **prima di ogni calcolo**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà
backtest-auditor. Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Fonte e perché
* Ragionamento nostro. Sulla stessa moneta ci sono due folle: chi compra a pronti paga in contanti e può tenere quanto vuole; chi compra il perpetuo lo fa a leva, paga il
  funding e prima o poi deve richiudere (per scelta o per forza). Una moneta in cui gli acquisti a mercato sono forti a pronti e deboli sul perpetuo è in mani solide; il caso
  opposto è una salita (o una tenuta) presa in prestito. Dall'altra parte c'è chi insegue con la leva senza guardare che cosa fanno i compratori veri.
* Studi vicini, nessuno prova questa differenza fra monete: Anastasopoulos, Gradojevic, Liu, Maynard e Tsiakas, «Order Flow and Cryptocurrency Returns»
  (https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5020002): il flusso degli ordini aiuta a prevedere. He, Manela, Ross e von Wachter, «Fundamentals of Perpetual
  Futures» (https://arxiv.org/abs/2212.06888): lo scarto fra contratto e pronti dipende dalla domanda di leva e dai limiti di chi fa arbitraggio.
* Contro: Szemerey e Szulyovszky 2026 (https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7780918, letto solo il riassunto della ricerca web) non trovano, sulle candele
  giornaliere, misure di flusso che prevedano i rendimenti divisi per la volatilità. Abbassa la stima.

## Parenti (solo nomi) e domanda diversa
Prova 300 (flusso degli ordini a pronti fra le monete), prova 20 e idea 10 (volume a pronti contro quello del perpetuo), prova 101 (volume del perpetuo su quello a pronti),
prova 63 (segnale con gli acquisti a mercato del perpetuo), prova 19 (premio del perpetuo). Qui la domanda è: conta **la differenza di direzione** fra gli acquisti a mercato
a pronti e quelli sul perpetuo, non il livello del flusso di uno dei due né la quantità scambiata?

## Dati e disponibilità
* Perpetui: `research/src/vault.py`, `pannello_sviluppo()` (`open`, `quote_volume`, `taker_buy_quote_volume`, `funding`).
* Pronti: candele giornaliere delle coppie in USDT da `data.binance.vision/data/spot/monthly/klines/` (colonne volume in USDT e acquisti a mercato in USDT), 2020-12 - 2024-12;
  controllato il 1° gennaio 2027 con richiesta piccola (SOLUSDT 2021: risponde). Il nome a pronti è quello del perpetuo senza il prefisso `1000` o `1000000`.
  Nessun file del 2025 o dopo si scarica.

## Universo
Ogni lunedì alle 00:00 UTC: i 100 perpetui con il volume medio in USDT più alto nei 30 giorni fino alla domenica (servono tutti i 30), tolti `non_monete`, stablecoin,
`BTCDOMUSDT`, `DEFIUSDT`; fra questi, quelli che hanno la coppia a pronti con tutti i giorni della finestra del segnale. Contati (solo conteggi, sulla lista delle coppie a
pronti di oggi, comprese quelle chiuse): in media 93 monete nel 2021 (minimo 74), 95 nel 2022, 98 nel 2023, 95 nel 2024.

## Segnale
Sulle N giornate fino alla domenica compresa (noto alle 00:00 del lunedì):
* `S` = 2 × (somma degli acquisti a mercato a pronti / somma del volume a pronti) − 1;
* `P` = lo stesso sul perpetuo;
* `D` = rango percentuale di `S` meno rango percentuale di `P`, dentro l'universo del lunedì (i ranghi mettono i due mercati sulla stessa scala).

## Entrata, uscita, quote, spese
* Lunedì all'apertura, a mercato. In acquisto il quinto con `D` più alto, in vendita il quinto con `D` più basso.
* Si tiene finché la moneta resta nel 40% dalla sua parte; i posti liberi vanno alle migliori fuori. Pesi uguali, 50% del capitale per lato (leva 1), riportati ai pesi ogni lunedì.
* Costi: 0,05% a mercato per lato più scarto 0,01% (BTC, ETH, SOL) o 0,02% (le altre); funding vero.
* Moneta che sparisce: si chiude all'ultimo prezzo.

## Versioni (tre, fisse)
* **A (la fissata)**: N = 7 giorni, deciso il lunedì.
* **B**: N = 28 giorni, deciso il lunedì.
* **C**: N = 7 giorni, deciso **ogni giorno** alle 00:00, stesse fasce (20% per entrare, 40% per restare).

## Cancelli prima dei rendimenti (scritti ora; se non passano, la prova si chiude come «doppione» senza calcolare)
Medie sui lunedì 2021-2024, versione A:
1. correlazione per rango fra `D` e `S` sotto 0,80 (altrimenti è la prova 300 con un altro nome);
2. contro F5 (segnale del funding di F5, letto dal suo codice senza aprirne i risultati): correlazione per rango in valore assoluto sotto 0,60 e monete in comune **sullo
   stesso lato** sotto il 50% (a caso circa 20%). Una correlazione molto negativa si dichiara: sarebbe F5 al contrario;
3. almeno 60 monete nell'universo ogni lunedì, e niente dati oltre il 31 dicembre 2024.

## Esame
Sviluppo dal 4 gennaio 2021 al 29 dicembre 2024, serie netta, `controlla_serie`. Verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`
(`research/programma6/asticella.py`): netto positivo, **ogni anno positivo**, t robusto da 3 (Newey e West, 4 settimane), probabilità che non sia fortuna da 0,80 sulla sola
serie della strategia. Si riportano tutte e tre le versioni.
Il 2018-2020 a pronti non si applica: servono i due mercati insieme e i perpetui allora non c'erano (o erano pochi).

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame passato e PASS del revisore, con lo stesso codice. Se più versioni passano si apre quella con il t più alto nello sviluppo, scritta prima di aprire
(A in caso di parità). Passa se: netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5 (conto composto). Solo allora il paper.

## Cosa la farebbe fallire
Il segnale è solo rumore di chi scambia a mercato nei due posti; il ricambio settimanale mangia il poco che c'è; gli arbitraggisti trasferiscono subito la pressione da un
mercato all'altro e la differenza non dice chi tiene.

## Stima
Probabilità di passare 10%. Se passa: 10-25 punti l'anno al 100% di esposizione.

## Cosa si consegna
`trecentoquarantasettesima.py` (con lo scarico a pronti), `RISULTATI_TRECENTOQUARANTASETTESIMA.md` (per versione e per anno: netto, lordo, spese, funding, t, probabilità,
entrate, durata media, quota vinte, peggiore discesa, i due lati separati, i cancelli), le tre versioni in `research/trials/`.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
1. Regole come scritte, con i tre cancelli prima dei rendimenti. Parente in più: prova 335 (il flusso degli acquisti a mercato di tutto il mercato, non fra le monete): domanda diversa.
2. Il giudizio è sul 2021-2024; un anno in perdita basta per il no.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
Cancelli passati (A, 2021-2024): somiglianza col flusso a pronti 0,561 (soglia 0,80); con il segnale di F5 −0,078 (soglia 0,60); monete sullo stesso lato di F5 18,2% (soglia 50%); monete ogni lunedì minimo 76, media 96.
1. Pannello con i giorni mancanti del 2022 riempiti (`pannello_pieno.sviluppo()`).
2. Universo: prima si tolgono gli esclusi, poi i 100 per volume medio (30 giorni sopra zero, apertura del lunedì), poi chi ha il pronti, senza sostituti; tutti i giorni della finestra con volume in tutti e due i mercati.
3. Stabili: USDC, BUSD, TUSD, USDP, FDUSD, DAI, EUR, GBP, UST e la lista della prova 30; oltre a `1000` e `1000000` si toglie anche il prefisso `1M`.
4. Posti: n/5 per lato, per difetto; resta chi è entro il 40%, al massimo n/5; a parità di differenza passa chi ha più volume.
5. Pesi: 50% diviso i posti; costi sulla differenza dal peso portato dai prezzi. In C, nei giorni diversi dal lunedì, si muovono solo uscite ed entrate.
6. Moneta sparita o a volume zero: chiusa all'ultima chiusura. 208 settimane da lunedì a lunedì, tutto chiuso il 30 dicembre 2024.
7. Cancello 2: quota delle posizioni della prova che F5, col suo universo, ha sullo stesso lato.
8. Lo scarico a pronti del 2025-2026 si aggiunge solo dopo un'apertura scritta, senza toccare segnale e conto.
9. Se si salva un file delle operazioni, il giorno d'uscita è la prima colonna (`tests/test_vault.py` controlla le date).
