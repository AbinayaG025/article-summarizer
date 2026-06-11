import { useState, useEffect } from "react";

const BACKEND = "http://127.0.0.1:8000";

export default function App() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [typed, setTyped] = useState("");

  // Typewriter animation for placeholder
  const placeholder = "https://en.wikipedia.org/wiki/Artificial_intelligence";
  useEffect(() => {
    let i = 0;
    const interval = setInterval(() => {
      setTyped(placeholder.slice(0, i));
      i++;
      if (i > placeholder.length) clearInterval(interval);
    }, 35);
    return () => clearInterval(interval);
  }, []);

  const handleSubmit = async () => {
    let fixedUrl = url.trim();
    if (!fixedUrl) { setError("Paste a URL to get started."); return; }
    if (!fixedUrl.startsWith("http://") && !fixedUrl.startsWith("https://")) fixedUrl = "https://" + fixedUrl;
    if (fixedUrl.startsWith("http://")) fixedUrl = fixedUrl.replace("http://", "https://");
    setLoading(true); setError(""); setResult(null);
    try {
      const response = await fetch(`${BACKEND}/summarize`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: fixedUrl }),
      });
      const data = await response.json();
      if (!response.ok) setError(data.detail || "Something went wrong. Try another URL.");
      else setResult(data);
    } catch {
      setError("Backend is not running. Open terminal and run: uvicorn main:app --reload --port 8000");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

        body {
          background: #080810;
          color: #e8e8f0;
          font-family: 'Inter', sans-serif;
          min-height: 100vh;
        }

        /* animated gradient orbs in background */
        .bg-orb1 {
          position: fixed; top: -120px; left: -120px;
          width: 400px; height: 400px; border-radius: 50%;
          background: radial-gradient(circle, rgba(124,106,245,0.18) 0%, transparent 70%);
          animation: float1 8s ease-in-out infinite;
          pointer-events: none; z-index: 0;
        }
        .bg-orb2 {
          position: fixed; bottom: -100px; right: -100px;
          width: 350px; height: 350px; border-radius: 50%;
          background: radial-gradient(circle, rgba(56,189,248,0.12) 0%, transparent 70%);
          animation: float2 10s ease-in-out infinite;
          pointer-events: none; z-index: 0;
        }
        .bg-orb3 {
          position: fixed; top: 40%; left: 60%;
          width: 250px; height: 250px; border-radius: 50%;
          background: radial-gradient(circle, rgba(244,114,182,0.08) 0%, transparent 70%);
          animation: float1 12s ease-in-out infinite reverse;
          pointer-events: none; z-index: 0;
        }
        @keyframes float1 {
          0%,100% { transform: translate(0,0) scale(1); }
          50% { transform: translate(30px, 40px) scale(1.08); }
        }
        @keyframes float2 {
          0%,100% { transform: translate(0,0) scale(1); }
          50% { transform: translate(-25px,-30px) scale(1.06); }
        }

        .page {
          position: relative; z-index: 1;
          max-width: 780px; margin: 0 auto;
          padding: 52px 20px 80px;
        }

        /* ── HEADER ── */
        .header { text-align: center; margin-bottom: 44px; }

        .eyebrow {
          display: inline-flex; align-items: center; gap: 8px;
          font-size: 11px; font-weight: 600; letter-spacing: 0.18em;
          text-transform: uppercase;
          color: #a78bfa;
          background: rgba(124,106,245,0.12);
          border: 1px solid rgba(124,106,245,0.25);
          border-radius: 999px; padding: 5px 14px;
          margin-bottom: 20px;
        }
        .eyebrow-dot {
          width: 6px; height: 6px; border-radius: 50%;
          background: #a78bfa;
          animation: blink 2s ease-in-out infinite;
        }
        @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }

        .header-title {
          font-family: 'Space Grotesk', sans-serif;
          font-size: clamp(34px, 6vw, 54px);
          font-weight: 700;
          line-height: 1.12;
          margin-bottom: 16px;
          color: #f0f0fa;
        }
        .gradient-text {
          background: linear-gradient(135deg, #a78bfa 0%, #38bdf8 50%, #f472b6 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
          background-size: 200% 200%;
          animation: shimmer 4s ease infinite;
        }
        @keyframes shimmer {
          0%{background-position:0% 50%}
          50%{background-position:100% 50%}
          100%{background-position:0% 50%}
        }

        .header-sub {
          font-size: 16px;
          color: #9090a8;
          line-height: 1.65;
          font-weight: 400;
        }

        /* ── INPUT CARD ── */
        .input-card {
          background: rgba(255,255,255,0.04);
          border: 1px solid rgba(255,255,255,0.1);
          border-radius: 18px;
          padding: 20px;
          margin-bottom: 28px;
          backdrop-filter: blur(12px);
        }
        .input-row { display: flex; gap: 10px; }
        .url-input {
          flex: 1;
          background: rgba(0,0,0,0.4);
          border: 1px solid rgba(255,255,255,0.1);
          border-radius: 10px;
          padding: 13px 16px;
          font-size: 14px;
          font-family: 'Inter', sans-serif;
          color: #d0d0e8;
          outline: none;
          transition: border-color 0.25s, box-shadow 0.25s;
        }
        .url-input::placeholder { color: #404058; }
        .url-input:focus {
          border-color: #7c6af5;
          box-shadow: 0 0 0 3px rgba(124,106,245,0.15);
        }
        .btn {
          background: linear-gradient(135deg, #7c6af5 0%, #38bdf8 100%);
          color: #fff;
          border: none;
          border-radius: 10px;
          padding: 13px 26px;
          font-size: 14px;
          font-weight: 600;
          font-family: 'Inter', sans-serif;
          cursor: pointer;
          white-space: nowrap;
          transition: opacity 0.2s, transform 0.15s, box-shadow 0.2s;
          box-shadow: 0 4px 20px rgba(124,106,245,0.35);
        }
        .btn:hover:not(:disabled) {
          opacity: 0.92; transform: translateY(-2px);
          box-shadow: 0 8px 28px rgba(124,106,245,0.45);
        }
        .btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; box-shadow: none; }

        .error-box {
          margin-top: 14px;
          background: rgba(248,113,113,0.08);
          border: 1px solid rgba(248,113,113,0.25);
          border-radius: 10px;
          padding: 12px 16px;
          font-size: 13px;
          color: #fca5a5;
          line-height: 1.6;
        }

        /* ── LOADING ── */
        .loading-wrap { text-align: center; padding: 56px 0; }
        .loading-ring {
          width: 44px; height: 44px;
          border: 3px solid rgba(124,106,245,0.15);
          border-top-color: #a78bfa;
          border-radius: 50%;
          animation: spin 0.8s linear infinite;
          margin: 0 auto 16px;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        .loading-text { font-size: 14px; color: #6060788; color: #606078; }

        /* ── RESULTS ── */
        .result-wrap { display: flex; flex-direction: column; gap: 16px; }

        .section-label {
          font-size: 10px; font-weight: 700;
          letter-spacing: 0.2em; text-transform: uppercase;
          color: #5050688; color: #606080;
          margin-bottom: 12px;
        }

        /* Title bar */
        .title-bar {
          background: rgba(255,255,255,0.03);
          border: 1px solid rgba(255,255,255,0.08);
          border-left: 3px solid #a78bfa;
          border-radius: 12px;
          padding: 18px 22px;
        }
        .article-title {
          font-family: 'Space Grotesk', sans-serif;
          font-size: 17px; font-weight: 600;
          color: #e8e8f8; line-height: 1.4;
        }

        /* Cards */
        .glass-card {
          background: rgba(255,255,255,0.03);
          border: 1px solid rgba(255,255,255,0.08);
          border-radius: 16px;
          padding: 24px 26px;
          transition: border-color 0.2s;
        }
        .glass-card:hover { border-color: rgba(167,139,250,0.2); }

        .summary-text {
          font-size: 15px; line-height: 1.85;
          color: #b8b8d0;
          font-weight: 400;
        }

        /* Keywords */
        .kw-wrap { display: flex; flex-wrap: wrap; gap: 8px; }
        .kw-chip {
          background: rgba(124,106,245,0.12);
          border: 1px solid rgba(124,106,245,0.25);
          color: #c4b5fd;
          border-radius: 8px;
          padding: 6px 14px;
          font-size: 13px; font-weight: 500;
          transition: background 0.2s, transform 0.15s;
          cursor: default;
        }
        .kw-chip:hover {
          background: rgba(124,106,245,0.22);
          transform: translateY(-1px);
        }

        /* Related */
        .related-item {
          display: flex; gap: 16px; align-items: flex-start;
          padding: 16px 0;
          border-bottom: 1px solid rgba(255,255,255,0.05);
          transition: transform 0.15s;
        }
        .related-item:hover { transform: translateX(4px); }
        .related-item:first-child { padding-top: 0; }
        .related-item:last-child { border-bottom: none; padding-bottom: 0; }

        .related-num {
          font-size: 11px; font-weight: 700;
          color: #3a3a58; min-width: 22px;
          padding-top: 2px; font-variant-numeric: tabular-nums;
        }
        .related-body { flex: 1; }
        .related-title-link {
          font-size: 14px; font-weight: 600;
          color: #93c5fd;
          text-decoration: none; display: block;
          margin-bottom: 5px; line-height: 1.4;
          transition: color 0.2s;
        }
        .related-title-link:hover { color: #bfdbfe; }
        .related-snippet {
          font-size: 13px; color: #50506a;
          line-height: 1.6;
        }

        /* divider */
        .divider { height: 1px; background: rgba(255,255,255,0.05); margin: 4px 0; }

        /* footer */
        .footer {
          text-align: center; margin-top: 60px;
          font-size: 12px; color: #2a2a3a;
        }
      `}</style>

      {/* Background orbs */}
      <div className="bg-orb1" />
      <div className="bg-orb2" />
      <div className="bg-orb3" />

      <div className="page">
        {/* Header */}
        <div className="header">
          <div className="eyebrow">
            <span className="eyebrow-dot" />
            AI-Powered Research Tool
          </div>
          <h1 className="header-title">
            Read less.<br />
            <span className="gradient-text">Understand more.</span>
          </h1>
          <p className="header-sub">
            Paste any article URL — get a clean summary,<br />
            key topics, and related reading in seconds.
          </p>
        </div>

        {/* Input */}
        <div className="input-card">
          <div className="input-row">
            <input
              className="url-input"
              type="text"
              placeholder={typed}
              value={url}
              onChange={e => setUrl(e.target.value)}
              onKeyDown={e => e.key === "Enter" && !loading && handleSubmit()}
            />
            <button className="btn" onClick={handleSubmit} disabled={loading}>
              {loading ? "Analyzing…" : "Summarize →"}
            </button>
          </div>
          {error && <div className="error-box">⚠ {error}</div>}
        </div>

        {/* Loading */}
        {loading && (
          <div className="loading-wrap">
            <div className="loading-ring" />
            <p className="loading-text">Reading and analyzing the article…</p>
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="result-wrap">

            <div className="title-bar">
              <p className="article-title">{result.title}</p>
            </div>

            <div className="glass-card">
              <p className="section-label">Summary</p>
              <p className="summary-text">{result.summary}</p>
            </div>

            <div className="glass-card">
              <p className="section-label">Key Topics</p>
              <div className="kw-wrap">
                {result.keywords.map((kw, i) => (
                  <span key={i} className="kw-chip">{kw}</span>
                ))}
              </div>
            </div>

            {result.related_articles && result.related_articles.length > 0 ? (
              <div className="glass-card">
                <p className="section-label">Related Reading</p>
                {result.related_articles.map((article, i) => (
                  <div key={i} className="related-item">
                    <span className="related-num">0{i + 1}</span>
                    <div className="related-body">
                      <a
                        href={article.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="related-title-link"
                      >
                        {article.title}
                      </a>
                      <p className="related-snippet">{article.summary}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="glass-card">
                <p className="section-label">Related Reading</p>
                <p style={{fontSize:"14px", color:"#505068"}}>
                  No related articles found. This can happen if Wikipedia search is slow — try again.
                </p>
              </div>
            )}

          </div>
        )}

        <div className="footer">Article Summarizer · Built with React + FastAPI</div>
      </div>
    </>
  );
}