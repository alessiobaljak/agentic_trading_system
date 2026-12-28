"""Le due ricerche del 2011-2015 che la SEC aveva rifiutato, e la conferma sui moduli SC TO-I con «exchange offer» e «odd-lot»."""
import json, completezza as C
D = C.F.parent; A = (("2011-01-01", "2013-06-30"), ("2013-07-01", "2015-12-31"))
C.cerca(['"exchange offer" "odd-lot" "proration" "split-off"', '"split-off" "exchange offer" "withdrawn" "proration"'], "425,8-K", D / "completezza_3a.json", anni=A, massimo=200)
C.cerca(['"exchange offer" "odd-lots"', '"exchange offer" "odd-lot"', '"exchange offer" "fewer than 100 shares"'], "SC TO-I", D / "completezza_3b.json", massimo=300)
for f in ("completezza_3a.json", "completezza_3b.json"): print(f, "; ".join(f"{e['prima'][:7]} {k.split('  (')[0][:32]}" for k, e in sorted(json.loads((D / f).read_text()).items(), key=lambda x: x[1]["prima"])))
