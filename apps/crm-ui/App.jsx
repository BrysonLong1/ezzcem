import { useEffect, useMemo, useState } from 'react'
import { fetchAcq, fetchConv, fetchRev, bayesRecommend, bayesObserve } from './api'

function Stat({ label, value, suffix }) {
    return (
        <div className="card">
            <div className="muted">{label}</div>
            <div className="kpi">{value}{suffix || ''}</div>
        </div>
    )
}

function Table({ rows }) {
    if (!rows?.length) return <div className="muted">No data</div>
    const cols = Object.keys(rows[0] || {})
    return (
        <div className="card">
            <table>
                <thead>
                    <tr>{cols.map(c => <th key={c}>{c}</th>)}</tr>
                </thead>
                <tbody>
                    {rows.map((r, i) => (
                        <tr key={i}>
                            {cols.map(c => <td key={c}>{formatCell(r[c])}</td>)}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    )
}

function formatCell(v) {
    if (typeof v === 'number') {
        if (Number.isInteger(v)) return v
        return (Math.round(v * 10000) / 10000).toString()
    }
    return v ?? ''
}

export default function App() {
    const [day, setDay] = useState('')
    const [source, setSource] = useState('')
    const [acq, setAcq] = useState([])
    const [conv, setConv] = useState([])
    const [rev, setRev] = useState([])
    const [loading, setLoading] = useState(false)

    const params = useMemo(() => {
        const p = {}
        if (day) p.day = day
        if (source) p.source = source
        return p
    }, [day, source])

    async function load() {
        setLoading(true)
        try {
            const [a, c, r] = await Promise.all([
                fetchAcq(params),
                fetchConv(params),
                fetchRev(params),
            ])
            setAcq(a)
            setConv(c)
            setRev(r)
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        load()
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [])

    const kpiRollup = useMemo(() => {
        if (!acq?.length) return null
        const totals = acq.reduce((acc, x) => {
            acc.impressions += x.impressions ?? 0
            acc.clicks += x.clicks ?? 0
            acc.spend += x.spend ?? 0
            return acc
        }, { impressions: 0, clicks: 0, spend: 0 })
        const ctr = totals.impressions ? totals.clicks / totals.impressions : 0
        const cpc = totals.clicks ? totals.spend / totals.clicks : 0
        const cpm = totals.impressions ? (totals.spend / totals.impressions) * 1000 : 0

        // revenue / roi
        let revenue = 0, orders = 0, aov = 0, roas = 0, roi = 0, cogs = 0
        if (rev?.length) {
            for (const x of rev) {
                revenue += x.revenue ?? 0
                orders += x.orders ?? 0
                cogs += x.cogs ?? 0
            }
            aov = orders ? revenue / orders : 0
            const spend = totals.spend
            roas = spend ? revenue / spend : 0
            roi = spend ? (revenue - cogs - spend) / spend : 0
        }
        // conv
        let clicks = 0, convOrders = 0, cvr = 0
        if (conv?.length) {
            for (const x of conv) {
                clicks += x.clicks ?? 0
                convOrders += x.orders ?? 0
            }
            cvr = clicks ? convOrders / clicks : 0
        }
        return { ctr, cpc, cpm, cvr, revenue, aov, roas, roi }
    }, [acq, conv, rev])

    async function handleRecommend() {
        const resp = await bayesRecommend('default_campaign')
        alert(`Recommended arm: ${resp.arm} (sample=${(resp.sample ?? 0).toFixed(4)})`)
    }

    async function handleObserve(reward) {
        const arm = prompt('Arm to update (e.g., A, B, C):', 'A') || 'A'
        await bayesObserve('default_campaign', arm, reward ? 1 : 0)
        alert(`Recorded ${reward ? 'success' : 'failure'} for arm ${arm}`)
    }

    return (
        <div className="container">
            <div className="grid">
                <div className="card">
                    <div className="row">
                        <div>
                            <div className="muted">Filters</div>
                            <div className="row">
                                <input type="date" value={day} onChange={e => setDay(e.target.value)} />
                                <select value={source} onChange={e => setSource(e.target.value)}>
                                    <option value="">All Sources</option>
                                    <option value="meta">meta</option>
                                    <option value="google">google</option>
                                    <option value="stripe">stripe</option>
                                </select>
                            </div>
                        </div>
                        <div style={{ display: 'flex', gap: 8, alignItems: 'end' }}>
                            <button onClick={load} disabled={loading}>{loading ? 'Loading…' : 'Refresh'}</button>
                            <button onClick={() => { setDay(''); setSource(''); load(); }}>Clear</button>
                        </div>
                    </div>
                </div>

                <Stat label="CTR" value={kpiRollup ? (kpiRollup.ctr * 100).toFixed(2) : '0.00'} suffix="%" />
                <Stat label="CVR" value={kpiRollup ? (kpiRollup.cvr * 100).toFixed(2) : '0.00'} suffix="%" />
                <Stat label="CPC" value={kpiRollup ? kpiRollup.cpc.toFixed(4) : '0.0000'} />
                <Stat label="CPM" value={kpiRollup ? kpiRollup.cpm.toFixed(4) : '0.0000'} />
                <Stat label="ROAS" value={kpiRollup ? kpiRollup.roas.toFixed(3) : '0.000'} />
                <Stat label="ROI" value={kpiRollup ? kpiRollup.roi.toFixed(3) : '0.000'} />
                <Stat label="Revenue" value={kpiRollup ? kpiRollup.revenue.toFixed(2) : '0.00'} />
                <Stat label="AOV" value={kpiRollup ? kpiRollup.aov.toFixed(2) : '0.00'} />
            </div>

            <div className="grid">
                <div className="card">
                    <div className="row" style={{ justifyContent: 'space-between' }}>
                        <h3 style={{ margin: 0 }}>Bandit Controls</h3>
                        <div className="row" style={{ flex: 'none' }}>
                            <button onClick={handleRecommend}>Recommend Arm</button>
                            <button onClick={() => handleObserve(1)}>Log Success</button>
                            <button onClick={() => handleObserve(0)}>Log Failure</button>
                        </div>
                    </div>
                    <p className="muted">Uses Thompson Sampling service. Try logging successes/failures for arms (A/B/C) and request recommendations.</p>
                </div>
            </div>

            <h3>Acquisition (last rows)</h3>
            <Table rows={acq.slice(0, 100)} />
            <h3>Conversion (last rows)</h3>
            <Table rows={conv.slice(0, 100)} />
            <h3>Revenue (last rows)</h3>
            <Table rows={rev.slice(0, 100)} />
        </div>
    )
}
