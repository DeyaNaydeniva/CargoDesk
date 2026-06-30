import { useEffect, useState } from 'react'
import { vehiclesApi } from '../services/api'
import { Plus, X } from 'lucide-react'

export default function VehiclesPage() {
  const [vehicles, setVehicles] = useState([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ plate_number: '', vehicle_type: '', trailer_plate: '' })
  const [saving, setSaving] = useState(false)

  useEffect(() => { loadVehicles() }, [])

  async function loadVehicles() {
    const { data } = await vehiclesApi.list()
    setVehicles(data)
    setLoading(false)
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setSaving(true)
    try {
      await vehiclesApi.create(form)
      await loadVehicles()
      setShowModal(false)
      setForm({ plate_number: '', vehicle_type: '', trailer_plate: '' })
    } catch {
      alert('Грешка при създаване')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <p style={{ color: 'var(--text-muted)' }}>Зареждане...</p>

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
        <h2 style={{ fontSize: '24px', fontWeight: '700' }}>Превозни средства</h2>
        <button onClick={() => setShowModal(true)} style={{
          display: 'flex', alignItems: 'center', gap: '8px',
          padding: '10px 18px', background: 'var(--accent)',
          color: '#0D1117', border: 'none', borderRadius: 'var(--radius)',
          fontSize: '14px', fontWeight: '600',
        }}>
          <Plus size={16} /> Ново превозно средство
        </button>
      </div>

      {vehicles.length === 0 ? (
        <p style={{ color: 'var(--text-muted)' }}>Няма превозни средства.</p>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border)' }}>
              {['Регистрация', 'Тип', 'Ремарке', 'Статус'].map(h => (
                <th key={h} style={{ textAlign: 'left', padding: '10px 12px', fontSize: '13px', color: 'var(--text-muted)', fontWeight: '500' }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {vehicles.map(v => (
              <tr key={v.id} style={{ borderBottom: '1px solid var(--border)' }}>
                <td style={td}><strong>{v.plate_number}</strong></td>
                <td style={td}>{v.vehicle_type || '—'}</td>
                <td style={td}>{v.trailer_plate || '—'}</td>
                <td style={td}>
                  <span style={{
                    padding: '3px 10px', borderRadius: '20px', fontSize: '12px', fontWeight: '500',
                    background: v.is_active ? 'rgba(34,197,94,0.15)' : 'rgba(239,68,68,0.15)',
                    color: v.is_active ? 'var(--success)' : 'var(--danger)',
                  }}>
                    {v.is_active ? 'Активно' : 'Неактивно'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {showModal && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }}>
          <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: '12px', padding: '32px', width: '100%', maxWidth: '440px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '700' }}>Ново превозно средство</h3>
              <button onClick={() => setShowModal(false)} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}>
                <X size={20} />
              </button>
            </div>
            <form onSubmit={handleSubmit}>
              <div style={field}>
                <label style={label}>Регистрационен номер *</label>
                <input value={form.plate_number} onChange={e => setForm({ ...form, plate_number: e.target.value })} placeholder="CB 1234 AB" required />
              </div>
              <div style={field}>
                <label style={label}>Тип превозно средство</label>
                <input value={form.vehicle_type} onChange={e => setForm({ ...form, vehicle_type: e.target.value })} placeholder="Камион, Ван..." />
              </div>
              <div style={field}>
                <label style={label}>Регистрация на ремарке</label>
                <input value={form.trailer_plate} onChange={e => setForm({ ...form, trailer_plate: e.target.value })} placeholder="CB 5678 AB" />
              </div>
              <button type="submit" disabled={saving} style={{
                width: '100%', padding: '12px', background: 'var(--accent)', color: '#0D1117',
                border: 'none', borderRadius: 'var(--radius)', fontSize: '15px', fontWeight: '600', marginTop: '8px',
                opacity: saving ? 0.7 : 1,
              }}>
                {saving ? 'Запазване...' : 'Създай'}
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
