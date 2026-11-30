
import { useCallback, useEffect, useState } from 'react'
import { FileText, RefreshCw } from 'lucide-react'
import { documentAPI } from '../services/api'

export default function DocumentList({ refreshKey = 0 }) {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadDocuments = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const response = await documentAPI.list()
      setDocuments(response.data.documents || [])
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load documents.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadDocuments()
  }, [loadDocuments, refreshKey])

  return (
    <section className="document-list">
      <div className="document-list-heading">
        <div>
          <h2>My Documents</h2>
          <p>{documents.length} uploaded documents</p>
        </div>

        <button type="button" onClick={loadDocuments}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {loading ? (
        <p>Loading documents...</p>
      ) : error ? (
        <p className="document-list-error">{error}</p>
      ) : documents.length === 0 ? (
        <p>No documents uploaded yet.</p>
      ) : (
        <div className="document-table-wrapper">
          <table className="document-table">
            <thead>
              <tr>
                <th>Document</th>
                <th>Pages</th>
                <th>Chunks</th>
                <th>Uploaded</th>
              </tr>
            </thead>

            <tbody>
              {documents.map((doc) => (
                <tr key={doc.id}>
                  <td>
                    <span className="document-name">
                      <FileText size={18} />
                      {doc.filename}
                    </span>
                  </td>
                  <td>{doc.total_pages}</td>
                  <td>{doc.stored_chunks}</td>
                  <td>
                    {doc.created_at
                      ? new Date(doc.created_at).toLocaleDateString()
                      : 'N/A'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
