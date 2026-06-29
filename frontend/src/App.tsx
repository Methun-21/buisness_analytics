import React, { useState, useEffect } from 'react';
import { Sidebar } from './components/Sidebar';
import { PlotlyChart } from './components/PlotlyChart';
import { 
  Send, 
  Terminal, 
  Activity, 
  BarChart2, 
  FileText, 
  AlertTriangle,
  RotateCcw,
  Code
} from 'lucide-react';

interface LogItem {
  timestamp: string;
  agent: string;
  message: string;
  data?: any;
}

interface ChartConfig {
  chart_type: string;
  x_column: string;
  y_column: string;
  title: string;
  explanation: string;
}

interface QueryResponse {
  success: boolean;
  question: string;
  intent?: string;
  sql?: string;
  columns?: string[];
  data?: any[];
  chart?: ChartConfig;
  insights?: string;
  recommendations?: string[];
  logs: LogItem[];
  elapsed_seconds: number;
  error_type?: string;
  message?: string;
}

export default function App() {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<QueryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  
  const [schema, setSchema] = useState<Record<string, any>>({});
  const [loadingSchema, setLoadingSchema] = useState(false);
  const [backendOnline, setBackendOnline] = useState(true);

  // Suggestions for user to click
  const suggestions = [
    "Show sales revenue by product category",
    "How does revenue trend monthly for our products?",
    "Compare sales performance across all regions",
    "Identify products that are low in stock (under 150 items)",
    "What is the leads generation rate and spend of our marketing campaigns?"
  ];

  const fetchSchema = async () => {
    setLoadingSchema(true);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/schema');
      if (!res.ok) throw new Error('Failed to fetch schema');
      const data = await res.json();
      if (data.success) {
        setSchema(data.schema);
        setBackendOnline(true);
      }
    } catch (err) {
      console.error(err);
      setBackendOnline(false);
    } finally {
      setLoadingSchema(false);
    }
  };

  useEffect(() => {
    fetchSchema();
  }, []);

  const handleQuery = async (queryText: string) => {
    if (!queryText.trim()) return;
    setLoading(true);
    setError(null);
    setResponse(null);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: queryText }),
      });
      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || 'Failed to process query');
      }
      const data = await res.json();
      setResponse(data);
    } catch (err: any) {
      console.error(err);
      setError(err.message || 'An error occurred while calling the agent pipeline.');
    } finally {
      setLoading(false);
    }
  };

  const handleReseed = async () => {
    if (!confirm("Are you sure you want to re-seed the SQLite database with new mock data? This resets the sales database.")) return;
    setLoadingSchema(true);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/seed', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ force_reseed: true })
      });
      const data = await res.json();
      if (data.success) {
        setSchema(data.schema);
        alert("Database successfully reset and seeded!");
      }
    } catch (err) {
      console.error(err);
      alert("Failed to reset database.");
    } finally {
      setLoadingSchema(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    handleQuery(question);
  };

  return (
    <div className="app-container">
      {/* Sidebar for Schema Explorer */}
      <Sidebar 
        schema={schema} 
        loadingSchema={loadingSchema} 
        onRefreshSchema={fetchSchema} 
      />

      {/* Main Content Area */}
      <main className="main-content">
        <header className="main-header">
          <div>
            <h1 className="header-title">Enterprise Analytics Agent</h1>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              Powered by Multi-Agent Reasoning & Gemini 2.5 Flash
            </p>
          </div>
          
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <button
              onClick={handleReseed}
              style={{
                background: 'rgba(255, 255, 255, 0.03)',
                border: '1px solid rgba(255, 255, 255, 0.08)',
                color: 'var(--text-secondary)',
                padding: '6px 12px',
                borderRadius: '6px',
                fontSize: '0.8rem',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px'
              }}
              title="Reset sales & inventory data"
            >
              <RotateCcw size={12} /> Seed DB
            </button>
            <div className={`connection-badge ${backendOnline ? '' : 'offline'}`}>
              <Activity size={12} />
              <span>{backendOnline ? 'Online (SQLite)' : 'Offline'}</span>
            </div>
          </div>
        </header>

        <div className="workspace-scroll">
          {/* Chat Query Entry Panel */}
          <section className="chat-console-card">
            <h3 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '12px', color: '#fff' }}>
              Ask your enterprise data analyst:
            </h3>
            <form onSubmit={handleSubmit}>
              <div className="chat-input-wrapper">
                <input
                  type="text"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="e.g. Compare monthly revenue trends for laptops in 2025..."
                  className="chat-input"
                  disabled={loading}
                />
                <button 
                  type="submit" 
                  disabled={loading || !question.trim()} 
                  className="send-button"
                >
                  <Send size={14} />
                  <span>Analyze</span>
                </button>
              </div>
            </form>

            <div className="suggestions-row">
              {suggestions.map((sug, idx) => (
                <button
                  key={idx}
                  onClick={() => {
                    setQuestion(sug);
                    handleQuery(sug);
                  }}
                  disabled={loading}
                  className="suggestion-chip"
                >
                  {sug}
                </button>
              ))}
            </div>
          </section>

          {/* Loading Panel */}
          {loading && (
            <div className="loading-container card">
              <div className="spinner"></div>
              <div className="loading-text">
                Agents are running in the pipeline (Intent &rarr; SQL &rarr; Exec &rarr; Viz &rarr; Insights)...
              </div>
            </div>
          )}

          {/* Error Panel */}
          {error && (
            <div className="error-card">
              <AlertTriangle size={20} />
              <div>
                <div className="error-title">Backend Connection Error</div>
                <p>{error}</p>
              </div>
            </div>
          )}

          {/* Unsuccessful Query Pipeline Result */}
          {response && !response.success && (
            <div className="error-card">
              <AlertTriangle size={20} />
              <div style={{ flex: 1 }}>
                <div className="error-title">Pipeline Execution Blocked</div>
                <p style={{ marginBottom: '8px' }}>{response.message}</p>
                {response.sql && (
                  <div className="sql-viewer" style={{ borderColor: 'rgba(239,68,68,0.2)', color: '#fca5a5' }}>
                    <div className="sql-viewer-header">Unsafe / Erroneous Query</div>
                    <code>{response.sql}</code>
                  </div>
                )}
                <div style={{ marginTop: '16px' }}>
                  <h4 style={{ fontSize: '0.85rem', textTransform: 'uppercase', color: '#fca5a5', marginBottom: '8px' }}>
                    Agent Execution Trail
                  </h4>
                  <div className="agent-logs-panel">
                    {response.logs.map((log, index) => (
                      <div key={index} className={`agent-log-step ${log.agent.toLowerCase().replace(/[^a-z]/g, '')}`}>
                        <div className={`agent-badge ${log.agent.toLowerCase().replace(/[^a-z]/g, '')}`}>
                          {log.agent}
                        </div>
                        <div className="agent-message-content">
                          <p style={{ color: '#fff' }}>{log.message}</p>
                          {log.data && (
                            <pre className="agent-data-preview">{JSON.stringify(log.data, null, 2)}</pre>
                          )}
                        </div>
                        <div className="agent-timestamp">{log.timestamp}</div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Successful Query Results Output */}
          {response && response.success && (
            <>
              {/* Agent execution trace logs console */}
              <section className="card">
                <div className="card-title">
                  <Terminal size={16} style={{ color: 'var(--accent-purple)' }} /> 
                  Agent Execution reasoning chain ({response.elapsed_seconds}s total)
                </div>
                <div className="agent-logs-panel">
                  {response.logs.map((log, index) => (
                    <div key={index} className={`agent-log-step ${log.agent.toLowerCase().replace(/[^a-z]/g, '')}`}>
                      <div className={`agent-badge ${log.agent.toLowerCase().replace(/[^a-z]/g, '')}`}>
                        {log.agent}
                      </div>
                      <div className="agent-message-content">
                        <p style={{ color: '#fff', fontSize: '0.88rem' }}>{log.message}</p>
                        {log.data && (
                          <pre className="agent-data-preview">
                            {typeof log.data === 'string' ? log.data : JSON.stringify(log.data, null, 2)}
                          </pre>
                        )}
                      </div>
                      <div className="agent-timestamp">{log.timestamp}</div>
                    </div>
                  ))}
                </div>
              </section>

              {/* SQL Viewer */}
              {response.sql && (
                <section className="card" style={{ gap: '10px' }}>
                  <div className="card-title">
                    <Code size={16} style={{ color: 'var(--accent-cyan)' }} />
                    Generated Database Query (SQLite Dialect)
                  </div>
                  <div className="sql-viewer">
                    <div className="sql-viewer-header">SQL Statement</div>
                    <code>{response.sql}</code>
                  </div>
                </section>
              )}

              {/* Chart & Insights Grid */}
              <div className="results-grid">
                {/* Visualisation Card */}
                <div className="card">
                  <div className="card-title">
                    <BarChart2 size={16} style={{ color: 'var(--accent-blue)' }} />
                    Data Visualization
                  </div>
                  <div className="chart-container">
                    {response.chart && response.chart.chart_type !== 'table' && response.data && response.data.length > 0 ? (
                      <PlotlyChart
                        chartType={response.chart.chart_type}
                        xColumn={response.chart.x_column}
                        yColumn={response.chart.y_column}
                        title={response.chart.title}
                        data={response.data}
                      />
                    ) : response.data && response.data.length > 0 ? (
                      /* Table view backup */
                      <div className="results-table-container">
                        <table className="results-table">
                          <thead>
                            <tr>
                              {response.columns?.map((col) => (
                                <th key={col}>{col}</th>
                              ))}
                            </tr>
                          </thead>
                          <tbody>
                            {response.data.map((row, idx) => (
                              <tr key={idx}>
                                {response.columns?.map((col) => (
                                  <td key={col}>
                                    {typeof row[col] === 'number' && !Number.isInteger(row[col])
                                      ? row[col].toFixed(2)
                                      : String(row[col] ?? '')}
                                  </td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                      ) : (
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                          No visual data available.
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Insights Card */}
                  <div className="card">
                    <div className="card-title">
                      <FileText size={16} style={{ color: 'var(--accent-green)' }} />
                      Senior Analyst Findings
                    </div>
                    <div>
                      <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '8px' }}>
                        Executive Insights
                      </h4>
                      <p className="insights-text">{response.insights}</p>
                    </div>

                    {response.recommendations && response.recommendations.length > 0 && (
                      <div style={{ marginTop: '8px' }}>
                        <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '10px' }}>
                          Strategic Recommendations
                        </h4>
                        <div className="recommendations-list">
                          {response.recommendations.map((rec, i) => (
                            <div key={i} className="rec-item">
                              <span className="rec-bullet">#</span>
                              <span>{rec}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </>
            )}
        </div>
      </main>
    </div>
  );
}
