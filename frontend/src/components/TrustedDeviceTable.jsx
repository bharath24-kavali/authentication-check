export default function TrustedDeviceTable({ devices }) {
  return (
    <div className="cyber-panel rounded-2xl p-5">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Device Trust</p>
          <h3 className="text-lg font-semibold text-white">Trusted devices</h3>
        </div>
      </div>
      <div className="overflow-hidden rounded-xl border border-slate-800">
        <table className="min-w-full divide-y divide-slate-800 text-left text-sm">
          <thead className="bg-slate-950/40 text-slate-400">
            <tr>
              <th className="px-4 py-3 font-medium">User</th>
              <th className="px-4 py-3 font-medium">Fingerprint</th>
              <th className="px-4 py-3 font-medium">Browser</th>
              <th className="px-4 py-3 font-medium">Device</th>
              <th className="px-4 py-3 font-medium">Country</th>
              <th className="px-4 py-3 font-medium">Last Seen</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800 bg-slate-950/20">
            {devices.map((device) => (
              <tr key={device.id} className="hover:bg-emerald-400/5">
                <td className="px-4 py-3 text-white">{device.username}</td>
                <td className="px-4 py-3 text-slate-300">{device.fingerprint}</td>
                <td className="px-4 py-3 text-slate-300">{device.browser}</td>
                <td className="px-4 py-3 text-slate-300">{device.device_type}</td>
                <td className="px-4 py-3 text-slate-300">{device.country}</td>
                <td className="px-4 py-3 text-emerald-300">{device.last_seen_at?.slice?.(0, 19)?.replace('T', ' ') || device.last_seen_at}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
