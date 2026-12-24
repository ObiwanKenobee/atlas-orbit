import { useStore } from '../store'
import { startSim, pauseSim, resumeSim, stepSim, resetSim, configSim } from '../lib/api'
import { useQueryClient } from '@tanstack/react-query'

export function SimControls() {
  const metrics = useStore(s => s.metrics)
  const qc = useQueryClient()

  const refresh = () => qc.invalidateQueries()

  const handle = async (fn: () => Promise<unknown>) => {
    await fn()
    refresh()
  }

  const status = metrics?.status ?? 'idle'

  return (
    <div className="flex items-center gap-2 flex-wrap">
      {status === 'idle' && (
        <button onClick={() => handle(startSim)} className="btn-primary">▶ Start</button>
      )}
      {status === 'running' && (
        <button onClick={() => handle(pauseSim)} className="btn-secondary">⏸ Pause</button>
      )}
      {status === 'paused' && (
        <button onClick={() => handle(resumeSim)} className="btn-primary">▶ Resume</button>
      )}
      <button onClick={() => handle(stepSim)} className="btn-secondary">⏭ Step</button>
      <button onClick={() => handle(() => resetSim())} className="btn-danger">↺ Reset</button>

      <div className="flex items-center gap-1 ml-2">
        <span className="text-xs text-slate-400">Speed</span>
        {[0.5, 1, 2, 5].map(s => (
          <button
            key={s}
            onClick={() => handle(() => configSim(s))}
            className={`px-2 py-1 text-xs rounded border ${metrics?.speed_multiplier === s ? 'border-emerald-500 text-emerald-400' : 'border-slate-600 text-slate-400 hover:border-slate-400'}`}
          >
            {s}×
          </button>
        ))}
      </div>
    </div>
  )
}
