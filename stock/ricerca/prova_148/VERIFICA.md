# Prova 148: controllo dei dati, fatto prima di ogni rendimento (22 dicembre 2026)

Script: `scarica.py`, `scarica2.py`, `eventi.py`, `scarica3.py`, `lega.py`, `prezzi.py`, `controllo.py`. Dati in `dati/` (ignorati da git).

## Fonti
* Indici trimestrali di EDGAR 1996-2024; testo completo di 512 SC 13D; 1.750 N-CEN; «fails» 2015-2024 della prova 144; barre Alpaca.

## Date di deposito
* Ora di accettazione presa dall'intestazione di ogni modulo. Fra gli eventi: 118 dopo le 16, 47 prima delle 9:30 (per tutti si entra il
  giorno dopo).
* 2 eventi (FDEU 2022, KTF 2023) hanno l'accettazione dopo la data dell'indice (1-4 giorni): si usa l'accettazione, più tarda.

## Legame fra modulo e simbolo
| Passo | Numero |
|---|---|
| Moduli su fondi chiusi registrati (soggetto) | 492 (315 comuni, 133 privilegiate o note, 44 titolo illeggibile) |
| Eventi (comuni, uno ogni 252 sedute) | 298 |
| di cui mai quotati | 49 |
| Ammissibili | 249 |
| Legati e confermati sul prezzo | **237** (95,2% degli ammissibili; **79,5% di tutti i 298**) |
| Senza prezzo di conferma / senza barra all'ingresso / senza simbolo fra gli ammissibili | 4 / 1 / 7 |

* Per anno (legati/ammissibili): 2016 18/23, 2017 30/32, 2018 10/10, 2019 27/27, 2020 24/25, 2021 7/8, 2022 20/20, 2023 61/62, 2024 40/42.
* Errore trovato e corretto qui (prima dei rendimenti): nel 13D di Saba su MYN la pagina ripete il CUSIP di un altro fondo (KTF); ora vale
  il CUSIP scritto subito prima di «(CUSIP Number)». Cambia solo quell'evento.
* Nomi modulo / «fails» poco somiglianti (11): tutti abbreviazioni (MRG STLY, MUNIYLD...) tranne quello sopra.
* Nessun buco di oltre 20 sedute nelle 126 dopo l'ingresso.

## Fondi usciti
65 degli eventi legati sono su fondi la cui serie finisce prima del 31/12/2024; 9 finiscono dentro le 126 sedute (si vende all'ultimo
prezzo). I fondi spariti ci sono. Limite: chi non ha mai avuto consegne fallite non ha simbolo.

## Distribuzioni e chiusure: Alpaca contro Yahoo
* Yahoo ha 105 dei 202 fondi (in pratica i sopravvissuti): **gli usciti non si possono controllare**.
* 822 anni-fondo confrontabili: distribuzione media annua Alpaca 7,47%, Yahoo 7,65%. Differenze oltre 1 punto: 38; 24 con Alpaca più bassa
  (mancano distribuzioni straordinarie di fine anno: per esempio TDF 2017, TWN 2019, PEO 2016-2018; anche i frazionamenti del 2020 di SRV e
  TYG cadono qui e non sono errori), 14 con Alpaca più alta (Yahoo ne manca: ADX, GAM, GRF).
* 50 anni-fondo con chiusure diverse di oltre il 2%: frazionamenti inversi (Yahoo li riporta indietro, Alpaca grezzo no), diritti di
  opzione (AVK, RIV) e il simbolo BNY riusato su Yahoo. La conferma sul prezzo dei «fails» di quegli eventi è passata.
* Salti oltre il 25% in un giorno dentro le finestre: solo TLI e OCCI il 18/3/2020 (mercato di marzo 2020).

## Giudizio
Il dato regge per il calcolo. L'errore noto (distribuzioni mancanti su Alpaca) va contro la strategia ed è di circa 0,2 punti l'anno sul
fondo medio; accanto si rifà la V1 con i prezzi di Yahoo dove ci sono. **Punto debole dichiarato**: la copertura supera l'80% solo perché i
mai quotati sono fuori dal denominatore (`AMBIGUITA.md` punto 6).
