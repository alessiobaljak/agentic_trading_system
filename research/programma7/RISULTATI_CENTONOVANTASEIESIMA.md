# Prova 196 — la volatilità propria delle monete, a settimana come F5 — risultati (12 dicembre 2026)

### Riepilogo
**Non promettente**, nessuna delle due varianti. Cancello 0 passato (non ferma). Periodo di sviluppo: 203 settimane, dall'8 febbraio al 23 dicembre 2024 (+6 giorni). Nessun dato dal 1° gennaio 2025 letto.
Esame in vigore: A anni non positivi 2021 e 2023, t robusto 0,96, probabilità che non sia fortuna 0,00; B anno non positivo 2023, t robusto 0,92, probabilità 0,00. Correlazione con F5 sotto 0,3 per entrambe e il conto regge senza la settimana migliore, ma l'esame non è superato.

### La prova come è scritta e scala di tempo
Regole `research/programma7/CENTONOVANTASEIESIMA.md` (commit d374ad7): ogni lunedì 00:00 UTC, finestra 30 giorni chiusi, minimo 25 giorni validi; A = scarto tipico dei residui di r = a + b·m + e; B = Parkinson; short il quinto con la volatilità più alta, long il più bassa; pesi, banda 20/40, esposizione 200%, ordini limite e costi come F5. Scala: settimanale (lunedì a lunedì), ordini limite con candele a 1 ora.

### Implementazione
`research/programma7/centonovantaseiesima.py` (riusa da `centottantanovesima.py` solo funzioni di servizio: pesi, quota in comune, pesi di G1). Commit di base al calcolo: vedi `research/trials/centonovantaseiesima.csv` (non committato). Lanciare: `python3 -m research.programma7.centonovantaseiesima cancello` poi `prova`. Verifica: `risultati_centonovantaseiesima/VERIFICA.md`.

### Varianti provate
2 (A e B), nessuna fallita. Registro: `research/trials/centonovantaseiesima.csv`.

### Cancello 0 (`risultati_centonovantaseiesima/cancello0.json`)
Monete con segnale per lunedì: mediana 100 (minimo 33 nelle prime settimane). Correlazione per rango media: con il funding a 7 giorni A −0,00 e B +0,08; con il beta a 90 giorni sul Bitcoin A 0,18 e B 0,40; A con B 0,80. Quota di monete in comune (qualunque lato, media sui lunedì): con F5 55% (A) e 55% (B), con G1 57% e 57%; sopra il 60% in 39-74 lunedì su 203; stesso lato 28-32%. Quota dello short già nello short di F5: A 30%, B 32%. Non si ferma.

### Risultati
| | A | B |
|---|---|---|
| settimane | 203 | 203 |
| composto totale | +38,7% | +48,0% |
| composto l'anno | +8,8% | +10,6% |
| Sharpe su 52 settimane | 0,41 | 0,44 |
| discesa più grande | −33,8% | −58,8% |
| anni (2021/22/23/24) | −18,3 / +67,3 / −13,4 / +17,1 | +24,8 / +45,7 / −31,3 / +18,5 |
| lordo, spese, funding l'anno (punti) | 20,1 / 2,4 / 3,1 | 25,4 / 1,9 / 1,3 |
| costo medio per unità di giro | circa 0,1% | circa 0,0% |
| giro medio a settimana | 0,90 | 0,75 |
| correlazione con F5 / G1 | −0,06 / +0,03 | +0,09 / +0,21 |
| Sharpe dopo F5 (t dell'intercetta) | 0,53 (1,05) | 0,26 (0,52) |
| beta sul Bitcoin | −0,03 | −0,16 |
| composto senza la settimana migliore | +16,4% | +8,1% |
| composto senza il 2021 | +69,7% | +18,6% |
Ordini: A 11.880 variazioni, 11.567 col limite, 99 senza candele a 1 ora; B 11.582, 11.268, 108. Gruppo di famiglia (`asticella.gruppi`): 9 G2, 14 M1/M2, 16 M3, 17 M4/M5, 23 M6, 25 M7, 84 G20, 117 EMI, 196 A e B (non il gruppo di B1/52 né di MAX).
Regola di prima del 27 novembre (numero non ufficiale): non promettente per entrambe.

### Variante migliore e sensibilità
Per Sharpe B (0,44) e per anni positivi (3/4), ma con discesa −58,8% e senza la settimana migliore +8%; A più morbida (discesa −33,8%) ma 2/4 anni positivi. Le due sono vicine fra loro (rango 0,80) e danno lo stesso quadro: rendimento lordo positivo, t sotto 1. Nessuna altra variante provata.

### Anomalie e possibili errori
Nessuna nel motore o nei dati. Note: nelle prime settimane del 2021 il segnale c'è solo per 33 monete (l'universo è piccolo); 99-108 variazioni su circa 11.700 senza candele a 1 ora (eseguite a mercato, come il motore ufficiale).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. Primo lunedì: ho letto «30 giorni di storia» dal 4 gennaio 2021 (8 febbraio 2021), come il 189 con 180 giorni; l'alternativa è il 4 gennaio 2021. Cambia 5 settimane, non il quadro.
2. Cancello 0: «sopra 60% si ferma» letto sulla media dei lunedì «qualunque lato» (come il 189); a lunedì singoli ci sono lunedì sopra 60% (39-74 su 203).
3. Residuo con n−1 invece di n−2 (scala diversa solo fra monete con giorni validi diversi).
Letture scelte: tutte nella tabella di VERIFICA.md.
