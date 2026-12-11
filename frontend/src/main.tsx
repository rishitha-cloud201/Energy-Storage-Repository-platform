import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
type Hour = {hour:number; price_usd_mwh:number; charge_mw:number; discharge_mw:number; energy_mwh:number};
type Result = {net_revenue_usd:number; gross_revenue_usd:number; schedule:Hour[]; run_id:string|null};
function App(){
 const [capacity,C]=useState(20), [power,P]=useState(5), [seed,S]=useState(42);
 const [result,R]=useState<Result|null>(null), [error,E]=useState(''), [busy,B]=useState(false);
 const [risk,Q]=useState<{mean_usd:number;p05_usd:number;p95_usd:number}|null>(null);
 async function run(isRisk:boolean){
  B(true); E('');
  try {
   const response=await fetch(isRisk?'/api/risk':'/api/dispatch',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed,battery:{capacity_mwh:capacity,power_mw:power,initial_mwh:capacity/2}})});
   if(!response.ok) throw new Error('Request failed: '+response.status);
   const data=await response.json(); if(isRisk) Q(data); else R(data);
  } catch(e){E(String(e));} finally{B(false);}
 }
 const money=(n:number)=>n.toLocaleString('en-US',{style:'currency',currency:'USD'});
 return <main><header><small>ENERGY ANALYTICS / RESEARCH LAB</small><h1>Battery dispatch</h1><p>Explore hourly arbitrage using synthetic electricity prices.</p></header>
 <section className="controls"><label>Capacity (MWh)<input type="number" min="1" value={capacity} onChange={e=>C(+e.target.value)}/></label><label>Power (MW)<input type="number" min="1" value={power} onChange={e=>P(+e.target.value)}/></label><label>Random seed<input type="number" min="0" value={seed} onChange={e=>S(+e.target.value)}/></label><button disabled={busy} onClick={()=>run(false)}>Optimize dispatch</button><button disabled={busy} onClick={()=>run(true)}>Analyze risk</button></section>
 {busy&&<p role="status">Solving scenarios…</p>}{error&&<p role="alert">{error}</p>}
 {risk&&<section><h2>Scenario revenue</h2><p>Mean {money(risk.mean_usd)} · P05 {money(risk.p05_usd)} · P95 {money(risk.p95_usd)}</p></section>}
 {result&&<section><h2>Net revenue: {money(result.net_revenue_usd)}</h2><p>Gross revenue: {money(result.gross_revenue_usd)}</p><h3>Stored energy by hour</h3><div className="chart">{result.schedule.map(h=><div key={h.hour} title={h.energy_mwh.toFixed(2)+' MWh'} style={{height:(100*h.energy_mwh/Math.max(1,...result.schedule.map(x=>x.energy_mwh)))+'%'}}/>)}</div><div className="scroll"><table><thead><tr>{['Hour','Price ($/MWh)','Charge (MW)','Discharge (MW)','Energy (MWh)'].map(x=><th key={x}>{x}</th>)}</tr></thead><tbody>{result.schedule.map(h=><tr key={h.hour}>{[h.hour,h.price_usd_mwh,h.charge_mw,h.discharge_mw,h.energy_mwh].map((v,i)=><td key={i}>{v.toFixed(i?2:0)}</td>)}</tr>)}</tbody></table></div></section>}
 <footer>Independent research prototype. Perfect-foresight dispatch is an upper bound, not a trading forecast.</footer></main>
}
createRoot(document.getElementById('root')!).render(<App/>);
