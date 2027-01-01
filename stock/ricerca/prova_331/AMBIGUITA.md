# Prova 331: ambiguità delle regole, chiuse prima di ogni rendimento
Scritte il 1° gennaio 2027 alle 08:40 UTC. Nessun rendimento era stato calcolato. Lettura scelta: la più ovvia.

## Segnale
1. **«Regali fatti»**: il codice G segna sia chi dà (D) sia chi riceve (A); contano solo le righe D. `conta.py` le sommava tutte, perciò i suoi conteggi sono più alti. Riscaricati i 36 trimestri con il verso e il tipo di modulo (`scarica.py`).
2. **Rettifiche dei moduli (4/A, 5/A) e ripetizioni**: si toglie una riga se la stessa società, persona, data del regalo e numero di azioni erano già in un deposito di un giorno prima; per le rettifiche basta la stessa società, persona e data del regalo.
3. **Ruolo**: basta che uno dei firmatari del modulo sia consigliere, dirigente o socio oltre il 10%. Solo «Other» = escluso.
4. **Valore**: azioni date via nel deposito per la chiusura non corretta dell'ultimo giorno di borsa prima del deposito (al massimo 10 giorni prima). Più depositi della stessa società nello stesso giorno: uno basta che arrivi a 1 milione, e si usa il più grande (non la somma).
5. **Ordine fra i segnali**: valore del regalo diviso il controvalore mediano di 20 giorni. Chi non trova posto è perso (nessuna coda).
6. **V2**: contano solo le righe depositate almeno 30 giorni di calendario dopo la data del regalo, e la soglia di 1 milione si applica a quelle.
7. **V3**: almeno 5 milioni, 63 giorni di borsa.

## Universo
8. Prezzo 5-250 e mediana dei 20 giorni almeno 5 milioni: al giorno di borsa prima dell'entrata.
9. Società dal numero SEC (`legame_tutte.parquet`). Con più serie (classi di azioni) si prende la più scambiata.
10. **Fondi**: il filtro sul nome vale solo per le serie vive a fine 2024 (una serie finita prima con il nome di un fondo è un simbolo riusato). OPI, società immobiliare, resta. Tolti i titoli di prova CBX, IGZ, ZBZX, IBO fino al 2018. Le società di credito quotate (FSK, MAIN, PSEC) restano.

## Entrata, uscita, quote
11. Entrata alla chiusura del primo giorno di borsa dopo la data di deposito; uscita alla chiusura del 126° (63°) giorno di borsa dopo l'entrata. Senza barra quel giorno il segnale si salta.
12. Quote intere: 4% del conto della sera prima, diviso il prezzo vero. «Titolo già aperto» = stessa società.
13. **Fine mese**: ogni posizione venduta torna al 4% e IWM al valore totale venduto. La vendita in più si salta sotto la regola 201.
14. **200%**: una posizione non si apre se, aprendola, venduto più IWM supererebbero due volte il conto. Fra un fine mese e l'altro lo scivolamento è riportato.
15. **Regola 201**: minimo del giorno di entrata o del giorno prima almeno il 10% sotto la chiusura precedente (chiusure non corrette). Minimi dalle barre grezze in casa o da Alpaca; dove mancano (1,7% dei giorni) non scatta.
16. **Titolo che smette di essere quotato**: si ricompra all'ultima chiusura, con 0,05% di scarto. Buco di barre: il valore resta fermo.
17. Fine 2024: si chiude tutto alla chiusura dell'ultimo giorno.

## Dove sta ciascun costo (`conto.py`)
| Costo di `stock/README.md` | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna |
| Tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (massimo 8,30 $) sulle vendite | `costi()`, per vendite allo scoperto e vendite di IWM |
| 0,0043 $ per azione per lato in asta | `costi()`, ogni ordine |
| Scarto 0 in asta; 0,05% fuori asta | `costi(..., SCARTO)` per le chiusure forzate |
| Prestito 3% l'anno sul valore vero, giorni di calendario su 360 | riga `pr =` |
| Dividendi pagati sui venduti e incassati su IWM | dentro i prezzi corretti (`c_a` dei titoli, `Close` corretto di IWM) |
| Interessi sui contanti (buoni a 3 mesi), il ricavato dei corti non conta | `cassa =` su conto meno IWM |
| Debito 6,75% sui comprati oltre il 100% | `debito =` |
| Margine minimo e chiusura forzata | blocco `margine` |
| Tetto 200% di notte | apertura di una posizione |
| Adesione a operazioni volontarie (100 $) | non si applica: chi è venduto non aderisce |
| Tasso di registro 0,000003 $ per azione | non contato (il valore FINRA vecchio, più alto, lo copre) |

## Lettura
18. SPY con dividendi da Yahoo (`dati/SPY.csv`). IWM: barre corrette di Alpaca, confrontate con Yahoo (scarto annuo sotto 0,3 punti).
19. Rimescolato: 100 giri, seme 331, per ogni segnale della V1 un titolo a caso dell'universo di quel giorno, che eredita il posto in fila del segnale vero; stesse regole (201, quote, posti).
20. Informazione, fuori dall'esame: prestito zero, prestito 15%, senza i titoli oggi non facili da prestare.
