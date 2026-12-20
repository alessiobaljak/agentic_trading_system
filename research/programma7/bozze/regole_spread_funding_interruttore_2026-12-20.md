# Prova 288 (numero provvisorio) — SD: F5 e G1 con la quantità decisa da quanto è largo il divario del funding fra le monete

Bozza di strategy-scout del 20 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**.

## 1. Il perché
* **Ragione economica** (il guadagno da dove viene): F5 e G1 incassano la differenza di funding fra chi è venduto e chi è comprato. Quando il divario fra il 20% con funding più alto e il 20% con funding più basso è stretto, il margine non copre le spese (9,6 e 14,6 punti l'anno per G1 e G11, `docs/leve_di_profitto.md`) e si resta con il solo rischio di prezzo. È l'idea dello «spread di valore» come tempismo (Cohen, Polk e Vuolteenaho, «The Value Spread», Journal of Finance 58, 2003; titolo ricordato, **da verificare** prima di citarlo): la strategia rende di più quando la distanza fra gli estremi è larga.
* **Fatto visto in avanti** (blog del 19 dicembre, non verificato): il funding medio per moneta è sceso da 13,4% nel 2024 a 0,6% nel 2026. Se il divario si restringe, F5 e G1 vanno meno forte nel carry; il divario si misura da noi, non dal blog.
* **Registro** (`--cerca funding medio`, `dispersione`, `esposizione`): 45 (esposizione secondo il funding **medio** del mercato, in avanti), 178 (esposizione fissa 200-400%), 253 (correlazione fra monete), 155 (paura delle opzioni). Il **divario** fra gli estremi come interruttore della strategia stessa non è mai stato provato; non è il freno sulla volatilità (253 lo distingue dal 0,28).
* **Stima**: +8 punti l'anno se riesce (80 USDT su 1.000), probabilità 0,05: **atteso circa 4 USDT l'anno**. Le prove sul freno (42, 92, 155, 173, 253) hanno quasi sempre tolto metà del guadagno: per questo il cancello e il confronto sono severi.

## 2. Segnale (noto alla decisione, solo dati prima)
`W = media del funding (come lo usa la strategia) del 20% più alto − media del 20% più basso`, lo stesso giorno, fra le monete dell'universo. `Wrel = W / mediana di W dei 365 giorni prima` (dal 366° giorno: la prima decisione è il 2° anno, cioè **gennaio 2022**).

## 3. Varianti (4, fissate)
Strategie: **F5** (lunedì) e **G1** (ogni giorno), 300%, stop del conto vero, motore della 257/282 **senza tendenza** (base come la 257).
* **A** esposizione 100% se `Wrel ≥ 1`, 50% se sotto (interruttore);
* **B** esposizione continua `min(1; max(0,5; Wrel))`.
Totale 2 × 2 = **4**. Solo la quantità cambia: monete e pesi relativi come la base; spese solo sulla parte scambiata.

## 4. Cancello 0
Correlazione dell'esposizione con quella del freno sulla volatilità (253) e con il rapporto fra la volatilità a 30 e quella a 365 giorni: se sopra 0,6 è il freno sulla volatilità già bocciato e si ferma. Si scrive la quota del tempo con esposizione ridotta (se oltre il 70% è una leva dimezzata a caso, si ferma).

## 5. Esame
Sul periodo 2022-2024 (3 anni), contro la stessa strategia piena: Sharpe più alto, rendimento composto non sotto l'80% di quello della base, discesa meno profonda di almeno 3 punti, ogni anno positivo, caso (esposizione ridotta nelle stesse quote di tempo, ma in giorni mescolati, 1.000 volte) sotto il 95° percentile, esame in vigore con le 4 varianti nel conto. Si scrive per ogni anno la quota del tempo ridotta.

## 6. Periodo e consegna
Fino al 31 dicembre 2024. `research/programma7/duecentottantottesima.py`, `RISULTATI_...`, `research/trials/...csv`. Una famiglia, 4 varianti.
