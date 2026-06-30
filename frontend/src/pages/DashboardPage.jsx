import { useEffect, useState } from 'react'
import { dashboardApi } from '../services/api'
import { Truck, Users, Building2, TrendingUp } from 'lucide-react'

const STATUS_COLORS = {
  new: 'var(--accent)',
  in_progress: 'var(--warning)',
  done: 'var(--success)',
  invoiced: '#A78BFA',
  closed: 'var(--text-dim)',
}

const STATUS_LABELS = {
  new: 'Нов',
  in_progress: 'В процес',
  done: 'Изпълнен',
  invoiced: 'Фактуриран',
  closed: 'Приключен',
}

export default function DashboardPage() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    dashboardApi.stats().then(({ data }) => {
      setStats(data)
      setLoading(false)
    })
  }, [])

  if (loading || !stats) return <p style={{ color: 'var(--text-muted)' }}>Зареждане...</p>

  const { totals, revenue, by_status: statusCounts, recent_courses: recentCourses } = stats
  const activeCourses = totals.active
  const doneCourses = totals.done
  const totalRevenue = revenue
  const totalCourses = totals.courses

  return (
    <div>
      <h2 style={{ fontSize: '24px', fontWeight: '700', marginBottom: '24px' }}>Dashboard</h2>

      {/* Stat cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '32px' }}>
        <StatCard icon={<Truck size={20} />} label="Активни курсове" value={activeCourses} accent />
        <StatCard icon={<TrendingUp size={20} />} label="Изпълнени курсове" value={doneCourses} />
        <StatCard icon={<Users size={20} />} label="Шофьори" value={totals.drivers} />
        <StatCard icon={<Building2 size={20} />} label="Клиенти" value={totals.customers} />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
        {/* Status breakdown */}
        <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: '12px', padding: '24px' }}>
          <h3 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '20px' }}>Курсове по статус</h3>
          {Object.keys(STATUS_LABELS).map(status => {
            const count = statusCounts[status] || 0
            const pct = totalCourses ? Math.round((count / totalCourses) * 100) : 0
            return (
              <div key={status} style={{ marginBottom: '14px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                  <span style={{ fontSize: '13px', color: 'var(--text-muted)' }}>{STATUS_LABELS[status]}</span>
                  <span style={{ fontSize: '13px', fontWeight: '600' }}>{count}</span>
                </div>
                <div style={{ height: '6px', background: 'var(--surface2)', borderRadius: '3px' }}>
                  <div style={{
                    height: '100%', borderRadius: '3px',
                    width: `${pct}%`,
                    background: STATUS_COLORS[status],
                    transition: 'width 0.3s',
                  }} />
                </div>
              </div>
            )
          })}
        </div>

        {/* Recent courses */}
        <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: '12px', padding: '24px' }}>
          <h3 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '20px' }}>Последни курсове</h3>
          {recentCourses.length === 0 ? (
            <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>Няма курсове.</p>
          ) : (
            recentCourses.map(c => (
              <div key={c.id} style={{
                display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                padding: '10px 0', borderBottom: '1px solid var(--border)',
              }}>
                <div>
                  <div style={{ fontSize: '14px', fontWeight: '500' }}>{c.number}</div>
                  <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{c.customer_name}</div>
                </div>
                <span style={{
                  padding: '3px 10px', borderRadius: '20px', fontSize: '12px', fontWeight: '500',
                  background: `${STATUS_COLORS[c.status]}22`,
                  color: STATUS_COLORS[c.status],
                }}>
                  {c.status_display}
                </span>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Revenue summary */}
      <div style={{
        marginTop: '24px', background: 'var(--surface)', border: '1px solid var(--border)',
        borderRadius: '12px', padding: '24px',
        display: 'flex', alignItems: 'center', gap: '16px',
      }}>
        <div style={{
          width: '48px', height: '48px', borderRadius: '12px',
          background: 'rgba(0,212,170,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          color: 'var(--accent)',
        }}>
          <TrendingUp size={22} />
        </div>
        <div>
          <div style={{ fontSize: '13px', color: 'var(--text-muted)', marginBottom: '4px' }}>Общ приход (изпълнени)</div>
          <div style={{ fontSize: '28px', fontWeight: '700' }}>
            {totalRevenue.toLocaleString('bg-BG', { minimumFractionDigits: 2 })} EUR
          </div>
        </div>
        <div style={{ marginLeft: 'auto', textAlign: 'right' }}>
          <div style={{ fontSize: '13px', color: 'var(--text-muted)', marginBottom: '4px' }}>Превозни средства</div>
          <div style={{ fontSize: '22px', fontWeight: '600' }}>{totals.vehicles}</div>
        </div>
      </div>
    </div>
  )
}

function StatCard({ icon, label, value, accent }) {
  return (
    <div style={{
      background: 'var(--surface)', border: `1px solid ${accent ? 'var(--accent)' : 'var(--border)'}`,
      borderRadius: '12px', padding: '20px',
      display: 'flex', alignItems: 'center', gap: '14px',
    }}>
      <div style={{
        width: '40px', height: '40px', borderRadius: '10px',
        background: accent ? 'rgba(0,212,170,0.15)' : 'var(--surface2)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        color: accent ? 'var(--accent)' : 'var(--text-muted)',
        flexShrink: 0,
      }}>
        {icon}
      </div>
      <div>
        <div style={{ fontSize: '28px', fontWeight: '700', lineHeight: 1 }}>{value}</div>
        <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '4px' }}>{label}</div>
      </div>
    </div>
  )
}
