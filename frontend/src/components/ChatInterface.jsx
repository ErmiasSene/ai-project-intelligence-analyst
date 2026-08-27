import { useState, useRef, useEffect } from 'react';
import { api } from '../api/client.js';

export default function ChatInterface() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hi! I can analyze projects, forecast budgets, detect risks, and search your documents. Try: "Which projects are at risk?" or "Analyze project 1".' },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [traceOpen, setTraceOpen] = useState(false);
  const [lastTrace, setLastTrace] = useState([]);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  async function send() {
    const text = input.trim();
    if (!text || loading) return;
    const history = messages.map((m) => ({ role: m.role, content: m.content }));
    setMessages((m) => [...m, { role: 'user', content: text }]);
    setInput('');
    setLoading(true);
    try {
      const res = await api.chat(text, history);
      setMessages((m) => [...m, { role: 'assistant', content: res.answer }]);
      setLastTrace(res.trace || []);
    } catch (e) {
      setMessages((m) => [...m, { role: 'assistant', content: `Error: ${e.message}` }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="chat">
      <div className="chat-messages">
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <div className="msg-role">{m.role === 'user' ? 'You' : 'AI Analyst'}</div>
            <div className="msg-content">{m.content}</div>
          </div>
        ))}
        {loading && <div className="msg assistant"><div className="msg-content typing">Thinking…</div></div>}
        <div ref={endRef} />
      </div>

      {lastTrace.length > 0 && (
        <div className="trace-toggle">
          <button onClick={() => setTraceOpen((o) => !o)}>
            {traceOpen ? 'Hide' : 'Show'} agent trace ({lastTrace.length} steps)
          </button>
          {traceOpen && (
            <pre className="trace">{JSON.stringify(lastTrace, null, 2)}</pre>
          )}
        </div>
      )}

      <div className="chat-input">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && send()}
          placeholder='Ask: "Why is Solar Plant Alpha at risk?"'
          disabled={loading}
        />
        <button onClick={send} disabled={loading}>Send</button>
      </div>
    </div>
  );
}