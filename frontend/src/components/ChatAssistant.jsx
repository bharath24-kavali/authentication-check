import { Bot, Send } from 'lucide-react';
import { useState } from 'react';
import { sendChat } from '../services/api';

export default function ChatAssistant() {
  const [question, setQuestion] = useState('Show today\'s attacks');
  const [answer, setAnswer] = useState('Ask me about attacks, locked accounts, or high-risk IPs.');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    try {
      const data = await sendChat(question);
      setAnswer(`${data.answer}${data.suggested_action ? ` Suggested action: ${data.suggested_action}.` : ''}`);
    } catch {
      setAnswer('Chatbot unavailable. Use the dashboard metrics for the current security view.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="cyber-panel rounded-2xl p-5">
      <div className="flex items-center gap-3">
        <span className="rounded-xl border border-cyan-400/20 bg-cyan-400/10 p-3 text-cyan-300"><Bot size={18} /></span>
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-slate-400">IBM Watson Assistant</p>
          <h3 className="text-lg font-semibold text-white">Security copilot</h3>
        </div>
      </div>
      <form className="mt-4 flex gap-3" onSubmit={handleSubmit}>
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          className="w-full rounded-xl border border-slate-800 bg-slate-950/60 px-4 py-3 text-sm text-white outline-none placeholder:text-slate-500 focus:border-cyan-400/60"
          placeholder="Ask a security question"
        />
        <button
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-xl bg-cyan-400 px-4 py-3 text-sm font-semibold text-slate-950 transition hover:bg-cyan-300 disabled:opacity-70"
        >
          <Send size={16} />
          {loading ? 'Sending' : 'Ask'}
        </button>
      </form>
      <p className="mt-4 rounded-xl border border-slate-800 bg-slate-950/30 p-4 text-sm text-slate-300">
        {answer}
      </p>
    </div>
  );
}
