# Prova 318: fermata al controllo del segnale (1 gennaio 2027, ora universale)

## Riepilogo
**La prova si ferma prima di ogni rendimento.** Le regole chiedono almeno 40 annunci veri su 50 eventi presi a caso: ne ho trovati **20** (12 sull'intera società, 8 su un solo ramo). Anche contando veri tutti i sei casi dubbi si arriva a 26. Nessun guadagno è stato calcolato: criterio, probabilità, t, anni in perdita e segnale rimescolato **non esistono**. Esame intero: **non eseguito** (non è un «no» sui dati di guadagno: il segnale, così come è definito, non coglie quello che la prova vuole studiare).

## La prova come è scritta
`REGOLE.md`: vendere allo scoperto chi annuncia che valuta alternative strategiche (cinque frasi nei comunicati 8-K), coperti con il fondo IWM; tre versioni (126 sedute, 63 sedute, solo chi è salito); prima del calcolo, controllo a mano di 50 eventi.

## Implementazione (non salvata in git)
`scarica.py` (SEC), `prezzi.py` (Alpaca, passo «minimi»), `eventi.py` (filtri, campione; il passo «accordi» **mai eseguito**), `conto.py` (**mai eseguito né provato**: non va considerato corretto). Dati in `stock/ricerca/dati/p318/` (15 MB). Letture in `AMBIGUITA.md`.

## I numeri del segnale
| Passo | Casi |
|---|---|
| Primi depositi dopo 365 giorni senza (dicembre 2015 - 2024) | 1.678 |
| Scartati: accordo già firmato (voce 1.01) | 561 |
| Scartati: prezzo sotto 5 $ | 329 |
| Scartati: senza serie di prezzi, o senza serie quel giorno, o prima dei prezzi | 211 + 69 + 4 |
| Scartati: scambi sotto 2 milioni | 87 |
| Scartati: valutazione conclusa / solo avvertenze / fondo o veicolo / calo del 10% per quattro sedute | 34 / 21 / 2 / 1 |
| **Restano** | **359** (329 società; 29-53 l'anno, contro i 100-150 previsti) |

Rimandati per la regola sul calo del 10%: 40 (fra i 359). Senza il minimo di Alpaca (usata la chiusura): 12 casi.

## Controllo a mano dei 50 (`campione50.csv`, con il giudizio riga per riga; estratto a caso con seme 318 fra i 359)
Letto il primo paragrafo valido di ogni evento (circa 430 caratteri intorno alla frase); per i casi negativi con altri paragrafi, ho guardato anche quelli (fino a tre). Il giudizio è mio, senza un secondo lettore.

| Esito | Casi |
|---|---|
| Vero, tutta la società | 12 |
| Vero, solo un ramo d'azienda (generoso: la tesi «la comprano» regge poco) | 8 |
| No: documento di una fusione già firmata, causa o conti pro forma | 12 |
| No: aggiornamento di una ricerca già annunciata o accenno | 7 |
| No: clausola di contratto (obbligazioni convertibili, riacquisti, patti) | 6 |
| No: altro (immobile, clienti della società, farmaco, divisione già venduta) | 5 |

Dubbi contati come «no» (Clorox, TiVo, Grace, Aegion, Forest City, Sonoco).

## Versioni provate
Zero eseguite. Le tre sono registrate in `varianti.csv` come «non eseguita: fermata al controllo del segnale». Risultati per versione e per anno, confronto con lo SPY, sensibilità: non esistono.

## Anomalie e possibili errori
1. **Alto, nelle regole**: le cinque frasi trovano spesso testi che non sono annunci (contratti finanziari, storia di una fusione, ripetizioni, rami d'azienda).
2. **Alto, nelle regole**: «primo documento dopo 365 giorni senza» non vuol dire «primo annuncio»: conta anche chi ripete con parole diverse un annuncio già fatto.
3. **Medio, nella versione 3 (da correggere prima di un'altra prova)**: decide con il prezzo di chiusura con cui compra; un ordine in asta va mandato prima.
4. **Medio, nelle regole**: le spese elencano lo scarto 0,05% ma tutti gli ordini sono in asta, dove le stesse regole dicono «senza scarto».
5. Il lavoro di scarico dalla SEC è stato fermato una volta dal limite di due ore ed è ripreso da dove era; una risposta 502 della SEC, riprovata.

## Versioni non previste che proporrei (non eseguite; servono regole nuove)
Evento = comunicato dove la **società stessa** annuncia di aver **avviato** la ricerca per **tutta la società** («board ... initiated / commenced a process to explore strategic alternatives» con «the Company», nel comunicato allegato); fuori: clausole di contratto, documenti di fusione, conti pro forma, «previously announced / continue», rami d'azienda. Stesso controllo dei 50 prima dei rendimenti. Con questo campione resterebbe circa un quarto degli eventi (12 su 50, cioè circa 10 l'anno): pochi per 25 posti al 4%, quindi anche il conto a mente va rifatto.

## Domande aperte
- Si scrive una prova nuova con il segnale stretto (circa 10 eventi l'anno), o si lascia perdere l'idea? Lo decide la sessione principale.

## Non verificato
Nessun rendimento; il codice di `conto.py`; il passo degli accordi di vendita; le aste; l'ora di accettazione letta come universale (non ricontrollata sulle pagine della SEC); i 1.319 casi scartati (non letti a mano).

## Letture delle regole
Tutte in `AMBIGUITA.md` (scritte prima di ogni calcolo).
