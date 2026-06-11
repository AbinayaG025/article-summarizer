import { useState, useEffect, useRef } from "react";

const AGENTS = ["Agent Alpha", "Agent Beta", "Agent Gamma"];
const WS_URL = "ws://127.0.0.1:6000/ws/logs";

const LEVEL_STYLE = {
  INFO:    { color: "#93c5fd", bg: "rgba(147,197,253,0.08)" },
  WARNING: { color: "#fbbf24", bg: "rgba(251,191,36,0.08)"  },
  ERROR:   { color: "#f87171", bg: "rgba(248,113,113,0.08)" },
  SUCCESS: { color: "#4ade80", bg: "rgba(74,222,128,0.08)"  },
};

export default function App() {
  const [logs, setLogs] = useState({ "Agent Alpha": [], "Agent Beta": [], "Agent Gamma": [] });
  const [connected, setConnected] = useState(false);
  const [totalCount, setTotalCount] = useState(0);
  const wsRef = useRef(null);
  const bottomRefs = useRef({});

  useEffect(() => {
    connect();
    return () => wsRef.current?.close();
  }, []);

  const connect = () => {
    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => { setConnected(false); setTimeout(connect, 3000); };
    ws.onerror = () => setConnected(false);

    ws.onmessage = (e) => {
      const entry = JSON.parse(e.data);
      setLogs(prev => {
        const updated = { ...prev };
        const agentLogs = [...(updated[entry.agent] || []), entry];
        if (agentLogs.length > 100) agentLogs.shift();
        updated[entry.agent] = agentLogs;
        return updated;
      });
      setTotalCount(c => c + 1);
    };
  };

  // Auto-scroll each panel to bottom
  useEffect(() => {
    AGENTS.forEach(agent => {
      const el = bottomRefs.current[agent];
      if (el) el.scrollIntoView({ behavior: "smooth" });
    });
  }, [logs]);

  const clearLogs = () => {
    setLogs({ "Agent Alpha": [], "Agent Beta": [], "Agent Gamma": [] });
    setTotalCount(0);
  };

  const s = {
    page: { minHeight:"100vh", background:"#080810", color:"#e0e0f0", fontFamily:"Inter,sans-serif", padding:"28px 20px" },
    header: { display:"flex", justifyContent:"space-between", alignItems:"center", marginBottom:"24px", flexWrap:"wrap", gap:"12px" },
    title: { fontSize:"20px", fontWeight:700, color:"#f0f0fa" },
    badge: { padding:"5px 12px", borderRadius:"6px", fontSize:"12px", fontWeight:600 },
    connected: { background:"rgba(74,222,128,0.12)", color:"#4ade80", border:"1px solid rgba(74,222,128,0.25)" },
    disconnected: { background:"rgba(248,113,113,0.12)", color:"#f87171", border:"1px solid rgba(248,113,113,0.25)" },
    clearBtn: { padding:"8px 16px", background:"rgba(255,255,255,0.05)", border:"1px solid rgba(255,255,255,0.1)", borderRadius:"8px", color:"#9090a8", fontSize:"13px", cursor:"pointer" },
    grid: { display:"grid", gridTemplateColumns:"repeat(auto-fit, minmax(280px, 1fr))", gap:"16px" },
    panel: { background:"#13131a", border:"1px solid #1e1e2e", borderRadius:"14px", overflow:"hidden", display:"flex", flexDirection:"column", height:"420px" },
    panelHeader: { padding:"14px 18px", borderBottom:"1px solid #1e1e2e", display:"flex", justifyContent:"space-between", alignItems:"center" },
    agentName: { fontSize:"14px", fontWeight:600, color:"#c4b5fd" },
    logCount: { fontSize:"11px", color:"#404058" },
    logBody: { flex:1, overflowY:"auto", padding:"12px 16px" },
    logEntry: { padding:"6px 10px", borderRadius:"6px", marginBottom:"5px", fontSize:"12px", lineHeight:1.5 },
    logTime: { color:"#404058", marginRight:"8px", fontFamily:"monospace" },
    logLevel: { fontWeight:700, marginRight:"8px", fontSize:"10px" },
    logMsg: {},
  };

  return (
    <div style={s.page}>
      <div style={s.header}>
        <div>
          <h1 style={s.title}>🖥️ Agent Log Monitor</h1>
          <p style={{fontSize:"13px",color:"#606078",marginTop:"4px"}}>Real-time log stream from {AGENTS.length} AI agents · {totalCount} total messages</p>
        </div>
        <div style={{display:"flex",gap:"10px",alignItems:"center"}}>
          <span style={{...s.badge, ...(connected ? s.connected : s.disconnected)}}>
            {connected ? "● CONNECTED" : "● DISCONNECTED"}
          </span>
          <button style={s.clearBtn} onClick={clearLogs}>Clear All</button>
        </div>
      </div>

      <div style={s.grid}>
        {AGENTS.map(agent => (
          <div key={agent} style={s.panel}>
            <div style={s.panelHeader}>
              <span style={s.agentName}>{agent}</span>
              <span style={s.logCount}>{logs[agent]?.length || 0} logs</span>
            </div>
            <div style={s.logBody}>
              {(logs[agent] || []).length === 0
                ? <p style={{fontSize:"12px",color:"#303048",textAlign:"center",marginTop:"40px"}}>Waiting for logs…</p>
                : (logs[agent] || []).map((entry, i) => {
                    const lvl = LEVEL_STYLE[entry.level] || LEVEL_STYLE.INFO;
                    return (
                      <div key={i} style={{...s.logEntry, background: lvl.bg}}>
                        <span style={s.logTime}>{entry.timestamp}</span>
                        <span style={{...s.logLevel, color: lvl.color}}>{entry.level}</span>
                        <span style={s.logMsg}>{entry.message}</span>
                      </div>
                    );
                  })
              }
              <div ref={el => bottomRefs.current[agent] = el} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}