import { useEffect, useState } from 'react';
import { api } from '../api/client.js';
import ProjectCard from './ProjectCard.jsx';

export default function ProjectAnalyzer() {
  const [projects, setProjects] = useState([]);
  const [selected, setSelected] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.listProjects().then(setProjects).catch((e) => setError(e.message));
  }, []);

  async function runAnalysis(project) {
    setSelected(project);
    setLoading(true);
    setError(null);
    setAnalysis(null);
    try {
      const result = await api.analyzeProject(project.id);
      setAnalysis(result);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="analyzer">
      <section className="panel">
        <h2>Select a project</h2>
        <div className="project-grid">
          {projects.map((p) => (
            <ProjectCard
              key={p.id}
              project={p}
              selected={selected?.id === p.id}
              onSelect={() => runAnalysis(p)}
            />
          ))}
        </div>
      </section>

      {loading && (
        <section className="panel loading">
          <div className="spinner" />
          <p>Running deterministic analytics + Groq reasoning…</p>
        </section>
      )}

      {error && <section className="panel error">Error: {error}</section>}

      {analysis && !loading && (
        <section className="panel analysis">
          <h2>AI Analysis — {analysis.project.name}</h2>

          <div className="metrics">
            <Metric label="Budget" value={`$${fmt(analysis.project.budget)}`} />
            <Metric label="Revenue" value={`$${fmt(analysis.project.revenue)}`} />
            <Metric label="Current Cost" value={`$${fmt(analysis.financials.current_cost)}`} />
            <Metric label="Budget Used" value={`${analysis.financials.budget_used_pct}%`} />
            <Metric label="Margin" value={`${analysis.financials.margin_pct}%`} />
            <Metric label="Est. Final Cost" value={`$${fmt(analysis.financials.estimated_final_cost)}`} />
            <Metric label="Est. Overrun" value={`$${fmt(analysis.financials.estimated_overrun)}`} warn={analysis.financials.estimated_overrun > 0} />
            <Metric label="Risk Score" value={`${analysis.risk.score}/100 (${analysis.risk.level})`} warn={analysis.risk.score >= 60} />
          </div>

          <div className="analysis-text">
            <h3>Executive Briefing</h3>
            <pre>{analysis.analysis}</pre>
          </div>
        </section>
      )}
    </div>
  );
}

function Metric({ label, value, warn }) {
  return (
    <div className={`metric ${warn ? 'warn' : ''}`}>
      <div className="metric-label">{label}</div>
      <div className="metric-value">{value}</div>
    </div>
  );
}

function fmt(n) {
  return Number(n || 0).toLocaleString('en-US', { maximumFractionDigits: 0 });
}