# Due domande: NON si mandano (28 dicembre 2026)
**Il proprietario, 28 dicembre: «fai tu questi calcoli o queste prove senza e-mail».** Nessuna mail da scrivere, né lui né noi. La risposta di Alpaca c'è già nella sua documentazione, sezione «Order Handling Standards» di https://docs.alpaca.markets/us/docs/orders-at-alpaca : gli ordini a mercato arrivati prima delle 9:28 sono protetti al prezzo ufficiale d'apertura della borsa principale, anche se passano dagli intermediari («Any market orders received before 9:28 will be filled at the Nasdaq Official Opening Price»). Il testo qui sotto resta solo come memoria.

Servono a sapere se la strategia della notte può esistere con un conto vero e piccolo. Nessuna impegna a niente: né aprire conti, né versare soldi. Le mandi tu dal sito di ciascuno (assistenza o chat); qui c'è il testo da copiare.

## 1. Alpaca
> I have a commission-free account. If I send a market order (time in force: day) before 9:28 am ET, is it filled at the official opening auction price of the listing exchange, or at the bid/ask after the open? And is the Elite Smart Router plan available to residents of Switzerland?

**Cosa cambia**: se il prezzo è quello ufficiale d'apertura bastano 10.000 $ e nessuna commissione (47,3% e 29,2% l'anno sui dati passati); se è quello di mercato dopo l'apertura la strategia perde tutto (misura 198).

## 2. Charles Schwab
> I am a private individual resident in Switzerland. (1) Can a Schwab One International account use the Trader API – Individual? (2) Can it have margin and short easy-to-borrow US stocks? (3) Via the API, are MARKET_ON_CLOSE orders accepted for buys and short sales, and is there a true market-on-open order that executes in the primary exchange's opening auction? (4) Is the online commission $0 for these orders?

**Cosa cambia**: è l'unico altro intermediario trovato che potrebbe costare zero a ordine per chi abita in Svizzera. Il punto più debole sono le vendite allo scoperto: una fonte dice che non le dà a chi vive fuori dagli Stati Uniti. Anche senza nessun venduto la strategia batteva lo SPY sui dati passati (39,8% e 14,5% l'anno contro 13,5% e 11,9%, `revisioni/2026-12-26-prova-197.md`).

# Tutti gli intermediari guardati (27 dicembre 2026)
Costo di un ordine da 1.000 $ su un titolo da 40 $. Le caselle con «terzi» vengono da siti che non sono dell'intermediario.

| Intermediario | Residenti in Svizzera | Aste di apertura e chiusura da programma | Costo | Esito |
|---|---|---|---|---|
| Alpaca Elite | da chiedere | sì | 0,10 $, deposito 30.000 $ | la strada nota |
| Alpaca gratuito | sì | no (da chiedere il prezzo degli ordini in coda) | 0 | domanda 1 |
| Charles Schwab | sì, deposito minimo 0 $ ([terzi](https://investingintheweb.com/brokers/charles-schwab-switzerland/)) | chiusura sì; apertura dubbia ([libreria non ufficiale](https://schwab-py.readthedocs.io/en/latest/order-builder.html), [QuantConnect](https://www.quantconnect.com/docs/v2/cloud-platform/live-trading/brokerages/charles-schwab.md) dice sì) | 0 (terzi) | domanda 2 |
| Interactive Brokers | sì | sì | almeno 0,35 $ | regge da circa 50.000 $ (misura 202) |
| Lightspeed | esteri [ammessi](https://lightspeed.com/open-an-account), Svizzera non trovata | [sì](https://d31x4u3ydvpof.cloudfront.net/manuals/LS_Connect_API_User_Guide+v10.1.26.pdf) | [almeno 0,25 $](https://lightspeed.com/pricing-fees/stocks-etfs), [30.000 $](https://lightspeed.com/legal-disclosures) per il programma | riserva: Alpaca Elite costa meno |
| Lime Trading | non fra i [Paesi bloccati](https://int.lime.co/faq/) | [sì](https://docs.lime.co/trader/trading/) | [almeno 0,50 $](https://lime.co/pricing/) | più caro di Interactive Brokers |
| TradeStation | sì (terzi) | [sì](https://api.tradestation.com/docs/specification/) | 5 $ per gli esteri | troppo caro |
| Tradier, tastytrade | sì (terzi) | no ([1](https://docs.tradier.com/brokerage-api/trading/place-equity-order.md), [2](https://developer.tastytrade.com/openapi/orders.json)) | | niente aste |
| TradeZero | non trovato | [solo apertura](https://developer.tradezero.com/docs/documentation/trading) | | niente chiusura |
| Saxo, Swissquote | sì | non trovate | da 1 a 6 $ | troppo cari |
| Cobra, CenterPoint | esteri sì / non trovato | non trovate | canoni da 120 $ al mese in su | troppo cari |
| Firstrade, Webull, moomoo, Interactive Brokers Lite | no | | | non aperti a chi abita in Svizzera |

Non verificato: le pagine ufficiali di Schwab per chi vive fuori dagli Stati Uniti (il sito rifiuta la lettura automatica); le spese d'asta di Lightspeed; il listino estero ufficiale di TradeStation.
