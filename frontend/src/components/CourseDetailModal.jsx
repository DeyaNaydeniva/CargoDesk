import { useEffect, useState, useRef } from 'react'
import {
  X, Download, Mail, FileText, Upload, Trash2, CheckCircle2, Loader2,
} from 'lucide-react'
import { coursesApi, documentsApi, invoicesApi } from '../services/api'

const STATUS_COLORS = {
  new: 'var(--accent)',
  in_progress: 'var(--warning)',
  done: 'var(--success)',
  invoiced: '#A78BFA',
  closed: 'var(--text-dim)',
}

// Какво е следващото действие според жизнения цикъл (тех. док. 2.2).
const NEXT_STATUS = {
  new: { status: 'in_progress', label: 'Маркирай „В процес“' },
  in_progress: { status: 'done', label: 'Маркирай „Изпълнен“' },
  invoiced: { status: 'closed', label: 'Маркирай „Приключен“ (платена)' },
}

const DOC_TYPES = [
  ['cmr', 'CMR (товарителница)'],
  ['invoice', 'Фактура'],
  ['weight_note', 'Кантарна бележка'],
  ['photo', 'Снимка'],
  ['contract', 'Договор'],
  ['customs', 'Митнически'],
  ['other', 'Друго'],
]

function fmtDate(s) {
  if (!s) return '—'
  return new Date(s).toLocaleString('bg-BG', {
    day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit',
  })
}

