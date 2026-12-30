'use client';

import { useMemo } from 'react';
import { STRATEGIE, capitaleNonAncoraPartito, metriche, serieConOggi, type DatiRamo, type DatiStrategie } from '../../lib/strategie';
import Quadro, { type VoceQuadro } from './Quadro';
import Voce from './Voce';

const VUOTO: DatiRamo = { stato: null, giorni: null, ultimoRibilancio: null, arrivato: false };

/**
 * Il quadro delle crypto: gli stessi dati e gli stessi conti delle schede (`metriche`), il conto vero solo quando è acceso. I due conti demo non sono in
 * classifica (scelta del proprietario, 30 dicembre 2026): sul demo mancano monete e i prezzi sono suoi, servono a provare che gli ordini partano bene.
 */
export default function QuadroCrypto({ dati, adesso }: { dati: DatiStrategie; adesso: number }) {
  const voci = useMemo<VoceQuadro[]>(() => STRATEGIE.filter((s) => s.tipo !== 'demo' || s.finto).flatMap((def) => {
    const d = dati.rami[def.ramo] ?? VUOTO;
    const spento = d.stato?.equity == null || capitaleNonAncoraPartito(def, d.stato) != null;
    if (spento && def.tipo === 'vero') return [];
    const m = metriche(def, d, adesso);
    return [{
      chiave: def.ramo, nome: def.nome, breve: def.breve, colore: def.colore, tipo: def.finto ? 'paper' : def.tipo, unita: def.unita,
      link: def.tipo === 'vero' ? null : `#crypto/dettagli/${def.pagina}`, valore: spento ? null : m.valore, oggi: spento ? null : m.oggi, sette: spento ? null : m.sette,
      inizio: spento ? null : m.dallInizio, ultima: spento || !m.giorniTot ? { numero: null, testo: '—' } : { numero: m.giorniSu / m.giorniTot, testo: `${m.giorniSu} su ${m.giorniTot}` }, serie: spento ? {} : serieConOggi(d),
    }];
  }), [dati.rami, adesso]);
  const eta = dati.battito != null ? Math.max(0, adesso - dati.battito) : null;
  return (
    <>
      <Voce area="crypto" voci={voci} vivo={dati.battitoArrivato ? eta != null && eta < 900 : null} />
      <Quadro voci={voci} nomeOggi="Oggi" nomeUltima="Giorni buoni" quando="oggi" eta={eta}
        nota="Ci sono i conti che usano i prezzi veri di Binance; i due demo sono qui sotto. «Oggi» è il giorno UTC in corso, «giorni buoni» quelli chiusi in guadagno. Una strategia più giovane di sette giorni mostra quelli che ha. Tocca il nome di una colonna per ordinare, una riga per i dettagli." />
    </>
  );
}
