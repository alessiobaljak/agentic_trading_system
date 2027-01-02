'use client';

import { useMemo, useState } from 'react';
import { GIRI, prossimaVolta } from '../../lib/agenti';
import {
  discesaMassima, mesiDellaStrategia, ordiniLimite, profittoNelPeriodo, risultatiGiornalieri, type Periodo, speseEFunding, useDettaglio, type Caso, type Crollo, type Operazione, type RibilancioDettaglio,
} from '../../lib/dettagli';
import {
  STRATEGIE, capitaleNonAncoraPartito, decideIlLunedi, defDi, durataFa, giornoBreve, giornoUtc, testoInAttesa, metriche, nomeMoneta, oraItaliana, pct, soldi, useAdesso, useSerie,
  useStrategie, type Confronto, type DatiRamo, type DefStrategia, type StatoRamo,
} from '../../lib/strategie';
import Paper6 from '../Paper6';
import CurveA100, { type SerieCurva } from '../comuni/CurveA100';
import { Info } from '../comuni/Info';
import { Pannello, Riquadro } from '../comuni/Pannello';
import Pesi from '../comuni/Pesi';
import Andamento from './Andamento';
import ConfrontoGiorni from './ConfrontoGiorni';
import { Cornice, Fatti, FraQuanto, Ritratto, type VoceElenco } from './Cornice';
import MesePerMese from './MesePerMese';

/**
 * La pagina «Dettagli» delle crypto, rifatta il 30 dicembre 2026 (il proprietario: «la sezione dettagli è rimasta come prima, riesci a rifare anche quella?
 * [...] il grafico strategia a confronto perché sta in strategie e non dettagli?»): la prima voce mette tutte a confronto, le altre raccontano una strategia
 * alla volta: chi è, l'andamento con i giorni, cosa tiene, l'ultimo cambio, mese per mese dal 2021. I numeri di tutte insieme stanno in Strategie.
 */
export const CONFRONTO = 'confronto';
export const SCELTE = STRATEGIE.filter((s) => s.tipo !== 'vero');
const VOCI: VoceElenco[] = [
  { id: CONFRONTO, nome: 'Tutte a confronto', gruppo: 'Insieme' },
  ...SCELTE.map((s) => ({ id: s.pagina, nome: s.breve, colore: s.colore, gruppo: s.tipo === 'demo' && !s.finto ? 'Demo: prova degli ordini' : 'Paper' })),
];

const classe = (x: number | null | undefined) =>
  x == null || Math.abs(x) < 0.00005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu';

function soldiConSegno(x: number | null, unita: '$' | 'USDT'): string {
  if (x == null || !Number.isFinite(x)) return '—';
  const n = soldi(Math.abs(x), unita);
  return Math.abs(x) < 0.005 ? n : `${x > 0 ? '+' : '−'}${n}`;
}

function Monete({ nomi }: { nomi: string[] }) {
  return (
    <div className="cr-gettoni">
      {nomi.map((n) => <span key={n} className="cr-gettone">{nomeMoneta(n)}</span>)}
    </div>
  );
}

