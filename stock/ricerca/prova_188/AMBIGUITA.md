# Prova 188: punti con più letture, scelta fatta prima di ogni calcolo (25/12/2026)
Nessuna scelta cambia il senso della prova.

## Dati e bersaglio
1. **Su quale elenco si allena.** «Come `insieme.anni`»: allenamento sulle tavole di partenza (`p176_500_sviluppo` e `p176_sviluppo`, dal 2016); il giudizio sull'elenco completo (dal 2018), come fece la 176. L'elenco completo non ha il 2016-2017.
2. **Ultime sedute tolte.** «Orizzonte più 5»: si tengono le righe con giorno <= gt[-(H+6)] (tolte 6, 8, 10 sedute per H = 1, 3, 5). La 176 ne toglieva 5 (il controllo 1 usa 5, come la 176).
3. **SPY del bersaglio e del confronto**: chiusure giornaliere rettificate (Alpaca, «all»), non le aste.
4. **Titolo senza prezzo a t o a t+H nell'allenamento**: la riga non entra nell'allenamento.
5. **Giorno senza asta di chiusura**: si usa la chiusura della barra giornaliera (come fa la 176 per la notte).
6. **`correggi()`** si applica solo al rendimento da chiusura a chiusura (bersaglio e conto); i 25 dati d'ingresso restano quelli della 176, senza correzione. Si applica anche alle colonne «SIMBOLO~n» delle società uscite con quel simbolo.
7. **`prudente()` della 176** (prezzo peggiore fra asta e barra): non si applica, le regole definiscono il rendimento con le aste. Si riporta quante posizioni hanno asta e barra lontane oltre il 5%.
8. **Fusione in contanti riconoscibile**: una riga `cash_mergers` delle operazioni societarie di Alpaca (`prova_134/dati`) con quel simbolo e data fra 10 giorni prima e 15 giorni dopo l'ultimo prezzo. Un cambio di nome (`name_changes`) nella stessa finestra non è un'uscita dalla borsa (si vende all'ultimo prezzo). Fusioni in azioni, miste, fallimenti e uscite senza riga: -30% sui comprati, 0 sui venduti.
9. **Uscito dalla borsa** = nessun prezzo nei dati da quel giorno al 31/12/2024. Se il prezzo manca ma torna dopo (sospensione), la posizione resta e il rendimento si conta quando torna.

## Portafoglio
10. **«Prezzo minimo 5 $»** = come la 176: chiusura vera del giorno prima almeno 5 $ (già nell'universo).
11. **Divieti dei corti** (-7% nel giorno, titoli non facili): valgono per aprire un corto; un corto già in mano non si chiude per questo.
12. **«Fra le prime/ultime 100»**: posto fra tutte le previsioni del giorno (500 e 501-1.500 insieme).
13. **Titolo in mano senza previsione oggi** (fuori universo o dati mancanti): si vende alla chiusura di oggi.
14. **Un titolo può passare da comprato a venduto** nello stesso giorno (due scambi).
15. **Pesi**: chi entra pesa 2% del conto del momento; chi resta lascia correre il peso; se esce dalla fascia 1%-3% torna al 2% (con le sue spese).
16. **V3** = stesso codice con soglia del cuscinetto 25: ogni giorno i 25 migliori e i 25 peggiori vendibili; chi resta nella lista non si scambia.
17. **Frazioni di azione** nel conto principale («pesi uguali»); le azioni intere con 10.000 $ si riportano a parte, con base fissa 10.000 $ come `conto_finale.py`.
18. **Le 100 più scambiate**: come `prova_006` e `prova_172` (mediana a 60 sedute di prezzo per volume fino al giorno prima), posto fra le righe del giorno; un titolo venduto senza riga quel giorno paga 0,05%.

## Aggiunto dopo i tre controlli, prima di ogni rendimento della strategia
26. **Aste dopo l'ultima barra di un titolo** (`dati/p176d`, difetto dei dati): per 4 società uscite il file ha un'asta del giorno dopo l'ultima barra, che è di un'altra società con lo stesso simbolo (CZR luglio 2020 +210%, GRUB giugno 2021 -69%, WES febbraio 2019 -32%, SPB luglio 2018 -4%). Non è «l'ultimo prezzo noto» di quel titolo: si scartano (solo nel rendimento della 188; i file dei dati non si toccano, la tavola della 176 nemmeno). Da segnalare alla sessione principale.

## Spese, serie, esame
19. **Spese per 1,5 e per 0**: moltiplicano scarto, tassa SEC e prestito; gli interessi sui contanti non cambiano.
20. **Date della serie**: il rendimento del giorno t va dalla chiusura di t-1 a quella di t; prima entrata alla chiusura del 2/1/2018 (le sue spese nel primo giorno della serie, 3/1/2018). Lo SPY ha gli stessi giorni.
21. **Condizione 4**: primo numero `probabilita_di_battere_lo_spy` di `esame` (senza sconto, come nelle 184 e 70 bis); secondo la serie V meno SPY con `esame(..., sharpe_versioni=` le 4 differenze, `n_versioni=4)`. Tutti e due >= 0,80.
22. **Condizione 6**: guadagno annuo composto senza il 2020 >= metà di quello di tutto il periodo.
23. **Condizione 5**: annuo composto con spese per 1,5 meno annuo composto dei contanti >= 5 punti.
24. **Rimescolati**: semi 1000+i; nella condizione 4 la versione rimescolata prende il posto della V0 fra le 4.
25. **Altri semi**: 6-10, 11-15, 16-20, 21-25, 26-30 (V0).
