
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  BrainCircuit,
  LayoutDashboard,
  Files,
  MessageSquare,
  Search,
  LogOut,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Layout() {
  const { logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const links = [
    { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/documents', label: 'Documents', icon: Files },
    { to: '/chat', label: 'Ask Documents', icon: MessageSquare },
    { to: '/search', label: 'Search', icon: Search },
  ]

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <BrainCircuit size={27} />
          <span>DocuMind AI</span>
        </div>

        <p className="sidebar-label">WORKSPACE</p>

        <nav className="sidebar-nav">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `nav-link ${isActive ? 'active' : ''}`
              }
            >
              <Icon size={19} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <button className="logout-button" onClick={handleLogout}>
          <LogOut size={19} />
          <span>Logout</span>
        </button>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <span>Document Intelligence Workspace</span>
        </header>

        <section className="page-content">
          <Outlet />
        </section>
      </main>
    </div>
  )
}
