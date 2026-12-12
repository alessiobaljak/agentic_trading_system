# Prova 201: verifica delle regole (12 dicembre 2026)

Regole: `research/programma7/DUECENTUNESIMA.md` (committate in b75b8d9). Ho contato solo eventi e funding (cancello 0, punti 1 e 2), nessun prezzo.
Numeri in `cancello0.json` (stessa cartella).

## Ambiguita che cambia i numeri (FERMATA: serve la decisione)
**Cancello 0, punto 2: «il funding medio realmente incassato per anno e variante. Si ferma se la media e sotto 0,08 punti percentuali».**
Non e scritto se la media e quella di tutti gli eventi della variante o quella di ogni anno. Funding incassato medio per evento:

| anno | A (corto) eventi / media | B (lungo) eventi / media |
|---|---|---|
| 2021 | 6.062 / 0,168% | 1.082 / 0,136% |
| 2022 | 7 / 0,011% | 2.117 / 0,195% |
| 2023 | 213 / 0,041% | 1.508 / 0,321% |
| 2024 | 1.565 / 0,058% | 1.372 / 0,186% |
| tutti | 7.847 / 0,143% | 6.079 / 0,214% |

* Lettura «media su tutti gli eventi della variante» (la frase dice «la media», al singolare): A e B passano, si calcola tutto.
* Lettura «ogni anno sopra 0,08%»: B passa, **A si ferma** (2022, 2023 e 2024 sotto, nel 2022 solo 7 eventi) e non si calcola.
Proposta: la prima lettura (media su tutti gli eventi), con i numeri per anno sempre riportati; ma cambia se A viene calcolata, quindi decide la sessione principale.

## Ambiguita che non cambiano i numeri (le chiudo cosi, misurato)
1. «Strettamente dentro» e «anche quelli dell'ora seguente» per monete a 4 e 1 ora: con entrata 23:00 e uscita 01:00 dentro c'e solo il regolamento delle 00:00. Monete a 1 ora fra gli eventi: 0 (A e B); a 4 ore: 1.497 (A), 956 (B), anche per loro dentro c'e solo quello delle 00/08/16. Orari contati all'ora intera (i regolamenti arrivano con 1-2 millisecondi di ritardo). Nessun evento ha un regolamento all'ora d'entrata: le due letture danno lo stesso funding.
2. Intervallo per il «×(8/intervallo)»: uso quello del regolamento precedente (distanza fra i due regolamenti prima di T). La lettura «distanza fra il precedente e T» da gli stessi eventi, tranne 1 in B su 6.079.
3. Universo: media del volume dei 30 giorni fino al giorno prima del giorno dell'ordine (per l'ordine delle 23:00, il giorno precedente al regolamento); servono tutti i 30 giorni.
4. Periodo: settimane intere dal 4 gennaio 2021 (lunedi) al 29 dicembre 2024 (domenica), come la 191 (esame e serie di F5 e G1 sono settimanali); 1-3 gennaio 2021 e 30-31 dicembre 2024 escluse.
5. Serie: 5% del conto per evento, rendimento sommato per giorno di uscita, giorni senza eventi a zero, composto fra giorni. Il funding si conta sul valore dell'ordine (tasso, senza il cambio di prezzo).
6. Eventi senza le candele di entrata o di uscita: tolti prima del taglio a 30 (non si sostituiscono dopo).
7. Correlazione con F5 e G1: settimanale (il giornaliero di F5 non c'e); «sotto 0,3» letto con il segno.
8. «Regge senza i 20 eventi migliori» non e definito: lo leggo come somma dei netti positiva dopo aver tolto i 20 migliori eventi (riporto anche il composto).
9. Ritardo di un'ora: entrata un'ora dopo, uscita invariata; per la regola «strettamente dentro» nessun regolamento resta dentro, quindi misura solo il prezzo. Non fa parte dell'esame.

Codice pronto: `research/programma7/duecentunesima.py` (modi `cancello` e `prova`). Non ho registrato varianti in `research/trials/` (nessuna eseguita).
