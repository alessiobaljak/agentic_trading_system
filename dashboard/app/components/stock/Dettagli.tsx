'use client';

import { useState } from 'react';
import { discesaMassima, mesiDellaStrategia, profittoNelPeriodo, risultatiGiornalieri, type Periodo } from '../../lib/dettagli';
import { spostaGiorno } from '../../lib/strategie';
import { ETICHETTE_TIPO, Pannello, Pesi, Riquadro, giornoBreve, pct, soldi, useAdesso } from '../comuni';
import MesePerMese from '../dettagli/MesePerMese';
import Profitto, { SceltaPeriodo } from '../dettagli/Profitto';
import RisultatoGiorni from '../dettagli/RisultatoGiorni';
import { PassatoInNumeri } from './Archivio';
import ContoDemo from './ContoDemo';
import type { NotteDemo } from './dati';
import { AvvisoGiro, ContoSecondoDemo, StrategieDentro } from './SecondoDemo';
import { PASSATO, STRATEGIE_AZIONI, defAzioni, inParole, useStrategieAzioni, type LineaPaper } from './elenco';

/**
 * La pagina «Dettagli» delle azioni, speculare a quella crypto (components/dettagli/Dettagli.tsx) e con gli stessi pezzi: in cima si sceglie la
 * strategia, sotto i numeri, il profitto, mese per mese, giorno per giorno, le posizioni, l'ultimo cambio e, per i demo, il conto.
 */
