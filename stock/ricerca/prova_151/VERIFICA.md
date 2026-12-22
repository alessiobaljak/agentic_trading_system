# Prova 151: controlli dei dati, scritti PRIMA di qualsiasi rendimento (22 dicembre 2026)
Fatti da chi calcola la prova: non è la revisione. Regole in `REGOLE.md` (salvate: `git status` pulito; la storia di git non è stata aperta).

## I tre controlli delle regole: passati tutti
| Controllo | Soglia | Esito | File |
|---|---|---|---|
| Salto contro Yahoo, 50 eventi a caso | 48 entro 0,5 punti | **48 su 50** (esattamente al limite) | `risultati/controllo_yahoo.csv` |
| Modulo della SEC nei giorni di risultati noti (prova 100), 50 a caso | 40 | **50 su 50** (3.602 eventi in comune, tutti col modulo) | `risultati/controllo_trimestrali.csv` |
| Società (CIK) trovata | 90% degli eventi | **98,8%** (per anno 97,0-99,9%) | `dati/eventi.csv.gz` |

* Le due differenze con Yahoo: OXY 31/3/2020 (5,3% contro 4,6%) e CZR 28/4/2020 (5,6% contro 13,9%: su Yahoo «CZR» è oggi un'altra società,
  Eldorado, mentre il nostro titolo è la vecchia Caesars). 3 eventi estratti non sono su Yahoo (società uscite) e sono stati saltati.
* **Limite del secondo controllo**: le date della prova 100 vengono anch'esse dalla SEC, quindi il controllo prova il legame simbolo → società e
  la finestra oraria, non la fonte. Controllo in più su 10 casi pubblici noti (META 2022 due volte, NFLX 2022 due volte, NVDA 2023, SNAP 2022,
  INTC 2024, TGT 2022, PYPL 2022, AAPL 2019): tutti col modulo.

## L'ora dei moduli (controllata prima di tutto)
`acceptanceDateTime` è in **UTC**, non in ora di New York:
* 28 pagine di singoli depositi (2016-2024, voce «Accepted» della SEC, in ora di New York): 28 su 28 uguali leggendo UTC, 0 su 28 leggendo il campo
  come ora di New York (`risultati/controllo_ora.csv`, `controllo_ora.py`);
* sui 64.582 moduli scaricati fino a quel momento, la data di deposito è incoerente nello 0,15% dei casi leggendo UTC e nel 50,6% leggendo
  New York (un modulo dopo le 17:30 prende la data del giorno dopo).

## Dati
* Universo: `prova_140` V1 (500 titoli al mese, società uscite comprese). 1.117.576 titoli-giorno; 25.390 salti di almeno il 4% con chiusura
  prima di almeno 5 $; 8 scartati come errore di dato (2 scorpori). Dal 2/2016: 25.382 eventi.
* Moduli: 1.278 CIK; con modulo il 28% sia dei salti in giù sia di quelli in su.
* Barre al minuto: 117 eventi senza una serie che torni con l'apertura giornaliera; 1.126 senza barra fra le 9:35 e le 9:40, di cui 962 senza
  nemmeno lo SPY (blocchi di tutto il mercato di marzo 2020). Per anno mancano 2,0% (2016), 0,1-1,1% negli altri, **12,0% nel 2020**.
  Nelle varianti: V1 972 su 8.877 eventi, V5 553 su 1.608 (**un terzo della V5 non è eseguibile alle 9:35**).

## Lo scarto alle 9:35 (informazione, non cambia il costo)
295 eventi a caso di V1, quotazioni SIP di 10 secondi: mezzo scarto medio **11,5 punti base alle 9:35** (mediana 7,9), 8,0 alle 10:00. Il costo
di entrata delle regole (2 × prova 30 alle 10:00) è in media **12,0**: quasi uguale alla misura, fascia per fascia (`risultati/scarto_misurato.csv`).

## CORREZIONE FATTA DOPO AVER VISTO I PRIMI RENDIMENTI: salti d'apertura falsi e doppioni
Chiesta dalla sessione principale (avviso arrivato dalla prova 149) quando le 6 varianti erano già state calcolate una volta. I controlli di sopra
**non** l'avevano preso: il campione di 50 contro Yahoo è passato, ma al limite, e non aveva estratto nessun salto grande. Le righe di prima
restano in `varianti.csv`; i numeri di prima in `risultati/misure_prima_della_correzione.json`. La scelta di cosa togliere non usa rendimenti.

* Controllati tutti i **56 salti oltre ±40%** (operazioni societarie entro 7 giorni, simboli precedenti e successivi, Yahoo:
  `risultati/salti_grandi.csv`) e i 6 salti minori in un giorno con un'operazione sul capitale. Nessun salto in su oltre il 40% è falso.
  Dove Yahoo non ha il titolo (per esempio LK, PACW, SI, NBIS, LNKD, RHT, SAGE) il salto è tenuto per vero sulla notizia ricordata, non controllata.
* **14 righe tolte come salti falsi** (scorpori, diritti, rapporto del certificato estero): BHVN 4/10/2022, DLPH 5/12/2017, NVS 9/4/2019,
  AA 1/11/2016, IAC e PPLI 1/7/2020, EQT 13/11/2018, TNL 1/6/2018, DB 21/3/2017, BTI 14/2/2017, UA 8/4/2016, TRI 27/11/2018, GSK 19/7/2022,
  XRX 3/1/2017.
* **37 righe tolte come doppioni** (trovate cercando i falsi): la stessa serie sotto due simboli nello stesso giorno (PPLI+IAC, ECA+OVV, SPRU+XL,
  DWDP+DD, XON+AQB). Vengono dall'universo della prova 140: **da segnalare anche lì**.
* Elenco completo: `risultati/eventi_falsi.csv` (`falsi.py`).
* Gli esempi dell'avviso (AVRO, NLNK, RPHM, ABIO, LINE) non sono fra gli eventi della 151.
* **Limite che resta**: uno scorporo sotto il 40% che Alpaca non registra affatto passa ancora come «crollo»; non l'ho cercato.
* Effetto: piccolo (V1 14,26% → 14,17% l'anno; V3 20,86% → 20,84%; nessun esito cambia).

## Verifiche del codice
`verifiche_prova151.py`: 15 su 15 (`risultati/verifiche.txt`): motore su un mercato finto a mano, tetto di 10, V1 riscritta in altro modo (scarto
sotto 1e-12), modulo ricontrollato su 400 eventi, 25 operazioni rifatte da Alpaca (25 uguali), nessuna data dal 2025.
