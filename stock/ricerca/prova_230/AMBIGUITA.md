# Prova 230: ambiguità chiuse prima di ogni rendimento
Scritte il 2026-12-30 12:49 UTC, prima di scaricare i 13F, di costruire il legame e di calcolare qualunque rendimento. Nessuna cambia la domanda.
Le regole nominano le prove parenti senza numeri e del 2025-2026 dicono solo il criterio futuro: si procede.

## Letture scelte
1. **Calendario**: segnali all'ultima seduta dei mesi gennaio 2016 - novembre 2024; il primo acquisto è il 1° febbraio 2016. Il segnale di dicembre 2024 entrerebbe nel 2025: non si fa. La serie e lo SPY coprono gli stessi giorni, dal giorno dopo il primo acquisto al 31/12/2024 (l'ultima posizione si valuta alla chiusura del 31/12/2024, senza venderla).
2. **r**: la frase «chiusura della penultima seduta compresa nel dato: il prezzo usato è quello delle 15:45» si legge così: r = prezzo delle 15:45 dell'ultima seduta del mese / chiusura di 21 sedute prima - 1 (nelle mezze giornate, 15 minuti prima della chiusura). Si usa la barra al minuto che finisce alle 15:45; se manca, l'ultima della mezz'ora precedente. c usa le r delle collegate, con la stessa definizione.
3. **Universo**: «scambi in dollari nei 63 giorni prima» = somma di prezzo medio x volume delle ultime 63 sedute fino all'ultima del mese compresa; prezzo almeno 5 $ = chiusura non aggiustata dell'ultima seduta. Servono almeno 40 sedute con scambi.
4. **Azioni ordinarie americane**: fuori fondi quotati e trust di fondi (dal nome: ETF, ETN, FUND, ISHARES, SPDR, PROSHARES, DIREXION, INVESCO, VANGUARD, ecc.), certificati di deposito esteri (ADR, ADS) e le società che presentano 20-F o 40-F. Le società con sede legale estera che presentano 10-K restano.
5. **asof**: per le barre di un anno di segnali si usa asof = 31 dicembre di quell'anno (cambia solo il nome sotto cui Alpaca dà la serie); le serie identiche sotto due simboli si contano una volta.
6. **Simbolo -> CUSIP**: dai file dei mancati recapiti della SEC 2015-2024 già in casa (prova_144/dati/ftd, sono dati), l'ultimo CUSIP visto per quel simbolo nei 12 mesi fino al segnale; se manca, il primo nei 3 mesi dopo (serve solo a identificare il titolo, non è un dato del segnale).
7. **Settore SIC**: codice dell'ultimo bilancio noto al giorno del segnale (ricerca/dati/conti), società presa con legame.py. Se il codice di uno dei due manca, la coppia non si esclude; la quota si riporta.
8. **Ultimo deposito noto** di un gestore: il trimestre più recente fra i depositi con FILING_DATE non oltre il giorno del segnale, purché finito da non più di 140 giorni (un gestore che non deposita più esce). Le correzioni «RESTATEMENT» sostituiscono, le «NEW HOLDINGS» si aggiungono, ciascuna solo dalla sua data.
9. **Unità del valore**: depositi prima del 3 gennaio 2023 in migliaia, dopo in dollari. Si controlla deposito per deposito il prezzo implicito (valore/quote) contro la mediana degli altri sullo stesso titolo e trimestre: chi è fuori di circa 1000 volte si riporta nell'unità giusta (il numero è scritto sotto).
10. **Collegate**: solo titoli dell'universo del mese, mai sé stessa; al massimo 30, con legame maggiore di zero.
11. **«Terzo»**: parte intera di n/3 fra i titoli che hanno sia r sia c.
12. **Versione C**: «in vendita» = somma(quote ultimo trimestre x prezzo di fine trimestre prima) / somma(quote del trimestre prima x stesso prezzo) - 1 <= -10%, sui titoli dell'universo del mese, quote rese confrontabili per i frazionamenti; serve il deposito del trimestre prima. Numeratore e denominatore del legame solo su questi gestori.
13. **Pesi**: parti uguali ripristinate ogni mese all'asta di chiusura del primo giorno. Un titolo senza prezzo quel giorno non si compra e la sua parte va agli altri. Se un titolo smette di avere barre durante il mese resta all'ultimo prezzo fino al cambio (i casi si contano).
14. **Rimescolato**: in ogni mese si permutano a caso i panieri fra i titoli (nessuno riceve il suo); 100 giri, seme 230.
15. **B**: quote intere allo scoperto = parte intera di (50% del conto del giorno / 50) / prezzo non aggiustato; la parte non aperta resta vuota. Lunghi frazionabili. Debito = lunghi oltre il 100% del conto, 6,75% l'anno su 360 giorni di calendario.
16. **Anni in perdita**: l'esame somma i rendimenti giornalieri oltre gli interessi; accanto, per anno, conto composto diviso interessi composti - 1.

