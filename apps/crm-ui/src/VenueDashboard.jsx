import { useEffect, useState } from 'react'
import { listVenues, listEventsByVenue, getInventory, getBookings } from './venueApi'
import { telStatus, telConnect, telDisconnect, promoterPerfByEvent } from './venueApi'

export default function VenueDashboard() {
    const [venues, setVenues] = useState([])
    const [venueId, setVenueId] = useState('')
    const [events, setEvents] = useState([])
    const [eventId, setEventId] = useState('')
    const [inventory, setInventory] = useState([])
    const [bookings, setBookings] = useState([])
    const [tel, setTel] = useState({ status: 'DISCONNECTED' })
    const [promoters, setPromoters] = useState([])

    useEffect(() => { (async () => { setVenues(await listVenues()) })() }, [])
    useEffect(() => {
        (async () => {
            if (!venueId) return
            setEvents(await listEventsByVenue(venueId))
            setTel(await telStatus(venueId))
        })()
    }, [venueId])
    useEffect(() => {
        (async () => {
            if (!eventId) return
            setInventory(await getInventory(eventId))
            setBookings(await getBookings(eventId))
            // promoter perf only if TEL connected
            if (tel.status === 'CONNECTED') {
                setPromoters(await promoterPerfByEvent(eventId))
            } else {
                setPromoters([])
            }
        })()
    }, [eventId, tel.status])

    async function doConnect() {
        const api_base = prompt('TEL API base URL', 'https://api.telapp.example')
        const api_key = prompt('TEL API key')
        if (!api_base || !api_key) return
        await telConnect({ venue_id: venueId, mode: 'pull', config: { api_base, api_key } })
        setTel(await telStatus(venueId))
    }
    async function doDisconnect() {
        await telDisconnect(venueId)
        setTel(await telStatus(venueId))
    }

    return (
        <div className="container">
            <h2>Venue Dashboard</h2>
            <div className="row" style={{ gap: 8, alignItems: 'center' }}>
                <select value={venueId} onChange={e => setVenueId(e.target.value)}>
                    <option value="">Select venue…</option>
                    {venues.map(v => <option key={v.id} value={v.id}>{v.name} — {v.city || ''}</option>)}
                </select>
                {venueId && (
                    <div className="card" style={{ padding: '8px 12px' }}>
                        <strong>TEL:</strong> {tel.status}
                        {tel.status !== 'CONNECTED' ? (
                            <button style={{ marginLeft: 10 }} onClick={doConnect}>Connect TEL</button>
                        ) : (
                            <button style={{ marginLeft: 10 }} onClick={doDisconnect}>Disconnect</button>
                        )}
                    </div>
                )}
                <select value={eventId} onChange={e => setEventId(e.target.value)} disabled={!events.length}>
                    <option value="">Select event…</option>
                    {events.map(ev => <option key={ev.id} value={ev.id}>{ev.name} ({new Date(ev.starts_at).toLocaleString()})</option>)}
                </select>
            </div>

            <div className="grid">
                <div className="card">
                    <h3>Inventory</h3>
                    {Table(inventory)}
                </div>
                <div className="card">
                    <h3>Bookings</h3>
                    {Table(bookings)}
                </div>
                <div className="card">
                    <h3>Promoter Performance {tel.status !== 'CONNECTED' && <span className="muted">(connect TEL to view)</span>}</h3>
                    {promoters.length ? Table(promoters) : <div className="muted">No promoter data.</div>}
                </div>
            </div>
        </div>
    )
}

function Table(rows) {
    if (!rows?.length) return <div className="muted">No data</div>
    const cols = Object.keys(rows[0])
    return <table><thead><tr>{cols.map(c => <th key={c}>{c}</th>)}</tr></thead>
        <tbody>{rows.map((r, i) => <tr key={i}>{cols.map(c => <td key={c}>{fmt(r[c])}</td>)}</tr>)}</tbody></table>
}
function fmt(v) { return typeof v === 'number' ? (Math.round(v * 100) / 100).toString() : v }
