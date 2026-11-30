
import { Files, MessageSquare, Upload, Search } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

export default function Dashboard() {
  const navigate = useNavigate()

  return (
    <div>
      <div className="page-heading">
        <div>
          <h1>Welcome to your workspace</h1>
          <p>Manage your documents and get AI-powered answers.</p>
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <Files />
          <p>Document Management</p>
          <h2>Upload PDFs</h2>
        </div>

        <div className="stat-card">
          <MessageSquare />
          <p>AI Assistant</p>
          <h2>Ask Questions</h2>
        </div>
      </div>

      <div className="quick-actions">
        <h2>Get Started</h2>
        <p>Choose what you want to do next.</p>

        <div className="action-grid">
          <button onClick={() => navigate('/documents')}>
            <Upload />
            <span>Upload Documents</span>
          </button>

          <button onClick={() => navigate('/chat')}>
            <MessageSquare />
            <span>Ask Documents</span>
          </button>

          <button onClick={() => navigate('/search')}>
            <Search />
            <span>Search Documents</span>
          </button>
        </div>
      </div>
    </div>
  )
}