function Ribilancio({ def, r }: { def: DefStrategia; r: RibilancioDettaglio }) {
  const ora = r.piazzati ?? r.eseguito;
  const rifiutati = (r.rifiutati ?? []).map((x) => (typeof x === 'string' ? x : x.simbolo ?? '?'));
  const mancanti = r.monete_mancanti_sul_demo ?? [];
  const limite = r.limite;
  return (
    <Pannello
      titolo={decideIlLunedi(def) ? 'Ultimo cambio (il lunedì)' : 'Ultimo ribilancio'}
      destra={ora ? oraItaliana(ora) : giornoBreve(r.chiave.slice(0, 10))}
    >
      <div className="cr-riquadri">
        <Riquadro nome="Entrate" valore={r.entrate ?? '—'} />
        <Riquadro nome="Uscite" valore={r.uscite ?? '—'} />
        {def.tipo === 'demo' ? (
          <>
            <Riquadro nome="Ordini" valore={r.ordini ?? '—'} />
            {limite?.ordini ? <Riquadro nome="Eseguiti a limite" valore={`${limite.eseguiti_a_limite ?? 0} su ${limite.ordini}`} /> : null}
          </>
        ) : (
          <>
            {limite?.variazioni ? <Riquadro nome="Eseguiti a limite" valore={`${limite.eseguite ?? 0} su ${limite.variazioni}`} /> : null}
            {r.costo != null && <Riquadro nome="Spese del giro" valore={soldi(r.costo, def.unita)} />}
          </>
        )}
        {r.sotto_il_minimo?.variazioni != null && (
          <Riquadro nome="Sotto il minimo" valore={`${r.sotto_il_minimo.variazioni} (${pct(r.sotto_il_minimo.valore_in_frazione_del_conto, 1).replace('+', '')})`}
            info="Variazioni troppo piccole per i minimi di Binance: non si eseguono; fra parentesi il loro valore sul conto." />
        )}
      </div>
      {rifiutati.length > 0 && (<><div className="cr-etichetta-riga">Rifiutate da Binance</div><Monete nomi={rifiutati} /></>)}
      {mancanti.length > 0 && (<><div className="cr-etichetta-riga">Mancanti sul demo</div><Monete nomi={mancanti} /></>)}
    </Pannello>
  );
}

