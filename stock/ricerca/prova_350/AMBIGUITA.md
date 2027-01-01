# Prova 350: letture scelte prima di ogni rendimento (1° gennaio 2027)

1. **Notti**: quelle dell'originale dopo `pulita`, giorno prima del 31/12/2024.
2. **VIX(g−1)**: l'ultima chiusura di `p34_yahoo_VIX.csv` con data strettamente prima di g. Mediana e 80° percentile (interpolazione lineare) su tutte le chiusure dal 2000 fino a quella compresa; per V2 le ultime 252 chiusure fino a quella compresa. «Sopra» = strettamente maggiore.
3. **Titoli e quote**: le posizioni sono quelle dell'originale (fetta di 200 $); le quote sono la parte intera di `m` × 200 / (`P1` × 1,01). Una posizione dell'originale con zero quote resta con zero quote.
4. **Lordo oltre 200%**: lordo = Σ quote × `ch` / 10.000; se supera 2, le quote di quella notte diventano la parte intera di quote × 2 / lordo.
5. **Debito**: 6,75% / 360 × giorni della tavola × la parte di comprato (Σ quote × `ch`) oltre 10.000 $.
6. **Contanti**: buono del Tesoro × massimo fra 0 e 1 − `m`/2, con l'`m` voluto della notte.
7. **Somma fissa**: media semplice dell'`m` voluto sulle notti; stesso codice, stessa regola sul lordo.
8. **Condizione 2**: Sharpe oltre i contanti di V0 maggiore o uguale a quello dell'originale.
9. **Condizioni 3 e 4**: le due probabilità come nella 348 (`contro`): Sharpe di V0 sopra quello del confronto, e probabilità con lo sconto per 3 versioni sulla serie differenza; per la 3 le differenze sono ogni versione meno il **suo** confronto a somma fissa, per la 4 ogni versione meno lo SPY.
10. **Condizione 6**: 1.000 scorrimenti di `np.roll` della serie di `m` di V0, passo intero a caso fra 60 e notti − 60 (seme 350), con ripetizioni possibili; si conta chi ha guadagno annuo composto maggiore o uguale a V0.
11. **Anni in perdita, mesi in guadagno, SPY**: come nella 348 (`AMBIGUITA.md` di quella prova, punti 8, 9 e 10).
12. **Commissioni e interessi l'anno**: media per notte × 252, in dollari.
