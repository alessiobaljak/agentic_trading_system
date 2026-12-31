# Prova 316: letture chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 23:20 (ora universale). A quest'ora è stato calcolato solo il segnale (conteggi e abbinamenti), nessun rendimento.

## Dati e periodo
1. **La scelta di marzo 2015 non si può fare**: i prezzi (`barre_tutte.parquet`, Alpaca) partono dal 4 gennaio 2016, quindi non si sa quali fossero le 1.000 più scambiate. Il conto parte all'asta di chiusura della prima seduta di aprile 2016; il confronto con lo SPY è sugli stessi giorni. L'anno 2016 è di nove mesi. Accanto, solo come informazione, lo stesso conto con gennaio-marzo 2016 in contanti.
2. Cicli della Commissione elettorale usati: 2012-2024 (bastano: la prima finestra è 2011-2015).
3. Contributi: tipi «24K» (contributo) e «24Z» (in natura) dei comitati di società ai candidati, importo positivo, data nei 5 anni di calendario prima. Le spese indipendenti (a favore o contro) non sono contributi ricevuti.
4. Si usa il file di oggi, con le correzioni arrivate dopo (limite scritto nelle regole).

## Universo
5. «Società americane»: chi ha una società nel legame (`legami_tutte`) e beni totali da un bilancio 10-K o 10-Q accettato entro le 16:00 del giorno della scelta, con data di bilancio negli ultimi 18 mesi. Restano dentro le straniere che depositano 10-K. Fuori: veicoli, fondi di materie prime e fondi (codici 6770, 6221, 6726, e fondi per nome).
6. «Prezzo almeno 5 $»: chiusura grezza del giorno della scelta. Media in dollari sui 63 giorni (61 nel 2016). Barre a volume zero tolte.
7. Fasce: cinque parti uguali per beni totali fra le 1.000. A parità di candidati vince la più scambiata.

## Abbinamento
8. «Società collegata» spesso è «NONE» (711 su 1.811 comitati nel 2016, fra cui JPMorgan, Intel): in quel caso, o se non si trova, si usa il nome del comitato senza le parole del comitato. Il nome di oggi vince sui nomi passati (Travelers era un nome di Citigroup).
9. Controllate e nomi diversi: `legami_a_mano.py` (elenco scritto a mano, con la capogruppo di quell'anno), scritto guardando solo nomi e conteggi.
10. Controllo a mano su 100 abbinamenti (`controllo_100.csv`): 1-2 dubbi o sbagliati nel primo giro (ADT vecchia legata a Tyco, Viacom a CBS, W.R. Grace a Sealed Air), corretti con l'elenco a mano. Anche Sealed Air (GRACE) aggiunto all'elenco a mano. Abbinate con almeno un candidato: 402-459 l'anno (soglia 200).
11. Restano perdite note: comitati di società con nomi molto diversi e controllate non elencate. Non c'è un controllo di completezza.

## Conto
12. Scelta all'ultima seduta di marzo, entrata all'asta di chiusura della seduta dopo (senza asta: chiusura della barra). Società sparita: venduta il giorno dopo l'ultima barra, all'ultimo prezzo.
13. A: allo scoperto SPY per il valore dei titoli comprati ancora vivi, rifatto all'ultima seduta di ogni mese e a ogni scelta, in quote intere.
14. C: la gamba venduta si rifà solo una volta l'anno. 20 società senza alcun comitato abbinato nei cicli della finestra, 4 per fascia, le più scambiate con prezzo non oltre 500 $ (le più care si saltano e si prende la successiva: la regola di `stock/README.md` sul riempire la gamba); quote intere, un ventesimo del conto ciascuna.
15. Rimescolato: ogni anno i numeri di candidati si permutano fra le 200 della fascia; stesso motore, 1.000 giri, seme 316.

## Dove sta ogni costo di `stock/README.md`
| Costo | Dove |
|---|---|
| Commissione Alpaca zero | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto, FINRA 0,000166 $ per azione (massimo 8,30 $) | `conto.py`, `spese()` |
| 0,0043 $ per azione per lato (aste; tenuto anche sulle vendite di società sparite) | `conto.py`, `spese()` |
| 0,02% per lato su SPY | `conto.py`, `SCARTO_SPY`, su tutti gli ordini di SPY (prudente) |
| Scarto nelle aste zero | titoli comprati e venduti all'asta |
| Prestito 3% l'anno sul valore vero (360 giorni) | `conto.py`, `PRESTITO`; accanto 0%, 15%, senza i titoli oggi non facili |
| Debito 6,75% sui comprati oltre il 100%, non ridotto dal ricavato | `conto.py`, `DEBITO`; accanto il debito compensato |
| Dividendi | prezzi corretti «all» di Alpaca per i titoli; SPY con `Adj Close` di Yahoo |
| Margine (lunghi 25%; SPY 30%; corti 30% o 5 $ a quota; sotto 5 $ 100% o 2,50 $) | `conto.py`, chiusura forzata alla chiusura |
| Tetto 200% all'apertura | 100% + 100% (A e C) |
| Scorpori corretti al contrario | `rettifiche.py`, in `prova.py` |
| Adesioni volontarie 100 $ | nessuna adesione (non si partecipa) |
| Interessi sui contanti e ricavato dei corti | non pagati dal conto; l'esame li toglie dalla strategia (prudente) |
