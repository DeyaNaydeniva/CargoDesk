import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { LayoutDashboard, Truck, Users, Building2, FileText, Container, LogOut } from 'lucide-react'

export default function Layout() {
  const navigate = useNavigate()

  function handleLogout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    navigate('/login')
  }

  return (
    <div style={{ display: 'flex', height: '100vh' }}>
      {/* Sidebar */}
      <aside style={{
        width: '220px',
        background: 'var(--surface)',
        borderRight: '1px solid var(--border)',
        display: 'flex',
        flexDirection: 'column',
        padding: '24px 0',
      }}>
        {/* Logo */}
        <div style={{ padding: '0 24px 24px', borderBottom: '1px solid var(--border)' }}>
          <h1 style={{ fontSize: '20px', fontWeight: '800', letterSpacing: '1px' }}>
            Cargo<span style={{ color: 'var(--accent)' }}>Desk</span>
          </h1>
        </div>

        {/* Nav */}
        <nav style={{ flex: 1, padding: '16px 12px' }}>
          <NavLink to="/" end style={navStyle}>
            <LayoutDashboard size={18} />
            Dashboard
          </NavLink>
          <NavLink to="/courses" style={navStyle}>
            <Truck size={18} />
            Курсове
          </NavLink>
          <NavLink to="/drivers" style={navStyle}>
            <Users size={18} />
            Шофьори
          </NavLink>
          <NavLink to="/customers" style={navStyle}>
            <Building2 size={18} />
            Клиенти
          </NavLink>
          <NavLink to="/vehicles" style={navStyle}>
            <Container size={18} />
            Превозни средства
          </NavLink>
          <NavLink to="/invoices" style={navStyle}>
            <FileText size={18} />
            Фактури
          </NavLink>
        </nav>

        {/* Logout */}
        <div style={{ padding: '16px 12px' }}>
          <button onClick={handleLogout} style={{
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            width: '100%',
            padding: '10px 12px',
            background: 'none',
            border: 'none',
            color: 'var(--text-muted)',
            borderRadius: 'var(--radius)',
            fontSize: '14px',
            cursor: 'pointer',
          }}>
            <LogOut size={18} />
            Изход
          </button>
        </div>
      </aside>

      {/* Main */}
      <main style={{ flex: 1, overflow: 'auto', padding: '32px' }}>
        <Outlet />
      </main>
    </div>
  )
}

function navStyle({ isActive }) {
  return {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    padding: '10px 12px',
    borderRadius: 'var(--radius)',
    fontSize: '14px',
    fontWeight: '500',
    color: isActive ? 'var(--accent)' : 'var(--text-muted)',
    background: isActive ? 'rgba(0, 212, 170, 0.1)' : 'none',
    marginBottom: '4px',
    textDecoration: 'none',
  }
}