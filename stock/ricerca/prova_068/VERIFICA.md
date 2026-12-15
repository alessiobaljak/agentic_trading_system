# Prova 68: verifica delle regole (scritta PRIMA di ogni rendimento 15:30-15:59, 15 dicembre 2026)

Letti: `REGOLE.md` (commit 960114b, scritto nel brief: `git log` sull'area è bloccato), `prova_001/esame.py`, `prova_018/conto.py`, `dati_comuni.py`, `vault.py`,
`prova_008/prova.py` e `VERIFICA.md` (per le barre), `prova_014/prova.py` e `VERIFICA.md` (solo i costi), `prova_059/prova.py` (struttura), STATO.md in coda
(decisione del 15 dicembre), `prova_030/risultati/costi_per_fascia.csv` (solo i nomi delle colonne e le finestre). Nessun risultato di altre prove letto per decidere.
Dati: i minuti di SPY sono rilette dalla stessa cache dei blocchi di 3 mesi della prova 8 (stesse richieste, in più il volume); controllo: prezzi uguali riga per riga
a `spy_prova008_seduta.csv.gz` (881.934 righe), il file della prova 8 non è toccato. QQQ scaricato da Alpaca (881.233 righe 2016-2024). DFF da FRED (`p68_fred_DFF.csv`).

1. **Segnale `r15`: l'apertura della barra delle 15:30 non è un dato «fino alle 15:29:59».** Le regole dicono «prezzo di apertura della barra delle 15:30 (cioè solo dati
   fino alle 15:29:59)»: le due cose non coincidono (il primo scambio a 15:30:00 è anche il prezzo d'ingresso). Il brief chiede che il movimento si misuri solo con i prezzi fino alle 15:30.
   **Scelta: `r15` = chiusura dell'ultima barra con minuto ≤ 15:29 (di solito quella delle 15:29) divisa per la chiusura di ieri, meno 1.** L'ingresso resta all'apertura della barra delle 15:30
   come scritto. La lettura letterale (apertura delle 15:30) non è una variante: nei dati decide diversamente in 1 giorno su 2.251 a soglia 1,5% per lo SPY, 0 a 2% e 3%
   (QQQ: 2, 1, 0): conteggi in `risultati/controllo_dati.md`, scritti prima dei rendimenti.
2. **Chiusura di ieri** = chiusura della barra delle 15:59 del giorno di borsa precedente presente nei dati (come prova 8; stima della chiusura ufficiale, rischio dichiarato).
   Se manca (il giorno prima era mezza seduta o un minuto senza scambi) o fra i due giorni passano più di 4 giorni di calendario, il giorno si salta (come prova 8, voce 3).
3. **Seduta intera / mezze sedute.** Giorno valido = esistono la barra delle 15:30 (ingresso), quella delle 15:59 (uscita), un prezzo prima delle 15:30 e la chiusura di ieri. Le mezze
   sedute cadono da sole (niente barra 15:30). Il criterio usa solo l'esistenza delle barre di ingresso e uscita, non il loro prezzo né le barre dopo le 15:30 oltre la 15:59.
   Se per QQQ manca il minuto 15:30 o 15:59 per mancanza di scambi il giorno si salta (contati nel controllo: SPY 9 + 4, QQQ 13 + 7 giorni).
4. **Costo per operazione, come scritto.** 0,01% per lato (ingresso e uscita) + tassa SEC 0,00206% sulla vendita (all'uscita se lungo, all'ingresso se corto): **0,02206% = 2,2 punti
   base per operazione**, uguale lungo e corto; accanto 0,03% per lato = 6,2 punti base. Corto: «non ha costo del prestito (1 giorno, 1% annuo circa 0,004%, si conta)» è
   contraddittorio; **lettura: si conta 1% annuo diviso 252 = 0,004% del valore venduto allo scoperto** (per quota 200% il doppio). Effetto massimo 0,4 punti base sui giorni corti.
   **Confronto con la prova 14** (letto solo il file dei costi): la prova 14 usa 0,02% per lato sui titoli grandi e 0,05% sugli altri, cioè 4,2 e 10,2 punti base per posizione con la SEC;
   la prova 8 usava 0,02% in entrata + 0,01% in uscita = 3,2. Qui il costo principale (2,2) è il più basso fra le tre e vale per un fondo molto liquido; è comunque **più basso dello 0,02%
   per lato della prova 14**, e nei giorni grandi gli spread sono più larghi: la colonna accanto a 0,03% per lato (6,2) è fra le due colonne della prova 14. La prova 30 ha la finestra delle 15:30
   ma per azioni singole (rango 1-25: mezzo scarto circa 1,6 punti base in media su 2016-2024, tutti i giorni, un giorno ogni 20): non ha celle per SPY e QQQ né per i giorni sopra
   l'1,5%; **non si usa come colonna**, si cita soltanto come ordine di grandezza. Se il netto passa o no con 2,2 ma non con 6,2 lo dico nel rapporto senza giudicare.
5. **Variante 5 (quota 200%).** Rendimento lordo e costi di scambio (2 × le commissioni e la SEC) sul 200% del capitale; prestito della leva: (DFF del giorno /100 + 1%) / 365 sull'eccesso (100% del capitale),
   un giorno di calendario, per ogni giorno con posizione, lungo o corto; DFF dell'ultimo valore noto (riempito in avanti nei giorni senza valore).
6. **Variante 6 (volume).** «Volume della barra 15:00-15:29» = somma del volume dei 30 minuti 15:00-15:29 (solo dati prima delle 15:30). Mediana della stessa somma sui **20 giorni di seduta intera
   precedenti** nei dati (oggi escluso, giorni con barra 15:30 e 15:59). Entrata se volume > 1,5 × mediana (stretto). Fino ai primi 20 giorni (gennaio 2016) nessuna entrata.
7. **Soglia.** `|r15| ≥ S` (maggiore o uguale, come scritto). Una posizione per giorno; `r15` esattamente 0 non può superare la soglia.
8. **Calendario dell'esame** = i giorni validi del titolo (come prova 8); rendimento 0 nei giorni senza posizione. Per la 4 il calendario è quello di QQQ (2.244 giorni), per le altre quello dello SPY (2.251).
   La serie netta usa la quota (V5: raddoppia lordo e costi).
9. **Base di confronto** = lo stesso titolo tenuto lungo nella stessa mezz'ora (da 15:30 a 15:59) negli stessi giorni con posizione della variante (zero negli altri), **senza costi**
   (come prova 1, voce 11: confronto più duro per la strategia). La probabilità di battere la base è calcolata come in `esame.py` (soglia = Sharpe della base) ma con i giorni efficaci col tetto (voce 11).
   Correlazione con lo SPY: dei rendimenti netti giornalieri della variante con lo SPY da chiusura a chiusura (barra 1Day della prova 8, senza costi).
10. **Il segno opposto.** Per ognuna delle 6 varianti, la serie col lato cambiato di segno negli stessi giorni, stessi costi (SEC e prestito dello scoperto seguono il lato nuovo): C1..C6. Registrate in `varianti.csv`
    ma **non contano nelle 6 varianti dell'esame né in N**; il segno opposto è scritto come «controllo».
11. **Giorni efficaci con il tetto** (decisione del 15 dicembre, revisioni 36 e 64): `esame.py` non mette il tetto; qui `giorni efficaci = min(esame.in_vigore.giorni_efficaci, giorni veri della serie)`;
    t robusto, probabilità con sconto e probabilità di battere la base usano questo numero. I valori senza tetto restano in `varianti.json`, non giudicano.
12. **Sconto con N = 9.** `prova_018/conto.py`: `sharpe_corretto(..., N=9)`, V = dispersione degli Sharpe netti delle 6 varianti (senza il segno opposto), con `v_simmetrica` (fuori quelle con |t| > 3 come in
    `conto.py`; se ne restano meno di 2 si usano tutte, e lo scrivo). Accanto, senza giudicare, N = 6 e N = 71, stessa V. Giorni = giorni efficaci col tetto.
13. **Anni.** Un anno solare è negativo se la media giornaliera netta (somma, come `esame.py`) non è > 0 **e** ha almeno 8 giorni di posizione; un anno con meno di 8 giorni di posizione si elenca a parte e non
    conta fra i negativi (regola: «lo dice senza giudicarlo»). Con soglia 2% il 2017 (0 giorni) e il 2023 (2) sono tali. Anni da 2016 a 2024, tutti i giorni validi.
14. **Esito.** «Promettente» = nessun motivo: netto positivo, nessun anno negativo (con ≥ 8 giorni), t robusto col tetto ≥ 3, probabilità con sconto N=9 ≥ 0,80, probabilità di battere la base lunga ≥ 0,80.
    Il rapporto dice solo promettente o no; la credibilità la valuta il revisore.
15. **Uscita.** Chiusura della barra delle 15:59 come scritto (stima dell'asta di chiusura, rischio dichiarato); nessuna seconda uscita (la prova 8 ne aveva una, qui le regole non la prevedono: non è una variante).
16. **Seme** nessuno; **commit** del registro = commit corrente + «codice non committato».

Nessuna ambiguità cambia le regole; le scelte che potrebbero spostare l'esito (1, 4, 11) sono scritte qui prima di ogni rendimento.
