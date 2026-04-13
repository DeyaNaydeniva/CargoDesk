import { useEffect, useState } from 'react'
import { driversApi } from '../services/api'
import { Plus, X } from 'lucide-react'

export default function DriversPage() {
  const [drivers, setDrivers] = useState([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({
    first_name: '', last_name: '', phone: '', email: ''
  })
  const [saving, setSaving] = useState(false)

  useEffect(() => { loadDrivers() }, [])

  async function loadDrivers() {
    const { data } = await driversApi.list()
    setDrivers(data)
    setLoading(false)
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setSaving(true)
    try {
      await driversApi.create(form)
      await loadDrivers()
      setShowModal(false)
      setForm({ first_name: '', last_name: '', phone: '', email: '' })
    } catch {
      alert('Грешка при създаване')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <p style={{ color: 'var(--text-muted)' }}>Зареждане...</p>

  return (
    <div>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
        <h2 style={{ fontSize: '24px', fontWeight: '700' }}>Шофьори</h2>
        <button onClick={() => setShowModal(true)} style={{
          display: 'flex', alignItems: 'center', gap: '8px',
          padding: '10px 18px', background: 'var(--accent)',
          color: '#0D1117', border: 'none', borderRadius: 'var(--radius)',
          fontSize: '14px', fontWeight: '600',
        }}>
          <Plus size={16} /> Нов шофьор
        </button>
      </div>

      {/* Table */}
      {drivers.length === 0 ? (
        <p style={{ color: 'var(--text-muted)' }}>Няма шофьори.</p>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border)' }}>
              {['Име', 'Телефон', 'Имейл', 'Статус'].map(h => (
                <th key={h} style={{
                  textAlign: 'left', padding: '10px 12px',
                  fontSize: '13px', color: 'var(--text-muted)', fontWeight: '500'
                }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {drivers.map(d => (
              <tr key={d.id} style={{ borderBottom: '1px solid var(--border)' }}>
                <td style={td}>{d.full_name}</td>
                <td style={td}>{d.phone}</td>
                <td style={td}>{d.email || '—'}</td>
                <td style={td}>
                  <span style={{
                    padding: '3px 10px', borderRadius: '20px',
                    fontSize: '12px', fontWeight: '500',
                    background: d.is_active ? 'rgba(34,197,94,0.15)' : 'rgba(239,68,68,0.15)',
                    color: d.is_active ? 'var(--success)' : 'var(--danger)',
                  }}>
                    {d.is_active ? 'Активен' : 'Неактивен'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {/* Modal */}
      {showModal && (
        <div style={{
          position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100,
        }}>
          <div style={{
            background: 'var(--surface)', border: '1px solid var(--border)',
            borderRadius: '12px', padding: '32px', width: '100%', maxWidth: '460px',
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '700' }}>Нов шофьор</h3>
              <button onClick={() => setShowModal(false)} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}>
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              <div style={field}>
                <label style={label}>Име</label>
                <input value={form.first_name}
                  onChange={e => setForm({ ...form, first_name: e.target.value })} required />
              </div>
              <div style={field}>
                <label style={label}>Фамилия</label>
                <input value={form.last_name}
                  onChange={e => setForm({ ...form, last_name: e.target.value })} required />
              </div>
              <div style={field}>
                <label style={label}>Телефон</label>
                <input value={form.phone}
                  onChange={e => setForm({ ...form, phone: e.target.value })} required />
              </div>
              <div style={field}>
                <label style={label}>Имейл</label>
                <input type="email" value={form.email}
                  onChange={e => setForm({ ...form, email: e.target.value })} />
              </div>

              <button type="submit" disabled={saving} style={{
                width: '100%', padding: '12px',
                background: 'var(--accent)', color: '#0D1117',
                border: 'none', borderRadius: 'var(--radius)',
                fontSize: '15px', fontWeight: '600', marginTop: '8px',
                opacity: saving ? 0.7 : 1,
              }}>
                {saving ? 'Запазване...' : 'Създай шофьор'}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

const td = { padding: '12px', fontSize: '14px' }
const field = { marginBottom: '16px' }
const label = { display: 'block', marginBottom: '6px', fontSize: '13px', color: 'var(--text-muted)' }