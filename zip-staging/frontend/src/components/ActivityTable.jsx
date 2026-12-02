export default function ActivityTable({ rows }) {
  return (
    <div className="cyber-panel rounded-2xl p-5">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Live Activity</p>
          <h3 className="text-lg font-semibold text-white">Recent login events</h3>
        </div>
      </div>
      <div className="overflow-hidden rounded-xl border border-slate-800">
        <table className="min-w-full divide-y divide-slate-800 text-left text-sm">
          <thead className="bg-slate-950/40 text-slate-400">
            <tr>
              <th className="px-4 py-3 font-medium">User</th>
              <th className="px-4 py-3 font-medium">IP</th>
              <th className="px-4 py-3 font-medium">Browser</th>
              <th className="px-4 py-3 font-medium">Device</th>
              <th className="px-4 py-3 font-medium">Risk</th>
              <th className="px-4 py-3 font-medium">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800 bg-slate-950/20">
            {rows.map((row) => (
              <tr key={`${row.user}-${row.timestamp}`} className="hover:bg-cyan-400/5">
                <td className="px-4 py-3 text-white">{row.user}</td>
                <td className="px-4 py-3 text-slate-300">{row.ip}</td>
                <td className="px-4 py-3 text-slate-300">{row.browser}</td>
                <td className="px-4 py-3 text-slate-300">{row.device}</td>
                <td className="px-4 py-3 text-cyan-300">{row.risk_score}</td>
                <td className="px-4 py-3 text-slate-300">{row.action}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
