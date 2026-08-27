export default function ProjectCard({ project, selected, onSelect }) {
  const statusColor = {
    AT_RISK: '#ef4444',
    IN_PROGRESS: '#3b82f6',
    PLANNING: '#a855f7',
    COMPLETED: '#22c55e',
    ON_HOLD: '#94a3b8',
  }[project.status] || '#94a3b8';

  return (
    <button className={`project-card ${selected ? 'selected' : ''}`} onClick={onSelect}>
      <div className="pc-head">
        <span className="pc-status" style={{ background: statusColor }} />
        <span className="pc-status-label">{project.status}</span>
      </div>
      <h3>{project.name}</h3>
      <div className="pc-meta">
        <span>Budget: ${Number(project.budget).toLocaleString()}</span>
        <span>Revenue: ${Number(project.revenue).toLocaleString()}</span>
      </div>
      <div className="pc-action">{selected ? 'Analyzing…' : 'Click to analyze →'}</div>
    </button>
  );
}