export default function AuditLogTable({ logs }) {
  return (
    <div className="cyber-panel rounded-2xl p-5">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Audit Logs</p>
          <h3 className="text-lg font-semibold text-white">Login audit trail</h3>
        </div>
      </div>
      <div className="overflow-hidden rounded-xl border border-slate-800">
        <table className="min-w-full divide-y divide-slate-800 text-left text-sm">
          <thead className="bg-slate-950/40 text-slate-400">
            <tr>
              <th className="px-4 py-3 font-medium">User</th>
              <th className="px-4 py-3 font-medium">Timestamp</th>
              <th className="px-4 py-3 font-medium">IP</th>
              <th className="px-4 py-3 font-medium">Device</th>
              <th className="px-4 py-3 font-medium">Risk</th>
              <th className="px-4 py-3 font-medium">Result</th>
              <th className="px-4 py-3 font-medium">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800 bg-slate-950/20">
            {logs.map((log) => (
              <tr key={log.id} className="hover:bg-cyan-400/5">
                <td className="px-4 py-3 text-white">{log.username}</td>
                <td className="px-4 py-3 text-slate-300">{log.login_time?.slice?.(0, 19)?.replace('T', ' ') || log.login_time}</td>
                <td className="px-4 py-3 text-slate-300">{log.ip_address}</td>
                <td className="px-4 py-3 text-slate-300">{log.device_type}</td>
                <td className="px-4 py-3 text-cyan-300">{log.risk_score}</td>
                <td className="px-4 py-3 text-slate-300">{log.login_result}</td>
                <td className="px-4 py-3 text-slate-300">{log.action_taken}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
