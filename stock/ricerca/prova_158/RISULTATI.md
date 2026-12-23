# Prova 158: NON interessante per la lettura fissata (V1 non passa il criterio e il netto di IEF è negativo); l'esame comune non passa
Regole al salvataggio 74de0c5 (codice non salvato); letture in `AMBIGUITA.md`, dati in `VERIFICA.md`, scala: sedute di borsa. Nessun dato dal 2025.

| 2016-2024 (SPY 14,41% l'anno, discesa −33,72%, Sharpe 0,73) | conto | discesa | Sharpe | aggiunta l'anno | netto di IEF | 2008-15 aggiunta | criterio |
|---|---|---|---|---|---|---|---|
| **V1** cinque fondi 100% | 15,23% | −34,02% | 0,76 | +0,78 | **−0,69** | +0,93 | **no** |
| V2 IEF 50% + paniere 50% | 15,58% | −33,38% | 0,78 | +1,07 | −1,12 | +1,06 | sì |
| V3 LQD | 15,90% | −33,68% | 0,79 | +1,40 | −1,09 | +1,38 | sì |
| V4 MUB | 13,47% | −33,96% | 0,68 | −0,81 | −1,80 | −0,77 | no |
| V5 PFF | 16,17% | −35,35% | 0,79 | +1,70 | +1,19 | +3,52 | no |
| V6 controllo (+10 sedute) | 12,07% | −36,16% | 0,59 | −1,84 | −2,15 | −0,68 | no |

**Lettura:** (1) criterio **no** (discesa di marzo 2020 peggiore di 0,30 punti); (2) 2008-2015 positiva **sì**; (3) netto di IEF **no** (−0,69); (4) sopra il 95° dei calendari a caso **sì** (99,8°); (5) V6 non guadagna **sì**.
**La domanda vera:** non è solo IEF: beta 0,50, residuo lordo +0,86 l'anno (t 2,39; 2008-2015 +1,69, t 2,51), ma costi e interessi (circa 1,55) lo superano. Se anche beta × IEF paga le stesse spese: +0,09 (lettura accanto, non decide).
**Caso:** la lettura intera passa in 3 calendari a caso su 1.000 e in 0 spostati su 20; V1 batte per aggiunta il 99,8% dei casuali (media loro −1,24) e tutti gli spostati. V6 «non guadagna» nel 94% dei casuali: prova poco.
**Esame (V1):** anni non positivi 2018 e 2022, t robusto 2,56 (2,28 con il tetto), probabilità di battere lo SPY 0,54. Nessuna variante passa. «Aggiunta» contro zero: t 1,36.
**153 sugli stessi giorni** (IEF 100%): col suo codice 16,12%, discesa −32,70%, aggiunta +1,52 (riprodotta); con gli interessi dal regolamento come qui 15,93%, −32,74%, +1,35. V1 della 158 rende 0,57 punti l'anno in meno (t −1,08); correlazione delle aggiunte 0,78 (2008-2015: 0,10).
**Accanto (V1):** senza debito +1,83 (discesa −33,94%, criterio no); con costi 0,05% sui cinque fondi (`stock/README.md`) +0,06, criterio no. 2022: −22,7% contro −24,5%. Leva massima 2,055, 91 notti sopra 2.
**Per anno, V1 netto di IEF:** positivo solo nel 2016 (+0,40) e 2023 (+0,77); 2020 −1,96, 2024 −1,87.
**Registro:** `varianti.csv`, 24 righe, nessuna fallita: 6 varianti, 5 misure accanto, 2 controlli sul caso; il giro delle 11 righe è ripetuto perché dopo il primo ho corretto il t della «conto meno SPY» (era diviso per radice di 252) e aggiunto i t per finestra; rendimenti identici (`risultati/*_giro1.json`).
**Anomalie:** ad Alpaca mancano stacchi (IEF 16, TIP 11); scarti Yahoo-Alpaca fino a 4 punti (LQD, marzo 2020); MUB e MBB a 45 milioni al giorno nel 2016; lo studio del 2024 citato nelle regole non è stato trovato.
**Non misurata:** l'ora 15:40. **Verifiche:** `verifiche_prova158.py` 7 su 7.
