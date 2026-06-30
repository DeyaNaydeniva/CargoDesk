import { useEffect, useState } from 'react'
import { coursesApi, customersApi, driversApi, vehiclesApi } from '../services/api'
import { Plus, X } from 'lucide-react'
import CourseDetailModal from '../components/CourseDetailModal'

export default function CoursesPage() {
  const [courses, setCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [detailId, setDetailId] = useState(null)
  const [customers, setCustomers] = useState([])
  const [drivers, setDrivers] = useState([])
  const [vehicles, setVehicles] = useState([])
  const [form, setForm] = useState({
    customer_id: '', driver_id: '', vehicle_id: '',
    cargo_description: '', loading_address: '',
    loading_date: '', unloading_address: '', price: ''
  })
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    loadCourses()
  }, [])

  async function loadCourses() {
    const { data } = await coursesApi.list()
    setCourses(data)
    setLoading(false)
  }

  async function openModal() {
    const [c, d, v] = await Promise.all([
      customersApi.list(),
      driversApi.list(),
      vehiclesApi.list(),
    ])
    setCustomers(c.data)
    setDrivers(d.data)
    setVehicles(v.data)
    setShowModal(true)
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setSaving(true)
    try {
      await coursesApi.create(form)
      await loadCourses()
      setShowModal(false)
      setForm({
        customer_id: '', driver_id: '', vehicle_id: '',
        cargo_description: '', loading_address: '',
        loading_date: '', unloading_address: '', price: ''
      })
    } catch {
      alert('Грешка при създаване')
    } finally {
      setSaving(false)
    }
  }

  const STATUS_COLORS = {
    new: 'var(--accent)',
    in_progress: 'var(--warning)',
    done: 'var(--success)',
    invoiced: '#A78BFA',
    closed: 'var(--text-dim)',
  }

  if (loading) return <p style={{ color: 'var(--text-muted)' }}>Зареждане...</p>

  return (
    <div>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
        <h2 style={{ fontSize: '24px', fontWeight: '700' }}>Курсове</h2>
        <button onClick={openModal} style={{
          display: 'flex', alignItems: 'center', gap: '8px',
          padding: '10px 18px', background: 'var(--accent)',
          color: '#0D1117', border: 'none', borderRadius: 'var(--radius)',
          fontSize: '14px', fontWeight: '600',
        }}>
          <Plus size={16} /> Нов курс
        </button>
      </div>

      {/* Table */}
      {courses.length === 0 ? (
        <p style={{ color: 'var(--text-muted)' }}>Няма курсове.</p>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border)' }}>
              {['Номер', 'Клиент', 'Шофьор', 'От', 'До', 'Цена', 'Статус'].map(h => (
                <th key={h} style={{
                  textAlign: 'left', padding: '10px 12px',
                  fontSize: '13px', color: 'var(--text-muted)', fontWeight: '500'
                }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {courses.map(course => (
              <tr key={course.id} onClick={() => setDetailId(course.id)}
                style={{ borderBottom: '1px solid var(--border)', cursor: 'pointer' }}
                onMouseEnter={e => e.currentTarget.style.background = 'var(--surface)'}
                onMouseLeave={e => e.currentTarget.style.background = 'transparent'}>
                <td style={td}>{course.number}</td>
                <td style={td}>{course.customer_name}</td>
                <td style={td}>{course.driver_name}</td>
                <td style={td}>{course.loading_address}</td>
                <td style={td}>{course.unloading_address}</td>
                <td style={td}>{course.price} {course.currency}</td>
                <td style={td}>
                  <span style={{
                    padding: '3px 10px', borderRadius: '20px',
                    fontSize: '12px', fontWeight: '500',
                    background: `${STATUS_COLORS[course.status]}22`,
                    color: STATUS_COLORS[course.status],
                  }}>
                    {course.status_display}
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
            borderRadius: '12px', padding: '32px', width: '100%', maxWidth: '520px',
            maxHeight: '90vh', overflowY: 'auto',
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '700' }}>Нов курс</h3>
              <button onClick={() => setShowModal(false)} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}>
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              {/* Client */}
              <div style={field}>
                <label style={label}>Клиент</label>
                <select value={form.customer_id} onChange={e => setForm({ ...form, customer_id: e.target.value })} required>
                  <option value="">Избери клиент</option>
                  {customers.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </div>

              {/* Driver */}
              <div style={field}>
                <label style={label}>Шофьор</label>
                <select value={form.driver_id} onChange={e => setForm({ ...form, driver_id: e.target.value })} required>
                  <option value="">Избери шофьор</option>
                  {drivers.map(d => <option key={d.id} value={d.id}>{d.full_name}</option>)}
                </select>
              </div>

              {/* Vehicle */}
              <div style={field}>
                <label style={label}>Превозно средство</label>
                <select value={form.vehicle_id} onChange={e => setForm({ ...form, vehicle_id: e.target.value })} required>
                  <option value="">Избери превозно средство</option>
                  {vehicles.map(v => <option key={v.id} value={v.id}>{v.plate_number}</option>)}
                </select>
              </div>

              {/* Cargo */}
              <div style={field}>
                <label style={label}>Описание на товара</label>
                <textarea rows={2} value={form.cargo_description}
                  onChange={e => setForm({ ...form, cargo_description: e.target.value })} required />
              </div>

              {/* Loading */}
              <div style={field}>
                <label style={label}>Адрес на товарене</label>
                <input value={form.loading_address}
                  onChange={e => setForm({ ...form, loading_address: e.target.value })} required />
              </div>

              {/* Loading date */}
              <div style={field}>
                <label style={label}>Дата на товарене</label>
                <input type="datetime-local" value={form.loading_date}
                  onChange={e => setForm({ ...form, loading_date: e.target.value })} required />
              </div>

              {/* Unloading */}
              <div style={field}>
                <label style={label}>Адрес на разтоварване</label>
                <input value={form.unloading_address}
                  onChange={e => setForm({ ...form, unloading_address: e.target.value })} required />
              </div>

              {/* Price */}
              <div style={field}>
                <label style={label}>Цена (EUR)</label>
                <input type="number" step="0.01" value={form.price}
                  onChange={e => setForm({ ...form, price: e.target.value })} required />
              </div>

              <button type="submit" disabled={saving} style={{
                width: '100%', padding: '12px',
                background: 'var(--accent)', color: '#0D1117',
                border: 'none', borderRadius: 'var(--radius)',
                fontSize: '15px', fontWeight: '600', marginTop: '8px',
                opacity: saving ? 0.7 : 1,
              }}>
                {saving ? 'Запазване...' : 'Създай курс'}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Course detail / workflow */}
      {detailId && (
        <CourseDetailModal
          courseId={detailId}
          onClose={() => setDetailId(null)}
          onChanged={loadCourses}
        />
      )}
    </div>
  )
}

const td = { padding: '12px', fontSize: '14px' }
const field = { marginBottom: '16px' }
const label = { display: 'block', marginBottom: '6px', fontSize: '13px', color: 'var(--text-muted)' }