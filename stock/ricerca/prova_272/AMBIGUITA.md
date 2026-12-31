# Prova 272: ambiguità chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 01:40 UTC, prima di calcolare qualunque rendimento. Nessuna cambia la domanda. Le regole non
citano risultati di altre prove né del 2025-2026 (solo i nomi delle parenti e il criterio futuro).

## Scelte sulle regole
1. **63 giorni prima**: le 63 sedute che finiscono l'ultimo giorno del mese t compreso; controvalore = somma di volume grezzo per prezzo
   medio grezzo (i giorni senza barra valgono zero). Prezzo «raw» almeno 5 $: chiusura grezza dell'ultimo giorno del mese t, barra presente.
2. **13 mesi di barre**: almeno 13 mesi di calendario con almeno una barra, fino al mese t compreso.
3. **Mese valido**: la quota F di un mese conta solo con almeno 15 barre con chiusura precedente; vale anche per il mese t. Servono almeno
   10 mesi validi nei 12 prima. Media dei 12 mesi = media semplice delle F valide; se è zero il segnale non è definito e il titolo non si sceglie.
4. **Chiusura del giorno prima**: l'ultima barra precedente con volume maggiore di zero.
5. **Scorpori corretti al contrario** (`rettifiche_sbagliate.csv`): si usa `correggi()` con le aperture (notte di quel giorno pari a zero).
6. **A parità** di segnale vince, sia fra i più alti sia fra i più bassi, il controvalore più alto. V2: 20 più alti e 20 più bassi.
7. **Serie**: dalla prima entrata (asta del 1 febbraio 2017, decisione di fine gennaio 2017) al 31 dicembre 2024, valutata alla chiusura di
   quel giorno senza venderla. Il 2017 ha 11 mesi.
8. **Conto**: ogni prima seduta del mese si riporta ai pesi scritti sul conto di quel momento, all'asta; si scambia solo la differenza.
   SPY compreso. Comprati a frazioni; venduti allo scoperto a quote intere in giù sul prezzo grezzo d'asta.
9. **SPY**: `dati/SPY.csv` (Yahoo, rendimento totale); l'entrata usa l'apertura di Yahoo corretta, non l'asta della borsa. Il confronto
   («SPY degli stessi giorni») è SPY comprato a quell'apertura del 1 febbraio 2017 e tenuto, senza spese.
10. **Discesa peggiore**: sulle chiusure giornaliere del conto.
11. **Titolo senza barra il giorno d'entrata**: non si compra e non si vende allo scoperto (la quota resta ferma). **Uscito dalla borsa o
    sospeso durante il mese**: vale l'ultima chiusura, e a quel prezzo si chiude al ribilanciamento. È un'approssimazione.
12. **Asta mancante** o lontana oltre il 10% dall'apertura grezza della barra: si usa l'apertura della barra, e si conta.
13. **Criterio 2**: (a) probabilità che lo Sharpe oltre i contanti superi quello dello SPY (`probabilita_di_battere_lo_spy` dell'esame);
    (b) esame sulla serie strategia meno SPY, con lo sconto per 3 versioni. Tutte e due almeno 0,80.
14. **Segnale rimescolato**: ogni mese 50 comprati e 50 venduti diversi presi a caso fra i 500, seme 272, motore identico a V1.
15. **Interessi sui contanti fermi**: zero (prudente). Il ricavato dei corti non frutta.
16. **Fondi**: elenco proprio in `fondi_esclusi.csv` (vedi sotto). Le azioni estere quotate (certificati) e le classi diverse della
    stessa società (per esempio GOOG e GOOGL) restano: sono azioni. Nome vecchio e nuovo della stessa serie contano una volta.
17. **Anni in perdita composti**: prodotto di (1 + rendimento del conto - contanti) per anno, oltre a quello che fa l'esame.

## Dove sta ogni costo di `stock/README.md`
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessuna |
| 0,0043 $ per azione per lato | su ogni quota scambiata all'asta, SPY compreso (`conto.py`, spese) |
| Tassa SEC 20,60 $ per milione venduto | su ogni vendita, anche allo scoperto, per tutti gli anni (`conto.py`) |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | su ogni ordine di vendita (`conto.py`) |
| Scarto e slittamento | zero: si scambia solo nelle aste |
| Prestito 3% sui corti | al giorno di calendario su 360, sul valore dei corti; accanto 0% solo come informazione |
| Titoli difficili da prestare | non si possono riconoscere sul passato: nessuno scartato, resta il 3% (limite) |
| Dividendi | dentro i prezzi corretti «all»: il comprato li incassa, il venduto li paga |
| Operazioni volontarie, 100 $ | non si aderisce a nessuna: costo zero per scelta |
| Debito 6,75% su 360 | sui lunghi oltre il 100% del conto, al giorno di calendario; il ricavato dei corti non lo riduce; accanto, solo informazione, compensato |
| Margine dei corti e dei lunghi | controllato ogni giorno: corti sotto 5 $ il più alto fra 2,50 $ a quota e 100%, da 5 $ il più alto fra 5 $ a quota e 30%; lunghi 25%, SPY 30%; sotto il minimo chiusura forzata alla chiusura |
| Prestabilità del giorno | il dato storico non c'è |

## Dati (scritto alle 02:35 UTC, prima di ogni rendimento)
* **Base**: `dati/p176d_barre.parquet` (barre giornaliere per società, con le uscite dalla borsa; usato solo come dato). Volume zero buttato.
  La correzione degli scorpori già dentro il file si toglie e si rifà con `correggi()` e le aperture.
* **Buchi trovati nel file**: mancavano del tutto o in parte società grandi (fra le altre FISV, DOW, LLL, TTE, MRSH, BNY). Scaricate le barre
  giornaliere di 31 simboli su 34 chiesti (`completa.py`), aggiunte 27 serie, sostituite 15 colonne. La ricerca dei buchi guarda i simboli
  noti con un mese fra i primi 700: può non aver visto tutto.
* **Fondi**: il file non contiene fondi; controllati i nomi dei titoli dell'universo (i senza nome a vista): nessun fondo da togliere. INFO,
  SPAQ, ULTI oggi sono nomi di fondi, ma nel periodo erano società. `fondi_esclusi.csv` è vuoto.
* **Universo**: 500 titoli ogni mese (95 mesi), con segnale da 496 a 500; 1.184 serie diverse, di cui 239 di società uscite dalla borsa
  (in media al mese: 72 nel 2017, 58, 48, 38, 31, 18, 10, 2 nel 2024). Conteggi mese per mese in `dati/p272/conteggi_mese.csv`.
* **20 giorni rovesciati a caso**: segno della notte cambiato in 0 su 20 (sull'universo provvisorio, prima di riempire i buchi, un altro
  campione: 2 su 20). In nessuno dei due casi più di 2.
* **Aste**: 95 giorni, 49.531 titoli-giorno; 45.553 prezzi già in casa, 3.663 scaricati, 157 senza asta valida (apertura della barra).
* Controllati anche: nessuna coppia di serie identiche nello stesso mese, nessun salto inventato dalle correzioni nell'universo; 16 serie
  dell'universo hanno un buco di oltre 20 sedute nella loro vita.
