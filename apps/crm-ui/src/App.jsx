import Finance from './Finance'
/* ... */
const [tab,setTab]=useState('dashboard')
/* ... */
<div className="row" style={{gap:8}}>
  <button onClick={()=>setTab('dashboard')}>Dashboard</button>
  <button onClick={()=>setTab('kanban')}>Kanban CRM</button>
  <button onClick={()=>setTab('finance')}>Finance</button>
</div>
{tab==='finance' ? <Finance/> : tab==='kanban' ? <Kanban/> : <Dashboard/>}
