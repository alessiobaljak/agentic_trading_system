# Controllo della sessione principale: gli ordini a limite erano eseguiti in modo troppo severo?

1° gennaio 2027. È un controllo della misura, non una versione nuova: non cambia gli esiti scritti.

**Il dubbio.** `README.md` chiedeva che il prezzo passasse oltre il livello di un'intera differenza (circa 0,02-0,03%). È troppo: un intermediario vero esegue quando il prezzo del lato giusto arriva al livello. Le prove 6 e 11 usano quella regola.

**Il controllo.** Stessi programmi, una sola cosa cambiata: l'ordine è eseguito quando il prezzo del lato giusto supera il livello dello scarto (0,002%). Le altre spese restano.

| Prova | Operazioni | Medio prima / dopo le spese | L'anno | Anni in perdita | Coppie in guadagno |
|---|---|---|---|---|---|
| 6, versione A | 6.661 | +0,0016% / −0,0315% | −11,1% | 9 su 9 | 0 su 10 |
| 6, versione B | 2.500 | +0,0034% / −0,0288% | −4,0% | 8 su 9 | 0 su 10 |
| 11, versione A, 28 coppie | 24.513 | −0,0105% / −0,0469% | −32,0% | non contati | 0 su 28 |
| 11, versione B, 28 coppie | 41.619 | −0,0101% / −0,0462% | −47,5% | non contati | 0 su 28 |
| 11, versione A, altre 20 | 24.181 | −0,0123% / −0,0908% | −52,1% | non contati | 0 su 20 |

**Cosa vuol dire.** La regola severa peggiorava i numeri ma non cambia nessun esito: prima delle spese il guadagno è circa zero o sotto. Dalla prova 12 vale la regola corretta di `README.md`.

**Non verificato**: la versione C delle due prove e una revisione indipendente.
