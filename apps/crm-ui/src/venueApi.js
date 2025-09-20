export async function telStatus(venue_id){
  const r = await fetch(`/api/venue/tel/status/${venue_id}`)
  if(!r.ok) throw new Error('telStatus failed'); return r.json()
}
export async function telConnect(payload){
  const r = await fetch('/api/venue/tel/connect', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)})
  if(!r.ok) throw new Error('telConnect failed'); return r.json()
}
export async function telDisconnect(venue_id){
  const r = await fetch(`/api/venue/tel/disconnect/${venue_id}`, {method:'POST'})
  if(!r.ok) throw new Error('telDisconnect failed'); return r.json()
}
export async function promoterPerfByEvent(event_id){
  const r = await fetch(`/api/venue/promoters/performance/by_event/${event_id}`)
  if(!r.ok) throw new Error('promoterPerfByEvent failed'); return r.json()
}