function ContoDemo({ s, confronto, finto }: { s: StatoRamo; confronto: Confronto | null; finto?: boolean }) {
  const dif = (confronto?.differenze ?? []) as { simbolo: string; scarto: number; voluto?: number; vero?: number }[];
  return (
    <Pannello titolo={finto ? 'Il conto' : 'Il conto demo'}>
      <div className="cr-riquadri">
        <Riquadro nome="Massimo toccato" valore={soldi(s.massimo, 'USDT')} sotto={`adesso ${pct(s.dal_massimo)}`} />
        {s.saldo != null && <Riquadro nome="Saldo" valore={soldi(s.saldo, 'USDT')} info="I soldi senza contare i guadagni e le perdite delle posizioni aperte." />}
      </div>
      <div className="cr-etichetta-riga">
        Vere contro volute{confronto?.ora ? ` · ${oraItaliana(confronto.ora)}` : ''}
        <Info>Le monete con una posizione vera lontana da quella voluta oltre il 2% del conto.</Info>
      </div>
      {!confronto ? <p className="cr-sotto" style={{ margin: 0 }}>—</p> : dif.length === 0 ? (
        <p className="cr-sotto" style={{ margin: 0 }}>Nessuna moneta oltre il 2%</p>
      ) : (
        <table className="cr-tabella">
          <thead><tr><th>Moneta</th><th>Voluta</th><th>Vera</th><th>Scarto</th></tr></thead>
          <tbody>
            {dif.map((x) => (
              <tr key={x.simbolo}>
                <td>{nomeMoneta(x.simbolo)}</td>
                <td>{pct(x.voluto, 1)}</td>
                <td>{pct(x.vero, 1)}</td>
                <td>{pct(x.scarto, 1)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Pannello>
  );
}

const TIPO_EVENTO: Record<string, string> = { N3: 'moneta nuova', E4: 'funding al tetto' };

/** Le monete di tendenza: ogni riga è una moneta venduta con le dieci comprate accanto. Il risultato è sui prezzi, prima di spese e funding (che sono nel conto). */
function Casi({ casi }: { casi: Caso[] }) {
  const aperti = casi.filter((c) => c.stato === 'aperto').sort((a, b) => a.ingresso - b.ingresso);
  const chiusi = casi.filter((c) => c.stato === 'chiuso' && !c.incompleto).sort((a, b) => (b.uscita ?? 0) - (a.uscita ?? 0)).slice(0, 15);
  const altre = (c: Caso) => (c.gambe ?? []).slice(1).map((g) => nomeMoneta(g.s)).join(', ');
  return (
    <Pannello titolo="Le vendite" info="Ogni volta vende 60 USDT della moneta entrata in lista e compra dieci altre monete da 6 USDT, tirate a sorte. Il risultato è la somma dei due lati, prima di spese e funding. Il giudizio a 100 e a 300 casi si fa sul calcolo della ricerca, che conta anche i casi saltati quando ce ne sono già 12 aperti.">
      <div className="cr-etichetta-riga">Aperte <b>{aperti.length}</b></div>
      {aperti.length === 0 ? <p className="cr-sotto" style={{ margin: 0 }}>nessuna</p> : (
        <table className="cr-tabella">
          <thead><tr><th>Venduta</th><th>Esce entro</th></tr></thead>
          <tbody>{aperti.map((c) => <tr key={c.id}><td>{nomeMoneta(c.s)}<span className="cr-fase">con {altre(c)}</span></td><td>{oraItaliana(c.ingresso + 72 * 3600)}</td></tr>)}</tbody>
        </table>
      )}
      <div className="cr-etichetta-riga">Chiuse, le ultime <b>{chiusi.length}</b></div>
      {chiusi.length === 0 ? <p className="cr-sotto" style={{ margin: 0 }}>nessuna</p> : (
        <table className="cr-tabella">
          <thead><tr><th>Venduta</th><th>Risultato</th><th>Chiusa il</th></tr></thead>
          <tbody>
            {chiusi.map((c) => (
              <tr key={c.id}>
                <td>{nomeMoneta(c.s)}<span className="cr-fase">{c.stop ? 'stop a +25%' : 'tre giorni'}</span></td>
                <td className={classe(c.lordo)}>{pct(c.lordo)}</td>
                <td>{c.uscita ? oraItaliana(c.uscita) : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Pannello>
  );
}

const USCITA_CROLLO: Record<string, string> = { limite: 'rimbalzo', apertura: 'rimbalzo', tempo: 'dopo 24 ore', sparita: 'tolta dal listino' };

function Crolli({ crolli }: { crolli: Crollo[] }) {
  const aperti = crolli.filter((c) => c.px == null).sort((a, b) => a.entrata - b.entrata);
  const chiusi = crolli.filter((c) => c.px != null).sort((a, b) => (b.uscita ?? 0) - (a.uscita ?? 0)).slice(0, 15);
  return (
    <Pannello titolo="Gli acquisti" info="Ogni acquisto è il 10% del conto, con altrettanto Bitcoin venduto per non dipendere dal mercato. Al massimo 10 insieme, qualcuno in più se si riempiono negli stessi secondi. Il risultato è al netto di spese e funding.">
      <div className="cr-etichetta-riga">Aperti <b>{aperti.length}</b></div>
      {aperti.length === 0 ? <p className="cr-sotto" style={{ margin: 0 }}>nessuno</p> : (
        <table className="cr-tabella">
          <thead><tr><th>Moneta</th><th>Esce entro</th></tr></thead>
          <tbody>{aperti.map((c) => <tr key={c.id}><td>{nomeMoneta(c.s)}<span className="cr-fase">{soldi(c.valore, 'USDT', 0)}</span></td><td>{oraItaliana(c.entrata + 24 * 3600 + 300)}</td></tr>)}</tbody>
        </table>
      )}
      <div className="cr-etichetta-riga">Chiusi, gli ultimi <b>{chiusi.length}</b></div>
      {chiusi.length === 0 ? <p className="cr-sotto" style={{ margin: 0 }}>nessuno</p> : (
        <table className="cr-tabella">
          <thead><tr><th>Moneta</th><th>Risultato</th><th>Chiuso il</th></tr></thead>
          <tbody>
            {chiusi.map((c) => (
              <tr key={c.id}>
                <td>{nomeMoneta(c.s)}<span className="cr-fase">{USCITA_CROLLO[c.tipo ?? ''] ?? c.tipo}</span></td>
                <td className={classe(c.netto)}>{soldiConSegno(c.netto ?? 0, 'USDT')}</td>
                <td>{c.uscita ? oraItaliana(c.uscita) : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Pannello>
  );
}

function Eventi({ aperte, chiuse }: { aperte: Operazione[]; chiuse: Operazione[] }) {
  const ordinate = [...chiuse].sort((a, b) => (b.uscita ?? 0) - (a.uscita ?? 0)).slice(0, 10);
  return (
    <Pannello titolo="Le operazioni" info="Ogni operazione vende la moneta e compra Bitcoin per lo stesso valore (il 5% del capitale).">
      <div className="cr-etichetta-riga">Aperte <b>{aperte.length}</b></div>
      {aperte.length === 0 ? <p className="cr-sotto" style={{ margin: 0 }}>nessuna</p> : (
        <table className="cr-tabella">
          <thead><tr><th>Moneta</th><th>Ora</th><th>Esce il</th></tr></thead>
          <tbody>
            {aperte.map((x) => (
              <tr key={x.id}>
                <td>{nomeMoneta(x.simbolo)}<span className="cr-fase">{TIPO_EVENTO[x.tipo ?? ''] ?? x.tipo}</span></td>
                <td className={classe(x.rendimento_ora)}>{pct(x.rendimento_ora)}</td>
                <td>{giornoBreve(x.uscita_giorno)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <div className="cr-etichetta-riga">Chiuse, le ultime <b>{ordinate.length}</b></div>
      {ordinate.length === 0 ? <p className="cr-sotto" style={{ margin: 0 }}>nessuna</p> : (
        <table className="cr-tabella">
          <thead><tr><th>Moneta</th><th>Risultato</th><th>Chiusa il</th></tr></thead>
          <tbody>
            {ordinate.map((x) => (
              <tr key={x.id}>
                <td>{nomeMoneta(x.simbolo)}<span className="cr-fase">{x.motivo ?? TIPO_EVENTO[x.tipo ?? '']}</span></td>
                <td className={classe(x.rendimento)}>{pct(x.rendimento)}</td>
                <td>{x.uscita ? giornoBreve(new Date(x.uscita).toISOString().slice(0, 10)) : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Pannello>
  );
}

/** Tutte le strategie dallo stesso punto: il grafico che prima stava in Strategie, senza i due demo come la classifica, e le candidate del programma 6. */
function TutteAConfronto() {
  const dati = useStrategie();
  const adesso = useAdesso();
  const serie = useSerie(dati.rami);
  const aggiornato = dati.rami.paper_g1?.stato?.aggiornato;
  const curve = useMemo<SerieCurva[]>(
    () => SCELTE.filter((s) => s.tipo === 'paper' && !s.finto).map((s) => ({ chiave: s.ramo, nome: s.breve, colore: s.colore, giorni: serie[s.ramo] ?? {} })),
    [serie],
  );
  return (
    <>
      <CurveA100 curve={curve} oggi={giornoUtc(aggiornato ?? adesso)} periodi />
      <Paper6 />
    </>
  );
}

/** Quando decide la prossima volta: F5 e le sue versioni il lunedì, G1 e le sue ogni giorno a mezzanotte UTC. */
const prossima = (def: DefStrategia) => {
  const giro = GIRI.crypto.find((g) => g.nome === (decideIlLunedi(def) ? 'Il bot decide F5' : 'Il bot decide G1'))!;
  return (adesso: number) => prossimaVolta(giro, adesso);
};

function Una({ def }: { def: DefStrategia }) {
  const d = useDettaglio(def);
  const adesso = useAdesso();
  const [periodo, setPeriodo] = useState<Periodo>(30);
  const dr: DatiRamo = { stato: d.stato, giorni: d.giorni, ultimoRibilancio: null, arrivato: d.arrivato };
  const s = d.stato;
  const m = metriche(def, dr, adesso);
  const { spese, funding } = speseEFunding(def, d);
  const ol = ordiniLimite(def, s);
  const profitto = profittoNelPeriodo(def, dr, m.giornoDiOggi, periodo);
  const giorni = risultatiGiornalieri(def, dr, m.giornoDiOggi, Infinity);
  const eventi = def.ramo === 'paper_eventi';
  // il demo prima del primo acquisto: lo stato ha i numeri del conto intero, non quelli del conto con cui lavorerà
  const inAttesa = capitaleNonAncoraPartito(def, s);
  const conNumeri = !inAttesa && !!s && s.equity != null;
  const mesi = mesiDellaStrategia(def, inAttesa ? { ...dr, stato: null, giorni: null } : dr, m.giornoDiOggi);
  const frase = !d.arrivato ? 'Lettura…' : inAttesa ? testoInAttesa(def, inAttesa) : conNumeri ? null : s?.stato ?? 'Spento o non ancora partito.';
  const conto = def.tipo === 'demo' && !def.rete && !def.casi && !def.crolli && conNumeri;

  return (
    <>
      <Ritratto nome={def.nome} colore={def.colore} tipo={def.finto ? 'paper' : def.tipo} etichetta={def.finto ? 'simulato, prezzi veri' : undefined}
        descrizione={def.capitale ? `${def.descrizione} ${def.capitale}` : def.descrizione} valore={m.valore} unita={def.unita} inizio={m.dallInizio} frase={frase}>
        {conNumeri && (
          <Fatti voci={[
            !!s!.stato && s!.stato !== 'acceso' && { nome: 'Stato', valore: s!.stato, cls: 'cr-vecchio' },
            { nome: 'Partita con', valore: soldi(m.base, def.unita, 0), sotto: m.primoGiorno ? `il ${giornoBreve(m.primoGiorno)}` : null },
            eventi ? { nome: 'Operazioni aperte', valore: (s!.aperte_n3 ?? 0) + (s!.aperte_e4 ?? 0) }
              : { nome: 'Tiene', valore: `${s!.long ?? 0} comprate, ${s!.short ?? 0} vendute` },
            eventi && { nome: 'Operazioni chiuse', valore: s!.chiuse ?? 0, sotto: s!.rendimento_medio != null ? `in media ${pct(s!.rendimento_medio)}` : null },
            !eventi && !def.rete && !def.casi && !def.crolli && { nome: 'Prossima decisione', valore: <FraQuanto calcola={prossima(def)} />, sotto: decideIlLunedi(def) ? 'il lunedì' : 'ogni notte' },
            def.rete && { nome: 'Ordini in attesa', valore: s!.ordini_in_attesa ?? 0 },
            def.rete && { nome: 'Operazioni chiuse', valore: s!.operazioni_chiuse ?? 0 },
            def.casi && { nome: 'Vendite aperte', valore: `${s!.casi_aperti ?? 0} di 12`, sotto: s!.casi_in_attesa ? `${s!.casi_in_attesa} in arrivo` : null },
            def.casi && { nome: 'Vendite chiuse', valore: s!.operazioni_chiuse ?? 0, sotto: s!.media_a_caso != null ? `in media ${pct(s!.media_a_caso)}, ${s!.stop ?? 0} con lo stop` : 'il primo giudizio a 100' },
            def.crolli && { nome: 'Acquisti chiusi', valore: s!.operazioni_chiuse ?? 0, sotto: s!.media_a_caso != null ? `in media ${pct(s!.media_a_caso)}` : 'il primo controllo a 60' },
            def.crolli && s!.pieni != null && { nome: <>Ordini pieni<Info etichetta="che cosa sono gli ordini pieni">Quante volte sotto il nostro prezzo è passata almeno la quantità del nostro ordine. Sul passato 99 su 100: sotto 90 ci si ferma.</Info></>, valore: pct(s!.pieni, 0).replace('+', ''), sotto: `su ${s!.misurati}` },
            spese != null && {
              nome: <>Spese pagate<Info etichetta="che cosa sono le spese">{def.finto ? 'Le commissioni di Binance: 0,02% per gli ordini in attesa, 0,05% a mercato.'
                : def.tipo === 'demo' ? 'Commissioni vere del conto demo, dalla partenza della fase.' : 'Commissioni simulate, dall\'inizio.'}</Info></>,
              valore: soldi(spese, def.unita),
            },
            funding != null && { nome: <>Funding<Info etichetta="che cos'è il funding">Positivo: incassato; negativo: pagato.</Info></>, valore: soldiConSegno(funding, def.unita), cls: classe(funding) },
            ol && { nome: <>Ordini limite<Info etichetta="che cosa sono gli ordini limite">Gli ordini al prezzo fissato eseguiti entro un&apos;ora; gli altri vanno a mercato.</Info></>, valore: `${ol.eseguiti} su ${ol.totali}` },
            s!.aggiornato != null && { nome: 'Aggiornata', valore: durataFa(adesso, s!.aggiornato!) },
          ]} />
        )}
      </Ritratto>

      {!inAttesa && profitto && (
        <Andamento def={def} profitto={profitto} giorni={giorni} discesa={discesaMassima(def, dr)} periodo={periodo} onPeriodo={setPeriodo}
          info={`Il risultato di ogni giorno UTC è sul giorno prima; quello in corso è più chiaro. ${profitto.dalCapitale
            ? `La curva parte dal capitale (${soldi(Number(s?.[def.base] ?? 0), def.unita, 0)}).` : `La curva parte dalla chiusura del ${giornoBreve(profitto.dal)}.`}`} />
      )}

      <div className="dt-due">
        {d.pesi && Object.keys(d.pesi).length > 0 && (
          <Pannello titolo={def.tipo === 'demo' ? 'Le monete volute' : 'Le monete'}
            info={def.tipo === 'demo'
              ? `${def.finto ? 'Il conto' : 'Il demo'} segue la decisione di ${defDi(def.segue ?? 'paper_g1').nome}: questi sono i suoi pesi, in percentuale del capitale.`
              : 'Il peso di ogni moneta, in percentuale del capitale.'}>
            <Pesi pesi={d.pesi} />
          </Pannello>
        )}
        {(d.ribilancio || conto) && (
          <div className="dt-pila">
            {d.ribilancio && <Ribilancio def={def} r={d.ribilancio} />}
            {conto && <ContoDemo s={s!} confronto={d.confronto} finto={def.finto} />}
          </div>
        )}
      </div>

      {eventi && <Eventi aperte={d.aperte} chiuse={d.chiuse} />}
      {def.casi && d.arrivato && <Casi casi={d.casi} />}
      {def.crolli && d.arrivato && <Crolli crolli={d.crolli} />}

      {d.arrivato && mesi && !def.casi && (
        <Pannello titolo="Mese per mese dal 2021"
          info={eventi
            ? 'Prima della partenza nel bot: gli eventi dal 2021 con il 5% del capitale ciascuno, il risultato diviso in parti uguali sui giorni in cui erano aperti. Poi i numeri veri del bot.'
            : def.crolli ? 'La strategia rifatta sui prezzi di Binance dal 2021 al 2026, con spese e funding. Il 10 ottobre 2025 il conto è sceso del 54% dentro la giornata prima di chiudere a −12%. Poi i numeri veri del bot.'
            : def.rete ? 'La strategia rifatta sui prezzi di Binance dal 2021 al 27 dicembre 2026, con ogni ordine del 2% del conto, spese e funding. Poi i numeri veri del bot, dal 28 dicembre 2026.'
            : `Prima della partenza nel bot: la strategia rifatta sui prezzi di Binance, al 300%, con spese e funding e con lo stop a −35%${def.tipo === 'demo' ? '' : ' (lo stop il conto virtuale non ce l\'ha)'}. Poi i numeri veri del bot, che fino ai primi di dicembre 2026 lavorava al 200%.`}>
          <MesePerMese dati={mesi} nota={def.senzaPassato ? 'Il 2025 e il 2026 fino al 27 dicembre mancano apposta: questa strategia è nuova e quei mesi non sono ancora stati calcolati.' : undefined} />
        </Pannello>
      )}

      {def.ramo === 'demo_binance' && <ConfrontoGiorni />}
    </>
  );
}

export default function Dettagli({ pagina, onPagina }: { pagina: string | undefined; onPagina: (p: string) => void }) {
  const def = SCELTE.find((s) => s.pagina === pagina);
  return (
    <Cornice voci={VOCI} scelta={def?.pagina ?? CONFRONTO} onScelta={onPagina}>
      {def ? <Una key={def.ramo} def={def} /> : <TutteAConfronto />}
    </Cornice>
  );
}