export default function CourseDetailModal({ courseId, onClose, onChanged }) {
  const [course, setCourse] = useState(null)
  const [documents, setDocuments] = useState([])
  const [invoice, setInvoice] = useState(null)
  const [busy, setBusy] = useState(false)
  const [docType, setDocType] = useState('cmr')
  const [msg, setMsg] = useState(null)
  const fileRef = useRef(null)

  useEffect(() => { load() }, [courseId])

  async function load() {
    const { data } = await coursesApi.get(courseId)
    setCourse(data)
    const docs = await documentsApi.listForCourse(courseId)
    setDocuments(docs.data)
    if (['invoiced', 'closed'].includes(data.status)) {
      const inv = await invoicesApi.list()
      setInvoice(inv.data.find(i => i.course === courseId) || null)
    } else {
      setInvoice(null)
    }
  }

  function flash(text, kind = 'ok') {
    setMsg({ text, kind })
    setTimeout(() => setMsg(null), 4000)
  }

  async function advanceStatus(status) {
    setBusy(true)
    try {
      await coursesApi.changeStatus(courseId, status)
      await load()
      onChanged?.()
      flash('Статусът е обновен.')
    } catch {
      flash('Грешка при смяна на статуса.', 'err')
    } finally {
      setBusy(false)
    }
  }

  async function generateInvoice() {
    setBusy(true)
    try {
      await invoicesApi.generate(courseId)
      await load()
      onChanged?.()
      flash('Фактурата е генерирана.')
    } catch (e) {
      flash(e.response?.data?.error || 'Грешка при генериране на фактура.', 'err')
    } finally {
      setBusy(false)
    }
  }

  async function downloadOrder() {
    setBusy(true)
    try { await coursesApi.downloadOrder(courseId, course.number) }
    finally { setBusy(false) }
  }

  async function emailOrder() {
    setBusy(true)
    try {
      const { data } = await coursesApi.emailOrder(courseId)
      flash(`Нареждането е изпратено на ${data.sent_to}.`)
    } catch (e) {
      flash(e.response?.data?.error || 'Грешка при изпращане.', 'err')
    } finally { setBusy(false) }
  }

  async function uploadDocument(e) {
    const file = e.target.files?.[0]
    if (!file) return
    setBusy(true)
    try {
      const fd = new FormData()
      fd.append('course', courseId)
      fd.append('doc_type', docType)
      fd.append('file', file)
      await documentsApi.upload(fd)
      const docs = await documentsApi.listForCourse(courseId)
      setDocuments(docs.data)
      flash('Документът е качен.')
    } catch (err) {
      const detail = err.response?.data?.file?.[0] || 'Грешка при качване.'
      flash(detail, 'err')
    } finally {
      setBusy(false)
      if (fileRef.current) fileRef.current.value = ''
    }
  }

  async function deleteDocument(id) {
    setBusy(true)
    try {
      await documentsApi.delete(id)
      setDocuments(documents.filter(d => d.id !== id))
    } finally { setBusy(false) }
  }

  async function emailInvoice() {
    setBusy(true)
    try {
      const { data } = await invoicesApi.email(invoice.id)
      flash(`Фактурата е изпратена на ${data.sent_to}.`)
    } catch (e) {
      flash(e.response?.data?.error || 'Грешка при изпращане.', 'err')
    } finally { setBusy(false) }
  }

  if (!course) {
    return (
      <Overlay onClose={onClose}>
        <div style={{ padding: 48, textAlign: 'center', color: 'var(--text-muted)' }}>
          <Loader2 className="spin" size={24} /> Зареждане...
        </div>
      </Overlay>
    )
  }

  const next = NEXT_STATUS[course.status]

  return (
    <Overlay onClose={onClose}>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 20 }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <h3 style={{ fontSize: 20, fontWeight: 700 }}>Курс {course.number}</h3>
            <span style={{
              padding: '3px 12px', borderRadius: 20, fontSize: 12, fontWeight: 600,
              background: `${STATUS_COLORS[course.status]}22`, color: STATUS_COLORS[course.status],
            }}>{course.status_display}</span>
          </div>
          <p style={{ color: 'var(--text-muted)', fontSize: 13, marginTop: 4 }}>
            {course.customer.name}
          </p>
        </div>
        <button onClick={onClose} style={iconBtn}><X size={20} /></button>
      </div>

      {msg && (
        <div style={{
          padding: '10px 14px', borderRadius: 'var(--radius)', marginBottom: 16, fontSize: 13,
          background: msg.kind === 'err' ? 'rgba(239,68,68,0.12)' : 'rgba(34,197,94,0.12)',
          border: `1px solid ${msg.kind === 'err' ? 'var(--danger)' : 'var(--success)'}`,
          color: msg.kind === 'err' ? 'var(--danger)' : 'var(--success)',
        }}>{msg.text}</div>
      )}

      {/* Info grid */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14, marginBottom: 24 }}>
        <Info label="Шофьор" value={`${course.driver.first_name} ${course.driver.last_name}`} />
        <Info label="Превозно средство" value={course.vehicle.plate_number} />
        <Info label="Товарене" value={`${course.loading_address} · ${fmtDate(course.loading_date)}`} />
        <Info label="Разтоварване" value={`${course.unloading_address} · ${fmtDate(course.unloading_date)}`} />
        <Info label="Товар" value={course.cargo_description} />
        <Info label="Тегло" value={course.cargo_weight ? `${course.cargo_weight} кг` : '—'} />
        <Info label="Цена" value={`${course.price} ${course.currency}`} />
        <Info label="Бележки" value={course.notes || '—'} />
      </div>

      {/* Workflow actions */}
      <Section title="Работен поток">
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
          {next && (
            <button disabled={busy} onClick={() => advanceStatus(next.status)} style={primaryBtn}>
              <CheckCircle2 size={16} /> {next.label}
            </button>
          )}
          {course.status === 'done' && (
            <button disabled={busy} onClick={generateInvoice} style={primaryBtn}>
              <FileText size={16} /> Генерирай фактура
            </button>
          )}
          <button disabled={busy} onClick={downloadOrder} style={secondaryBtn}>
            <Download size={16} /> Свали нареждане (PDF)
          </button>
          <button disabled={busy} onClick={emailOrder} style={secondaryBtn}>
            <Mail size={16} /> Изпрати на шофьора
          </button>
        </div>
      </Section>

      {/* Invoice */}
      {invoice && (
        <Section title="Фактура">
          <div style={{
            display: 'flex', alignItems: 'center', justifyContent: 'space-between',
            background: 'var(--surface2)', borderRadius: 'var(--radius)', padding: '12px 16px',
          }}>
            <div>
              <div style={{ fontWeight: 600, fontSize: 14 }}>№ {invoice.number}</div>
              <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                Нето {invoice.net_amount} · ДДС {invoice.vat_amount} · Бруто {invoice.gross_amount} {invoice.currency}
              </div>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button disabled={busy} onClick={() => invoicesApi.downloadPdf(invoice.id, invoice.number)} style={secondaryBtn}>
                <Download size={16} /> PDF
              </button>
              <button disabled={busy} onClick={emailInvoice} style={secondaryBtn}>
                <Mail size={16} /> Имейл
              </button>
            </div>
          </div>
        </Section>
      )}

      {/* Documents */}
      <Section title={`Документи (${documents.length})`}>
        <div style={{ display: 'flex', gap: 10, marginBottom: 14, flexWrap: 'wrap' }}>
          <select value={docType} onChange={e => setDocType(e.target.value)} style={{ maxWidth: 220 }}>
            {DOC_TYPES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
          <button disabled={busy} onClick={() => fileRef.current?.click()} style={secondaryBtn}>
            <Upload size={16} /> Качи файл
          </button>
          <input ref={fileRef} type="file" hidden accept=".pdf,.jpg,.jpeg,.png,.tiff,.tif" onChange={uploadDocument} />
        </div>
        {documents.length === 0 ? (
          <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>Няма качени документи.</p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
            {documents.map(d => (
              <div key={d.id} style={{
                display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                padding: '8px 12px', background: 'var(--surface2)', borderRadius: 'var(--radius)',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, minWidth: 0 }}>
                  <FileText size={16} color="var(--text-muted)" />
                  <a href={d.file_url} target="_blank" rel="noreferrer" style={{
                    fontSize: 13, color: 'var(--text)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
                  }}>{d.original_name}</a>
                  <span style={{ fontSize: 11, color: 'var(--text-dim)' }}>{d.doc_type_display}</span>
                </div>
                <button disabled={busy} onClick={() => deleteDocument(d.id)} style={iconBtn}>
                  <Trash2 size={15} color="var(--danger)" />
                </button>
              </div>
            ))}
          </div>
        )}
      </Section>
    </Overlay>
  )
}