const classe = (x: number | null | undefined) => (x == null || Math.abs(x) < 0.00005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');

/** Le prove la cui versione misurata in tabella non è quella che gira nel paper: i loro numeri del passato stanno solo in «Mese per mese». */
const ALTRA_VERSIONE = ['60', '60x2', '61', '61veloce', '13x2'];

const PASSATO_INFO: Record<string, string> = {
  demo1: 'Prima della partenza sul demo: la regola rifatta sui prezzi veri dello SPY, spese comprese, fino all\'11 dicembre 2026.',
  demo176: 'Prima della partenza: la strategia rifatta sui prezzi veri delle aste, fino all\'11 dicembre 2026. Il demo compra e vende a mercato: è normale che renda meno.',
  demo2: 'Prima della partenza: le quattro strategie insieme rifatte sui prezzi veri, a leva 2, con le spese e il prestito al 6,75% l\'anno, fino all\'11 dicembre 2026.',
};

function UltimoCambio({ l }: { l: LineaPaper }) {
  const c = l.cambi[l.cambi.length - 1];
  if (l.posizioni.lunghi != null) {
    return (
      <Pannello titolo="L'ultima notte" destra={giornoBreve(Object.keys(l.giorni).sort().pop())}
        info="Le azioni si scelgono ogni sera e si chiudono tutte la mattina dopo: le posizioni sono nuove ogni giorno.">
        <div className="cr-riquadri">
          <Riquadro nome="Comprate" valore={l.posizioni.lunghi} />
          <Riquadro nome="Vendute" valore={l.posizioni.corti ?? 0} />
          {l.posizioni.leva ? <Riquadro nome="Leva" valore={l.posizioni.leva} /> : null}
        </div>
      </Pannello>
    );
  }
  return (
    <Pannello titolo="Ultimo cambio" destra={c ? giornoBreve(c.giorno) : null}>
      {!c ? <p className="cr-nota">Nessun cambio dalla partenza ({giornoBreve(l.partenza)}).</p> : (
        <div className="cr-riquadri">
          <Riquadro nome="Prima" valore={inParole(c.prima)} />
          <Riquadro nome="Dopo" valore={inParole(c.dopo)} />
          <Riquadro nome="Cambi dalla partenza" valore={l.cambi.length} />
        </div>
      )}
    </Pannello>
  );
}

function NottiDemo({ dati }: { dati: NotteDemo }) {
  const ultime = [...(dati.notti ?? [])].reverse().slice(0, 10);
  return (
    <Pannello titolo="Le ultime notti" destra={<>in guadagno <b>{dati.buone ?? 0} su {dati.quante ?? 0}</b></>}
      info="«Alle aste»: gli stessi titoli e le stesse quantità ai prezzi ufficiali delle aste di chiusura e di apertura. La differenza è quello che costano gli ordini a mercato del conto demo. Senza le spese.">
      <div className="cr-riquadri">
        {ultime.map((n) => (
          <Riquadro key={n.chiusura} nome={`Uscita ${giornoBreve(n.uscita)}`} valore={pct(n.pct / 100)} cls={classe(n.pct / 100)}
            info={`${n.titoli} titoli. In dollari ${soldi(n.lordo, '$')}${n.aste == null ? '' : `, alle aste ${soldi(n.aste, '$')}`}.`} />
        ))}
      </div>
    </Pannello>
  );
}

export default function Dettagli({ pagina, onPagina }: { pagina: string | undefined; onPagina: (p: string) => void }) {
  const def = defAzioni(pagina) ?? STRATEGIE_AZIONI[0];
  const adesso = useAdesso();
  const tutte = useStrategieAzioni(adesso);
  const d = tutte.di[def.ramo];
  const [periodo, setPeriodo] = useState<Periodo>(30);
  const m = d.metriche;
  // il giorno «in corso» dei grafici: quello di oggi solo per il primo demo a borsa aperta; gli altri hanno solo giorni chiusi
  const oggi = d.inCorso ? d.ultimo : d.ultimo ? spostaGiorno(d.ultimo, 1) : null;
  const dd = discesaMassima(def, d.dr);
  const giorni = risultatiGiornalieri(def, d.dr, oggi, periodo === 'inizio' ? Infinity : periodo);
  const profitto = profittoNelPeriodo(def, d.dr, oggi, periodo);
  const fine = profitto ? profitto.punti[profitto.punti.length - 1] : null;
  const su = giorni.filter((g) => !g.inCorso && g.r > 0).length;
  const chiusi = giorni.filter((g) => !g.inCorso).length;
  const mesi = mesiDellaStrategia(def, d.dr, d.ultimo, PASSATO);
  const l = d.linea;
  const demo1 = def.pagina === 'demo1';
  const demo2 = def.pagina === 'demo2';
  const pesi = l && l.posizioni.lunghi == null ? Object.fromEntries(Object.entries(l.posizioni).filter(([, w]) => Math.abs(w) > 1e-6)) : null;
  const borsa = demo2 ? (tutte.demo2.conto.spy ? tutte.demo2.conto.spy.pct / 100 : null) : l?.borsa ?? null;

  return (
    <>
      <nav className="cr-scelta" role="tablist" aria-label="strategia">
        {STRATEGIE_AZIONI.map((x) => (
          <button key={x.ramo} role="tab" aria-selected={x.ramo === def.ramo} onClick={() => onPagina(x.pagina)}>
            <span className="cr-chiave" style={{ background: x.colore }} aria-hidden="true" />
            {x.breve}
          </button>
        ))}
      </nav>

      {demo2 && <AvvisoGiro dati={tutte.demo2} adesso={adesso} />}
      <Pannello titolo={def.nome} colore={def.colore} info={def.descrizione}
        etichetta={<span className={`cr-etichetta ${def.tipo}`} style={def.tipo === 'demo' ? { borderColor: def.colore } : undefined}>{ETICHETTE_TIPO[def.tipo]}</span>}>
        {!d.dr.arrivato ? <p className="cr-nota">Lettura…</p> : !d.dr.stato ? (
          <p className="cr-nota">{def.tipo === 'demo' ? 'Nessun dato ancora dal servizio sulla macchina.' : 'In attesa del primo giorno di calcolo.'}</p>
        ) : (
          <div className="cr-riquadri">
            <Riquadro nome="Valore" valore={soldi(m.valore, '$')} />
            <Riquadro nome={d.etichettaOggi} valore={pct(m.oggi)} cls={classe(m.oggi)} />
            <Riquadro nome={m.setteEtichetta} valore={pct(m.sette)} cls={classe(m.sette)} />
            <Riquadro nome="Dall'inizio" valore={pct(m.dallInizio)} cls={classe(m.dallInizio)} info={`Da ${soldi(m.base, '$', 0)}${def.tipo === 'paper' ? ' virtuali' : ''}.`} />
            {borsa != null && <Riquadro nome="La borsa, stessi giorni" valore={pct(borsa)} cls={classe(borsa)} info="Lo SPY, il fondo delle 500 aziende americane più grandi, tenuto fermo." />}
            <Riquadro nome="Discesa massima" valore={pct(dd)} cls={classe(dd)} info="La caduta più grande da un massimo, sui valori di fine giorno." />
            {l && (l.spese >= 0
              ? <Riquadro nome="Spese pagate" valore={soldi(l.spese, '$')} info="Commissioni e costi simulati, dall'inizio." />
              : <Riquadro nome="Interessi incassati" valore={soldi(-l.spese, '$')} info="Gli interessi sui contanti fermi, più grandi delle spese." />)}
            {l && <Riquadro nome="Posizione" valore={pesi && Object.keys(pesi).length > 1 ? `${Object.keys(pesi).length} fondi` : l.posizioni.lunghi != null ? `${l.posizioni.lunghi} · ${l.posizioni.corti}` : inParole(l.posizioni)} />}
            <Riquadro nome="Giorni in guadagno" valore={m.giorniTot ? `${m.giorniSu} su ${m.giorniTot}` : '—'} />
          </div>
        )}
      </Pannello>

      {profitto && fine && (
        <Pannello titolo="Il profitto" destra={<><b>{pct(fine.p)}</b> · {fine.guadagno >= 0 ? '+' : '−'}{soldi(Math.abs(fine.guadagno), '$')}</>}
          info={profitto.dalCapitale ? `Dal capitale di partenza (${soldi(profitto.punti[0].valore, '$', 0)}).` : `Dalla chiusura del ${giornoBreve(profitto.dal)}.`}>
          <SceltaPeriodo periodo={periodo} onPeriodo={setPeriodo} />
          <Profitto def={def} dati={profitto} />
        </Pannello>
      )}

      {mesi && (
        <Pannello titolo="Mese per mese" destra="guadagno in % e portafoglio da 10.000"
          info={PASSATO_INFO[def.pagina] ?? 'Prima della partenza nel paper: la strategia rifatta sui prezzi veri, spese comprese, fino all\'11 dicembre 2026 (le stesse serie del suo esame). Poi i giorni seguiti nel paper.'}>
          <MesePerMese dati={mesi} pieno={[0.12, 0.08]} chi={def.tipo === 'demo' ? 'demo' : 'paper'}
            avviso="Fra l'11 dicembre 2026 e la partenza mancano pochi giorni: non sono contati." />
        </Pannello>
      )}

      {giorni.length > 0 && (
        <Pannello titolo="Giorno per giorno" destra={chiusi ? <>in guadagno <b>{su} su {chiusi}</b></> : null}
          info="Il risultato di ogni giorno di borsa sul giorno registrato prima, nel periodo scelto; il giorno in corso è più chiaro.">
          <SceltaPeriodo periodo={periodo} onPeriodo={setPeriodo} />
          <RisultatoGiorni def={def} giorni={giorni} />
        </Pannello>
      )}

      {pesi && (
        <Pannello titolo="Le posizioni" info="Quanto del capitale c'è in ogni fondo; sopra il 100% in tutto vuol dire con soldi presi in prestito.">
          {Object.keys(pesi).length ? <Pesi pesi={pesi} comprate="Comprati" vendute="Venduti" /> : <p className="cr-nota">In contanti: nessun fondo in questo momento.</p>}
        </Pannello>
      )}
      {l && <UltimoCambio l={l} />}

      {def.pagina === 'demo176' && tutte.azioni?.demo_notte?.notti?.length ? <NottiDemo dati={tutte.azioni.demo_notte} /> : null}
      {demo2 && <StrategieDentro dati={tutte.demo2} />}
      {demo1 && <ContoDemo dati={tutte.azioni} />}
      {demo2 && <ContoSecondoDemo dati={tutte.demo2} />}
      {def.numero != null && !ALTRA_VERSIONE.includes(def.pagina) && <PassatoInNumeri numero={def.numero} />}
    </>
  );
}
