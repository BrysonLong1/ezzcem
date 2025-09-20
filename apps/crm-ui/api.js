export async function fetchAcq(params = {}) {
    const qs = new URLSearchParams(params).toString()
    const res = await fetch(`/api/metrics/kpi/acquisition${qs ? `?${qs}` : ''}`)
    if (!res.ok) throw new Error('Failed to fetch acquisition KPI')
    return res.json()
}
export async function fetchConv(params = {}) {
    const qs = new URLSearchParams(params).toString()
    const res = await fetch(`/api/metrics/kpi/conversion${qs ? `?${qs}` : ''}`)
    if (!res.ok) throw new Error('Failed to fetch conversion KPI')
    return res.json()
}
export async function fetchRev(params = {}) {
    const qs = new URLSearchParams(params).toString()
    const res = await fetch(`/api/metrics/kpi/revenue${qs ? `?${qs}` : ''}`)
    if (!res.ok) throw new Error('Failed to fetch revenue KPI')
    return res.json()
}

// Thompson Sampling service
export async function bayesObserve(campaign, arm, reward) {
    const res = await fetch('/api/bayes/observe', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ campaign, arm, reward })
    })
    if (!res.ok) throw new Error('Bayes observe failed')
    return res.json()
}

export async function bayesRecommend(campaign) {
    const res = await fetch('/api/bayes/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ campaign })
    })
    if (!res.ok) throw new Error('Bayes recommend failed')
    return res.json()
}