## Dove sta ogni costo di stock/README.md (tutto in conto.py)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | niente |
| Tassa SEC 20,60 $ per milione venduto | ogni vendita (e apertura di un corto), tutte le versioni, anche per gli anni prima del 2026 |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 per ordine | ogni vendita |
| Commissione d'asta 0,0043 $ per azione per lato | ogni acquisto e vendita |
| Scarto e slittamento | 0: tutti gli ordini sono in asta di chiusura, prezzo d'asta vero (v2/stocks/auctions) |
| Prestito titoli 3% l'anno | corti di B, ogni giorno |
| Dividendi | dentro i prezzi aggiustati «all»: i lunghi li incassano, i corti li pagano |
| Debito 6,75% l'anno su 360 | B, lunghi oltre il 100%; il ricavato dei corti non lo riduce (accanto, solo informazione, la B col debito compensato) |
| Margine dei corti e dei lunghi | B, controllo ogni giorno; chiusura forzata se sotto il minimo |
| Corti: niente fondi | universo senza fondi. Il segno di prestabilità storico non c'è: non verificato |
| Quote intere allo scoperto | B, lettura 15 |
| Interessi sui contanti | contanti= nell'esame (FRED DTB3) |

## Aggiunte dopo aver visto i dati, prima di ogni rendimento (2026-12-30 13:48 UTC)
17. **Primo segnale** (fine gennaio 2016): le barre di Alpaca cominciano il 4/1/2016 (provato: niente nel 2015). Per quel mese gli scambi usano le 19 sedute disponibili (almeno 19 invece di 40) e r parte dalla chiusura del 4/1/2016.
18. **Fondi, certificati esteri, accomandite**: oltre ai nomi dei «fails», il nome e la classe più frequenti scritti nei 13F per quel CUSIP. Si escludono anche le quote di società in accomandita quotate (MLP), che non sono azioni ordinarie.
19. **Società senza numero SEC**: oltre a legame.py, abbinamento per nome ai bilanci. A mano (fatti noti sul tipo di deposito, non sui prezzi), perché depositano 20-F o 40-F e il nome non si abbina: CHKP MBLY DB FVRR ZIM EBON SOLO BLDP MGA CM CNI SLW FNV BAM CRH HUT GG.
20. **CUSIP di un titolo**: nel mese valgono tutti i CUSIP che il simbolo ha avuto nei «fails» negli ultimi 180 giorni (un cambio di CUSIP fra la fine del trimestre e il segnale non perde le posizioni).
21. **Frazionamenti nella C**: rapporto fra chiusure grezze e aggiustate per i soli frazionamenti («split») di Alpaca alle due fine trimestre.

## Aggiunta (2026-12-30 14:09 UTC, prima di ogni rendimento)
21 bis. Per le fine trimestre del 2015 (servono solo alla C nei primi mesi del 2016) Alpaca non ha né barre né frazionamenti: il «prezzo di prima» è il prezzo implicito mediano nei 13F (valore/quote) e il frazionamento si riconosce dalla mediana, fra i gestori, del rapporto delle quote fra i due trimestri (conta solo se si scosta da 1 di oltre il 40%). Dal 2016 barre Alpaca, come in 21.
