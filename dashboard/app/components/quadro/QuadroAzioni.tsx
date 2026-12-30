'use client';

import { useMemo } from 'react';
import { useAdesso } from '../../lib/conti';
import { discesaMassima } from '../../lib/dettagli';
import { serieConOggi } from '../../lib/strategie';
import { STRATEGIE_AZIONI, useStrategieAzioni } from '../stock/elenco';
import Quadro, { type VoceQuadro } from './Quadro';
import Voce from './Voce';

/** Il quadro delle azioni, speculare a quello delle crypto: gli stessi numeri delle schede (stock/elenco.ts). Le strategie senza dati non ci sono. */
export default function QuadroAzioni() {
  const adesso = useAdesso();
  const tutte = useStrategieAzioni(adesso);
  const voci = useMemo<VoceQuadro[]>(() => STRATEGIE_AZIONI.flatMap((def) => {
    const d = tutte.di[def.ramo];
    if (!d?.dr.stato) return [];
    const m = d.metriche;
    return [{
      chiave: def.ramo, nome: def.nome, breve: def.breve, colore: def.colore, tipo: def.tipo, unita: def.unita, link: `#azioni/dettagli/${def.pagina}`,
      valore: m.valore, oggi: m.oggi, sette: m.sette, inizio: m.dallInizio, discesa: discesaMassima(def, d.dr), serie: serieConOggi(d.dr),
    }];
  }), [tutte.di]);
  const battito = tutte.azioni?.battito ?? null;
  const eta = battito != null ? Math.max(0, adesso - battito) : null;
  const soglia = tutte.azioni?.soglia_battito_s ?? 1800;
  return (
    <>
      <Voce area="azioni" voci={voci} vivo={tutte.azioni ? eta != null && eta < soglia : null} />
      <Quadro voci={voci} nomeOggi="Ultimo giorno" quando="nell'ultimo giorno" eta={eta} soglia={soglia}
        nota="L'ultimo giorno di borsa di ognuna: il primo demo si aggiorna a borsa aperta, le altre dopo la chiusura. Tocca il nome di una colonna per ordinare, una riga per i dettagli." />
    </>
  );
}
