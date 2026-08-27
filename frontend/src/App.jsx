import { useState } from 'react';
import ProjectAnalyzer from './components/ProjectAnalyzer.jsx';
import ChatInterface from './components/ChatInterface.jsx';

export default function App() {
  const [tab, setTab] = useState('analyzer');

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <div className="logo">◈</div>
          <div>
            <h1>AI Project Intelligence</h1>
            <p className="subtitle">Deterministic analytics · Groq LLM reasoning · RAG · Agents</p>
          </div>
        </div>
        <nav className="tabs">
          <button className={tab === 'analyzer' ? 'active' : ''} onClick={() => setTab('analyzer')}>
            Project Analyzer
          </button>
          <button className={tab === 'chat' ? 'active' : ''} onClick={() => setTab('chat')}>
            AI Copilot
          </button>
        </nav>
      </header>

      <main className="main">
        {tab === 'analyzer' ? <ProjectAnalyzer /> : <ChatInterface />}
      </main>

      <footer className="footer">
        PoC · Built with FastAPI + React + Groq · Architecture: deterministic analytics + AI reasoning layer by Ermias Sene Email:ermiassene@yahoo.com
      </footer>
    </div>
  );
}