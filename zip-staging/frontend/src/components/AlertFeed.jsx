export default function AlertFeed({ alerts }) {
  return (
    <div className="cyber-panel rounded-2xl p-5">
      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Security Alerts</p>
      <h3 className="mb-4 text-lg font-semibold text-white">Response queue</h3>
      <div className="space-y-3">
        {alerts.map((alert) => (
          <div key={alert.id} className="rounded-xl border border-slate-800 bg-slate-950/30 p-4">
            <div className="flex items-center justify-between gap-4">
              <h4 className="text-sm font-semibold text-white">{alert.type}</h4>
              <span className="rounded-full border border-cyan-400/20 px-2 py-1 text-xs uppercase tracking-[0.2em] text-cyan-300">
                {alert.severity}
              </span>
            </div>
            <p className="mt-2 text-sm text-slate-300">{alert.message}</p>
            <p className="mt-2 text-xs text-slate-500">{alert.created_at}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
