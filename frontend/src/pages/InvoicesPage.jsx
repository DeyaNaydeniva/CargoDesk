import { useEffect, useState } from 'react'
import { invoicesApi } from '../services/api'
import { Download, Mail, FileText } from 'lucide-react'

const STATUS = {
  draft: { label: 'Чернова', color: 'var(--text-dim)' },
  issued: { label: 'Издадена', color: 'var(--accent)' },
  paid: { label: 'Платена', color: 'var(--success)' },
}

export default function InvoicesPage() {
  const [invoices, setInvoices] = useState([])
  const [loading, setLoading] = useState(true)
  const [busyId, setBusyId] = useState(null)
  const [msg, setMsg] = useState(null)

  useEffect(() => { load() }, [])

  async function load() {
    const { data } = await invoicesApi.list()
    setInvoices(data)
    setLoading(false)
  }

  function flash(text, kind = 'ok') {
    setMsg({ text, kind })
    setTimeout(() => setMsg(null), 4000)
  }

  async function download(inv) {
    setBusyId(inv.id)
    try { await invoicesApi.downloadPdf(inv.id, inv.number) }
    finally { setBusyId(null) }
  }

  async function email(inv) {
    setBusyId(inv.id)
    try {
      const { data } = await invoicesApi.email(inv.id)
      flash(`Изпратена на ${data.sent_to}.`)
    } catch (e) {
      flash(e.response?.data?.error || 'Грешка при изпращане.', 'err')
    } finally { setBusyId(null) }
  }

  if (loading) return <p style={{ color: 'var(--text-muted)' }}>Зареждане...</p>

  const total = invoices.reduce((s, i) => s + parseFloat(i.gross_amount || 0), 0)

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2 style={{ fontSize: 24, fontWeight: 700 }}>Фактури</h2>
        <div style={{ fontSize: 13, color: 'var(--text-muted)' }}>
          Общо издадени: <strong style={{ color: 'var(--text)' }}>{total.toLocaleString('bg-BG', { minimumFractionDigits: 2 })} EUR</strong>
        </div>
      </div>

      {msg && (
        <div style={{
          padding: '10px 14px', borderRadius: 'var(--radius)', marginBottom: 16, fontSize: 13,
          background: msg.kind === 'err' ? 'rgba(239,68,68,0.12)' : 'rgba(34,197,94,0.12)',
          border: `1px solid ${msg.kind === 'err' ? 'var(--danger)' : 'var(--success)'}`,
          color: msg.kind === 'err' ? 'var(--danger)' : 'var(--success)',
        }}>{msg.text}</div>
      )}

      {invoices.length === 0 ? (
        <div style={{ color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: 10 }}>
          <FileText size={18} /> Няма издадени фактури. Генерирай фактура от детайлите на изпълнен курс.
        </div>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border)' }}>
              {['№', 'Клиент', 'Курс', 'Нето', 'ДДС', 'Бруто', 'Дата', 'Статус', ''].map(h => (
                <th key={h} style={{ textAlign: 'left', padding: '10px 12px', fontSize: 13, color: 'var(--text-muted)', fontWeight: 500 }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {invoices.map(inv => {
              const st = STATUS[inv.status] || STATUS.issued
              return (
                <tr key={inv.id} style={{ borderBottom: '1px solid var(--border)' }}>
                  <td style={td}><strong>{inv.number}</strong></td>
                  <td style={td}>{inv.buyer_name}</td>
                  <td style={td}>{inv.course_number}</td>
                  <td style={td}>{inv.net_amount}</td>
                  <td style={td}>{inv.vat_amount}</td>
                  <td style={td}><strong>{inv.gross_amount} {inv.currency}</strong></td>
                  <td style={td}>{new Date(inv.issue_date).toLocaleDateString('bg-BG')}</td>
                  <td style={td}>
                    <span style={{
                      padding: '3px 10px', borderRadius: 20, fontSize: 12, fontWeight: 500,
                      background: `${st.color}22`, color: st.color,
                    }}>{inv.status_display}</span>
                  </td>
                  <td style={{ ...td, whiteSpace: 'nowrap' }}>
                    <button disabled={busyId === inv.id} onClick={() => download(inv)} title="Свали PDF" style={actBtn}>
                      <Download size={16} />
                    </button>
                    <button disabled={busyId === inv.id} onClick={() => email(inv)} title="Изпрати по имейл" style={actBtn}>
                      <Mail size={16} />
                    </button>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      )}
    </div>
  )
}

const td = { padding: '12px', fontSize: 14 }
const actBtn = {
  background: 'none', border: 'none', color: 'var(--accent)', cursor: 'pointer', padding: 6, marginRight: 4,
}
