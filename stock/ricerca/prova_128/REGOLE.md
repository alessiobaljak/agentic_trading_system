# Prova 128: gli acquisti dei dirigenti con i soldi propri, sopra lo SPY (dati OpenInsider), regole scritte prima del calcolo, 22 dicembre 2026

## Perché
Dato mai usato: la prova 24 ha le regole ma non è mai stata eseguita (la SEC blocca lo scarico). Studi: Lakonishok e Lee 2001 (*RFS*); Jeng, Metrick e Zeckhauser 2003 (*REStat*); Cohen, Malloy e Pomorski 2012 (*JF*, «Decoding inside information»). Chi perde: chi vende al dirigente sapendo meno di lui; l'effetto è più forte nelle società piccole, dove i grandi fondi non arrivano e un conto piccolo sì. Questa prova **prende il posto della 24** (stessa famiglia «dirigenti»), con meno varianti e con la forma pensata per battere lo SPY. Dubbio dichiarato: studi su dati vecchi; le piccole hanno reso meno delle grandi nel 2016-2024.

## Dati (provati il 22 dicembre: rispondono; nessun rendimento guardato)
* `http://openinsider.com/screener?...&fdr=MM/GG/AAAA+-+MM/GG/AAAA&xp=1&cnt=5000` (solo http): moduli «Form 4» per data e ora di deposito, dal 2003, con società sparite. Scarico a mesi (a mezzi mesi se le righe arrivano a 5000: il tetto va controllato), una richiesta ogni 2 secondi, anni 2015-2024.
* **Le colonne «1d, 1w, 1m, 6m» sono rendimenti futuri: si buttano alla lettura, non si salvano.**
* Controllo di completezza: in 20 giorni scelti a caso si confronta il numero di acquisti con un secondo scarico; 30 righe a caso contro la SEC se risponde (altrimenti si scrive «non verificato»).
* Prezzi: Alpaca giornalieri dal 2016 (anche società uscite), IWM e SPY. Quota di eventi senza prezzo da scrivere; titolo sparito: ultimo prezzo, e controllo con -30% in più sul giorno dell'uscita.

## Segnale
Solo codice P; solo persone con carica (dirigente o amministratore; chi è solo «10%» si esclude). Data = deposito, mai data dell'operazione.
* **GRUPPO**: almeno 2 persone diverse in 30 giorni di calendario, totale almeno 100.000 $.
* **CAPO**: chi ha nel titolo CEO o CFO, almeno 50.000 $.
* Universo: azioni comuni (niente fondi quotati e chiusi), prezzo almeno 5 $, mediana dei controvalori a 20 giorni almeno 2 milioni di $.
* Al massimo 30 posizioni, peso 1/30 ciascuna della gamba (se i segnali sono di più: i depositi più recenti, a parità il valore più alto). Entrata alla chiusura del giorno dopo il deposito (ordine a mercato prima della chiusura), uscita dopo H giorni di borsa. Un nuovo evento sullo stesso titolo allunga la tenuta. Posto libero nella gamba lunga = IWM (mai contanti).

## Varianti (6)
| V | Segnale | H | Conto |
|---|---|---|---|
| V1 | GRUPPO | 63 | 100% nella gamba dei dirigenti (al posto dello SPY) |
| V2 | GRUPPO | 63 | 150% nella gamba dei dirigenti |
| V3 | GRUPPO | 63 | 100% SPY + 40% dirigenti - 40% IWM |
| V4 | CAPO | 63 | come V3 |
| V5 | GRUPPO | 126 | come V3 |
| V6 | GRUPPO con il titolo sceso di almeno il 20% nei 63 giorni prima del deposito | 63 | come V3 |

Costi per lato: 0,05% se il controvalore mediano è almeno 10 milioni, 0,15% sotto; controllo con il doppio. IWM e SPY 0,02%.

## Controlli
* 200 portafogli a caso: stesse date e stesso numero di titoli, scelti fra azioni dello stesso quinto di controvalore. V3 deve stare sopra il 95° percentile.
* Stessa regola con la data spostata di 63 giorni avanti.
* La sola gamba 40% dirigenti - 40% IWM, per vedere quanto rende senza SPY.

## Periodo, esame, consegne (uguali per le prove 128-133)
* Sviluppo: 1/1/2016 - 31/12/2024 (`stock/VAULT.md`, controllo di `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti il giorno prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)` (sempre oltre i contanti): t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016. Niente sconto per il numero delle prove (decisione dell'11 dicembre).
* Accanto, sempre: **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra quello dello SPY negli stessi giorni E discesa massima non peggiore di quella dello SPY. Si scrivono anche anni, beta, rendimento nel 2018, 2020 e 2022 e nei giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): debito oltre il 100% del conto 6,75% l'anno su 360 giorni; corti: prestito 3% l'anno, dividendi pagati, nessun interesse sul ricavato; margine controllato ogni giorno con chiusura forzata (regole del 19 dicembre), il conto non va sotto zero; somma di lunghi e corti mai oltre 2 volte il conto alla decisione; niente corti di frazioni; tassa SEC 0,00206% sulle vendite.
* Versione **fissata ora** per il periodo chiuso (2/1/2025-11/12/2026): **V3**. Si apre solo se la prova passa esame (o il criterio del proprietario, se il proprietario lo chiede) e revisione, con lo stesso codice.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, test sui conti. Serie controllate (buchi, frazionamenti, simboli riusati, società sparite) prima di entrare.

## Chiarimenti del 22 dicembre 2026 (sessione principale, prima del calcolo; domande in `AMBIGUITA.md`)
1. **Tetto di 30 posizioni: lettura B, tetto all'ingresso.** Chi entra resta per i suoi H giorni; i posti liberi di ogni giorno vanno ai segnali
   nuovi del giorno, prima i depositi più recenti, a parità il valore più alto. Un segnale scartato non va in coda. Un evento nuovo su un titolo
   già dentro allunga la tenuta di H giorni da quel deposito (senza occupare un altro posto).
2. **Debito con la gamba corta (V3-V6): alla lettera.** Il 6,75% l'anno su 360 giorni si paga sui lunghi oltre il 100% del conto (qui il 40%),
   senza compensarlo con il ricavato del corto. Accanto, solo come informazione (non entra nell'esame né nel criterio), la stessa variante con il
   debito compensato dal ricavato del corto, per misurare quanto vale la scelta.
3. **Letture minori** (sezione C di `AMBIGUITA.md`): valgono come proposte dal ricercatore.
