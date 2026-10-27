import { ArrowUpRight } from 'lucide-react';

export default function StatCard({ label, value, delta, tone = 'cyan' }) {
  const tones = {
    cyan: 'from-cyber-400/20 to-cyan-400/5 border-cyan-400/20',
    green: 'from-emerald-400/20 to-emerald-400/5 border-emerald-400/20',
    amber: 'from-amber-400/20 to-amber-400/5 border-amber-400/20',
    rose: 'from-rose-400/20 to-rose-400/5 border-rose-400/20',
  };

  return (
    <div className={`cyber-panel rounded-2xl border bg-gradient-to-br ${tones[tone]} p-5 transition duration-300 hover:-translate-y-1`}>
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-slate-400">{label}</p>
          <h3 className="mt-3 text-3xl font-semibold text-white glow-text">{value}</h3>
        </div>
        <span className="rounded-full border border-cyan-400/20 bg-cyan-400/10 p-2 text-cyan-300">
          <ArrowUpRight size={18} />
        </span>
      </div>
      {delta !== undefined && <p className="mt-4 text-sm text-cyan-300">{delta}</p>}
    </div>
  );
}
