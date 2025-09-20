import { useEffect, useState } from 'react'
import { fetchIS, fetchBS, fetchCF } from './api'

export default function Finance(){
  const [isr,setIsr]=useState([]); const [bs,setBs]=useState([]); const [cf,setCf]=useState([])
  useEffect(()=>{ (async()=>{ setIsr(await fetchIS()); setBs(await fetchBS()); setCf(await fetchCF()); })(); },[])
  return (
    <div className="container">
      <h2>Financials</h2>
      <div className="grid">
        <div className="card"><h3>Income Statement (Monthly)</h3>{Table(isr)}</div>
        <div className="card"><h3>Balance Sheet (Point-in-Time)</h3>{Table(bs)}</div>
        <div className="card"><h3>Cash Flow (Monthly)</h3>{Table(cf)}</div>
      </div>
    </div>
  )
}
function Table(rows){
  if(!rows?.length) return <div className="muted">No data</div>
  const cols = Object.keys(rows[0])
  return <table><thead><tr>{cols.map(c=><th key={c}>{c}</th>)}</tr></thead>
    <tbody>{rows.map((r,i)=><tr key={i}>{cols.map(c=><td key={c}>{fmt(r[c])}</td>)}</tr>)}</tbody></table>
}
function fmt(v){ return typeof v==='number' ? (Math.round(v*100)/100).toString() : v }