function Overlay({ children, onClose }) {
  return (
    <div onClick={onClose} style={{
      position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100, padding: 20,
    }}>
      <div onClick={e => e.stopPropagation()} style={{
        background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 12,
        padding: 28, width: '100%', maxWidth: 640, maxHeight: '90vh', overflowY: 'auto',
      }}>
        {children}
      </div>
    </div>
  )
}

function Info({ label, value }) {
  return (
    <div>
      <div style={{ fontSize: 11, color: 'var(--text-dim)', marginBottom: 3, textTransform: 'uppercase', letterSpacing: '0.5px' }}>{label}</div>
      <div style={{ fontSize: 14 }}>{value}</div>
    </div>
  )
}

function Section({ title, children }) {
  return (
    <div style={{ marginBottom: 22, paddingTop: 18, borderTop: '1px solid var(--border)' }}>
      <h4 style={{ fontSize: 14, fontWeight: 600, marginBottom: 12, color: 'var(--text-muted)' }}>{title}</h4>
      {children}
    </div>
  )
}

const iconBtn = { background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', padding: 4 }
const baseBtn = {
  display: 'inline-flex', alignItems: 'center', gap: 8, padding: '9px 14px',
  borderRadius: 'var(--radius)', fontSize: 13, fontWeight: 600, cursor: 'pointer',
}
const primaryBtn = { ...baseBtn, background: 'var(--accent)', color: '#0D1117', border: 'none' }
const secondaryBtn = { ...baseBtn, background: 'transparent', color: 'var(--accent)', border: '1px solid var(--accent)' }
