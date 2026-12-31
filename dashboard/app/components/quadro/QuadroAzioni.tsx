'use client';

import { useMemo } from 'react';
import { punti, useAdesso } from '../../lib/conti';
import { serieConOggi } from '../../lib/strategie';
import { borsaStessiGiorni } from '../dettagli/DettagliAzioni';
import { STRATEGIE_AZIONI, useStrategieAzioni } from '../stock/elenco';
import Quadro, { type VoceQuadro } from './Quadro';
import Voce from './Voce';

/** Il quadro delle azioni, speculare a quello delle crypto: gli stessi numeri delle schede (stock/elenco.ts). Le strategie senza dati non ci sono; i demo sono fuori dalla classifica, come nelle crypto (31 dicembre 2026). */
export default function QuadroAzioni() {
  const adesso = useAdesso();
  const tutte = useStrategieAzioni(adesso);
  const voci = useMemo<VoceQuadro[]>(() => STRATEGIE_AZIONI.filter((def) => def.tipo !== 'demo').flatMap((def) => {
    const d = tutte.di[def.ramo];
    if (!d?.dr.stato) return [];
    const m = d.metriche;
    const borsa = borsaStessiGiorni(def, tutte);
    const contro = borsa != null && m.dallInizio != null ? m.dallInizio - borsa : null;
    return [{
      chiave: def.ramo, nome: def.nome, breve: def.breve, colore: def.colore, tipo: def.tipo, unita: def.unita, link: `#azioni/dettagli/${def.pagina}`,
      valore: m.valore, oggi: m.oggi, sette: m.sette, inizio: m.dallInizio, ultima: { numero: contro, testo: contro == null ? '—' : punti(contro), segno: true }, serie: serieConOggi(d.dr),
    }];
  }), [tutte]);
  if (!STRATEGIE_AZIONI.some((def) => def.tipo !== 'demo')) {
    return (
      <>
        <div className="ag-testa"><h1>Nessuna strategia accesa</h1><p>Nel paper entra solo chi passa tutte le prove senza nemmeno un anno in perdita.</p></div>
        <p className="cr-nota">La ricerca continua ogni giorno: a che punto è si vede in <a href="#azioni/agenti">Agenti</a>. Quelle tolte, con tutto il loro storico, sono in <a href="#azioni/archivio">Archivio</a>.</p>
      </>
    );
  }
  const battito = tutte.azioni?.battito ?? null;
  const eta = battito != null ? Math.max(0, adesso - battito) : null;
  const soglia = tutte.azioni?.soglia_battito_s ?? 1800;
  return (
    <>
      <Voce area="azioni" voci={voci} vivo={tutte.azioni ? eta != null && eta < soglia : null} />
      <Quadro voci={voci} nomeOggi="Ultimo giorno" nomeUltima="Contro la borsa" quando="nell'ultimo giorno" eta={eta} soglia={soglia}
        nota="Solo il paper; i demo sono qui sotto. L'ultimo giorno di borsa di ognuna, aggiornato dopo la chiusura. «Contro la borsa»: i punti in più o in meno dello SPY negli stessi giorni. Tocca il nome di una colonna per ordinare, una riga per i dettagli." />
    </>
  );
}
