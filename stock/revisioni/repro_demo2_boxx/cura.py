"""Una cura possibile, provata solo su una copia: python3 cura.py <copia di esegui.py>. Il file del repository non si tocca da qui."""
import sys
from pathlib import Path
f=Path(sys.argv[1]).resolve(); assert "agentic_trading_system" not in str(f), "solo su una copia"; t=f.read_text()
def cambia(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
# 1. vendita di tutto eseguita in parte: quello che resta e' ancora di chi l'aveva
cambia('''    k = resto / somma if somma > 0 else 0.0
    note = []
    if somma <= 0 and resto > 1e-9:
''','''    note = []
    avevano = sum(max(float(parti[s].get(campo, 0.0)), 0.0) for s in liberi)
    if somma <= 0 and resto > 1e-9 and avevano > 0:
        note.append(f"vendita eseguita in parte: {resto:g} quote restano a chi le aveva")
        liberi = {s: max(float(parti[s].get(campo, 0.0)), 0.0) for s in liberi}
        somma = avevano
    k = resto / somma if somma > 0 else 0.0
    if somma <= 0 and resto > 1e-9:
''')
# 2. un ordine sul fondo ancora in volo o aperto ferma solo il fondo
cambia('''            blocchi.append(f"ordine in volo {volo['id_cliente']} ancora «{o.get('status')}»")''','''            (note if sim == PARCHEGGIO else blocchi).append(f"ordine in volo {volo['id_cliente']} ancora «{o.get('status')}»")''')
cambia('''    if aperti:
''','''    aperti_fondo = [o for o in aperti if o.get("symbol") == PARCHEGGIO]
    aperti = [o for o in aperti if o.get("symbol") != PARCHEGGIO]
    if aperti:
''')
cambia('''        if sim in stato["in_volo"]:
            b.append(f"ordine in volo su {sim}")''','''        if sim in stato["in_volo"] or (sim == PARCHEGGIO and aperti_fondo):
            b.append(f"ordine in volo su {sim}")''')
# 3. l'ordine sul fondo non riuscito non fa cadere il giro
cambia('''        ordine = cliente.ordina(sim, qta, lato, idc)
        ordini.append(ordine)
        r["id_ordine"] = ordine.get("id", "")
        o = aspetta(cliente, ordine["id"], dormi)
''','''        try:
            ordine = cliente.ordina(sim, qta, lato, idc)
            ordini.append(ordine)
            r["id_ordine"] = ordine.get("id", "")
            o = aspetta(cliente, ordine["id"], dormi)
        except Exception as e:                                 # noqa: BLE001
            if sim != PARCHEGGIO:
                raise
            r["stato"] = f"esito non letto ({type(e).__name__}): si chiude al giro dopo"
            continue
''')
f.write_text(t)
