"""Seconda ricerca: prospetti (S-4, 424B3) e comunicati (425) di scambi con la precedenza sotto 100 azioni, e offerte ritirate."""
import completezza as C
D = C.F.parent
C.cerca(['"odd-lots" "exchange offer" "will not be subject to proration"', '"odd-lot" "split-off" "exchange offer"', '"tenders for exchange by holders of fewer than 100 shares"', '"exchange offer" "upper limit" "final proration factor"', '"exchange offer" "subject to proration" "less than 100 shares" "exchange ratio"'], "S-4,S-4/A,424B3,424B1,S-1/A", D / "completezza_prospetti.json", massimo=300)
C.cerca(['"exchange offer" "odd-lot" "proration" "split-off"', '"exchange offer" "upper limit" "proration factor"', '"terminated the exchange offer" "split-off"', '"split-off" "exchange offer" "withdrawn"', '"split-off exchange offer"'], "425,8-K", D / "completezza_comunicati.json", massimo=300)
