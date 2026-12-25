'use client';

import { RigaStatoBase, durataFa, useAdesso, type AvvisoStato } from '../comuni';
import { useAzioni } from './dati';

/** In cima a ogni pagina delle azioni, come «Bot vivo» per le crypto: il servizio sulla macchina è vivo? E gli allarmi accesi. */
export default function StatoAzioni() {
  const { dati, arrivato } = useAzioni();
  const adesso = useAdesso();
  const avvisi: AvvisoStato[] = Object.entries(dati?.allarmi ?? {})
    .filter(([, a]) => a && a.testo)
    .map(([k, a]) => ({
      chiave: k, titolo: k === 'demo2' ? 'Secondo demo' : k === 'demo_notte' ? 'Notte fra azioni' : 'Servizio delle azioni',
      dettaglio: `${a!.testo}${a!.ora ? ` (${durataFa(adesso, a!.ora)})` : ''}`,
    }));
  if (dati?.demo?.bloccato) avvisi.push({ chiave: 'bloccato', titolo: 'Conto demo bloccato', dettaglio: 'Alpaca dice che il conto non può operare' });
  return (
    <RigaStatoBase battito={dati?.battito ?? null} arrivato={arrivato} adesso={adesso} sogliaS={dati?.soglia_battito_s ?? 1800}
      nomeVivo="Servizio vivo" nomeFermo="Servizio fermo?" aggiornato={dati?.demo?.aggiornato ?? null} aggiornatoNome="conto letto"
      avvisi={avvisi} nessunAvviso="Nessun allarme sui conti demo." />
  );
}
