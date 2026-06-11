import { useState, useEffect } from "react";

const API = "http://127.0.0.1:7000";

export default function App() {
  const [status, setStatus] = useState(null);
  const [events, setEvents] = useState([]);
  const [polls, setPolls] = useState([]);
  const [config, setConfig] = useState({
    api_url: "https://api.coindesk.com/v1/bpi/currentprice.json",
    poll_interval: 30,
    condition_field: "bpi.USD.rate_float",
    condition_operator: ">",
    condition_value: 50000,
  });
  const [message, setMessage] = useState("");

  const fetchStatus = async () => {
    try {
      const r = await fetch(`${API}/status`);
      const d = await r.json();
      setStatus(d);
    } catch { setMessage("Cannot connect to backend on port 7000."); }
  };

  const fetchEvents = async () => {
    try {
      const r = await fetch(`${API}/events`);
      const d = await r.json();
      setEvents(d.events || []);
    } catch {}
  };

  const fetchPolls = async () => {
    try {
      const r = await fetch(`${API}/polls`);
      const d = await r.json();
      setPolls(d.polls || []);
    } catch {}
  };

  useEffect(() => {
    fetchStatus(); fetchEvents(); fetchPolls();
    const interval = setInterval(() => {
      fetchStatus(); fetchEvents(); fetchPolls();
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleStart = async () => {
    await fetch(`${API}/start`, { method: "POST" });
    setMessage("Agent started!"); fetchStatus();
  };

  const handleStop = async () => {
    await fetch(`${API}/stop`, { method: "POST" });
    setMessage("Agent stopped."); fetchStatus();
  };

  const handleConfigUpdate = async () => {
    await fetch(`${API}/config`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(config)
    });
    setMessage("Config updated!"); fetchStatus();
  };

  const s = { page:{minHeight:"100vh",background:"#0a0a0f",color:"#e0e0f0",fontFamily:"Inter,sans-serif",padding:"32px 20px"},
    card:{background:"#13131a",border:"1px solid #1e1e2e",borderRadius:"12px",padding:"24px",marginBottom:"16px"},
    label:{fontSize:"11px",fontWeight:700,letterSpacing:"0.15em",textTransform:"uppercase",color:"#505068",marginBottom:"8px"},
    title:{fontSize:"22px",fontWeight:700,color:"#f0f0fa",marginBottom:"4px"},
    sub:{fontSize:"13px",color:"#6060788",color:"#606078",marginBottom:"24px"},
    row:{display:"flex",gap:"12px",flexWrap:"wrap"},
    input:{background:"#0a0a0f",border:"1px solid #2a2a3e",borderRadius:"8px",padding:"9px 14px",fontSize:"13px",color:"#d0d0e8",flex:1,minWidth:"160px"},
    btn:{padding:"10px 20px",borderRadius:"8px",border:"none",fontWeight:600,fontSize:"13px",cursor:"pointer"},
    startBtn:{background:"#22c55e",color:"#fff"},
    stopBtn:{background:"#ef4444",color:"#fff"},
    saveBtn:{background:"#7c6af5",color:"#fff"},
    badge:{padding:"4px 10px",borderRadius:"6px",fontSize:"12px",fontWeight:600},
    running:{background:"rgba(34,197,94,0.15)",color:"#4ade80"},
    stopped:{background:"rgba(239,68,68,0.15)",color:"#f87171"},
    eventItem:{padding:"10px 0",borderBottom:"1px solid #1a1a28",fontSize:"13px",color:"#9090a8"},
  };

  return (
    <div style={s.page}>
      <div style={{maxWidth:"800px",margin:"0 auto"}}>
        <h1 style={s.title}>🔍 API Monitoring Agent</h1>
        <p style={s.sub}>Polls a public API and detects conditions in real time.</p>

        {message && <div style={{...s.card,borderColor:"#7c6af5",color:"#a78bfa",fontSize:"13px"}}>{message}</div>}

        {/* STATUS */}
        <div style={s.card}>
          <p style={s.label}>Agent Status</p>
          <div style={s.row}>
            <span style={{...s.badge, ...(status?.is_running ? s.running : s.stopped)}}>
              {status?.is_running ? "● RUNNING" : "● STOPPED"}
            </span>
            <button style={{...s.btn,...s.startBtn}} onClick={handleStart}>Start Agent</button>
            <button style={{...s.btn,...s.stopBtn}} onClick={handleStop}>Stop Agent</button>
          </div>
          {status && (
            <div style={{marginTop:"14px",fontSize:"13px",color:"#6060788",color:"#606078",display:"flex",gap:"24px",flexWrap:"wrap"}}>
              <span>Last polled: {status.last_polled ? new Date(status.last_polled).toLocaleTimeString() : "Never"}</span>
              <span>Last value: {status.last_value ?? "—"}</span>
              <span>Total events: {status.total_events}</span>
              <span>Total polls: {status.total_polls}</span>
            </div>
          )}
        </div>

        {/* CONFIG */}
        <div style={s.card}>
          <p style={s.label}>Configuration</p>
          <div style={{display:"flex",flexDirection:"column",gap:"10px"}}>
            <div style={s.row}>
              <div style={{flex:2}}>
                <p style={{fontSize:"11px",color:"#505068",marginBottom:"4px"}}>API URL</p>
                <input style={{...s.input,width:"100%"}} value={config.api_url}
                  onChange={e => setConfig({...config, api_url: e.target.value})} />
              </div>
              <div style={{flex:1}}>
                <p style={{fontSize:"11px",color:"#505068",marginBottom:"4px"}}>Poll Interval (seconds)</p>
                <input style={{...s.input,width:"100%"}} type="number" value={config.poll_interval}
                  onChange={e => setConfig({...config, poll_interval: parseInt(e.target.value)})} />
              </div>
            </div>
            <div style={s.row}>
              <div style={{flex:2}}>
                <p style={{fontSize:"11px",color:"#505068",marginBottom:"4px"}}>Condition Field (dot notation)</p>
                <input style={{...s.input,width:"100%"}} value={config.condition_field}
                  onChange={e => setConfig({...config, condition_field: e.target.value})} />
              </div>
              <div style={{flex:1}}>
                <p style={{fontSize:"11px",color:"#505068",marginBottom:"4px"}}>Operator</p>
                <select style={{...s.input,width:"100%"}} value={config.condition_operator}
                  onChange={e => setConfig({...config, condition_operator: e.target.value})}>
                  <option>{">"}</option><option>{"<"}</option>
                  <option>{"=="}</option><option>{">="}</option><option>{"<="}</option>
                </select>
              </div>
              <div style={{flex:1}}>
                <p style={{fontSize:"11px",color:"#505068",marginBottom:"4px"}}>Threshold Value</p>
                <input style={{...s.input,width:"100%"}} type="number" value={config.condition_value}
                  onChange={e => setConfig({...config, condition_value: parseFloat(e.target.value)})} />
              </div>
            </div>
            <button style={{...s.btn,...s.saveBtn,alignSelf:"flex-start"}} onClick={handleConfigUpdate}>
              Save Configuration
            </button>
          </div>
        </div>

        {/* EVENTS */}
        <div style={s.card}>
          <p style={s.label}>Detected Events ({events.length})</p>
          {events.length === 0
            ? <p style={{fontSize:"13px",color:"#404058"}}>No events detected yet. Start the agent to begin monitoring.</p>
            : events.slice().reverse().map((e, i) => (
              <div key={i} style={s.eventItem}>
                <span style={{color:"#f472b6"}}>[{new Date(e.timestamp).toLocaleTimeString()}]</span>{" "}
                {e.message} — Value: <span style={{color:"#a78bfa"}}>{e.value}</span>
              </div>
            ))
          }
        </div>

        {/* POLL HISTORY */}
        <div style={s.card}>
          <p style={s.label}>Recent Polls ({polls.length})</p>
          {polls.length === 0
            ? <p style={{fontSize:"13px",color:"#404058"}}>No polls yet.</p>
            : polls.slice().reverse().slice(0,10).map((p, i) => (
              <div key={i} style={s.eventItem}>
                <span style={{color:"#38bdf8"}}>[{new Date(p.timestamp).toLocaleTimeString()}]</span>{" "}
                Value: <span style={{color:"#c4b5fd"}}>{p.value ?? "error"}</span>
                {p.condition_met && <span style={{color:"#f472b6",marginLeft:"8px"}}>⚡ Condition met</span>}
                {p.error && <span style={{color:"#f87171",marginLeft:"8px"}}>Error: {p.error}</span>}
              </div>
            ))
          }
        </div>
      </div>
    </div>
  );
}