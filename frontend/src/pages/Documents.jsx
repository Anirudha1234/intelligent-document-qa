
import { useRef, useState } from 'react'
import { Upload, FileText, CheckCircle, AlertCircle, X } from 'lucide-react'
import { documentAPI } from '../services/api'
import DocumentList from '../components/DocumentList'

export default function Documents() {
  const fileInputRef = useRef(null)

  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [refreshKey, setRefreshKey] = useState(0)

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0]

    setError('')
    setResult(null)

    if (!selectedFile) return

    if (!selectedFile.name.toLowerCase().endsWith('.pdf')) {
      setError('Only PDF files are allowed.')
      event.target.value = ''
      setFile(null)
      return
    }

    if (selectedFile.size > 10 * 1024 * 1024) {
      setError('File size must not exceed 10 MB.')
      event.target.value = ''
      setFile(null)
      return
    }

    setFile(selectedFile)
  }

  const handleUpload = async () => {
    if (!file) return

    setLoading(true)
    setProgress(0)
    setError('')
    setResult(null)

    try {
      const response = await documentAPI.upload(
        file,
        setProgress
      )

      setResult(response.data)
      setFile(null)
      setRefreshKey((prev) => prev + 1)

      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Failed to upload document. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="documents-page">
      <div className="page-heading">
        <div>
          <h1>Documents</h1>
          <p>Upload PDF files to your knowledge base.</p>
        </div>
      </div>

      <div className="upload-card">
        <div className="upload-icon">
          <Upload size={30} />
        </div>

        <h2>Upload a PDF Document</h2>
        <p>Choose a PDF file to process and make it searchable.</p>

        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,application/pdf"
          onChange={handleFileChange}
          disabled={loading}
          hidden
        />

        <button
          className="choose-file-button"
          onClick={() => fileInputRef.current?.click()}
          disabled={loading}
        >
          <FileText size={18} />
          Choose PDF
        </button>

        <p className="upload-hint">PDF only · Maximum size 10 MB</p>

        {file && (
          <div className="selected-file">
            <FileText size={20} />
            <div>
              <strong>{file.name}</strong>
              <p>{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
            </div>
            {!loading && (
              <button
                className="remove-file"
                onClick={() => {
                  setFile(null)
                  fileInputRef.current.value = ''
                }}
              >
                <X size={18} />
              </button>
            )}
          </div>
        )}

        {file && (
          <button
            className="upload-button"
            onClick={handleUpload}
            disabled={loading}
          >
            {loading ? 'Processing...' : 'Upload Document'}
          </button>
        )}

        {loading && (
          <div className="progress-container">
            <div className="progress-info">
              <span>Uploading PDF...</span>
              <span>{progress}%</span>
            </div>
            <div className="progress-track">
              <div
                className="progress-fill"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p>Processing may continue after the upload reaches 100%.</p>
          </div>
        )}

        {error && (
          <div className="upload-error">
            <AlertCircle size={19} />
            <span>{error}</span>
          </div>
        )}

        {result && (
          <div className="upload-success">
            <CheckCircle size={23} />
            <div>
              <h3>{result.message}</h3>
              <p><strong>Filename:</strong> {result.filename}</p>
              <p><strong>Total pages:</strong> {result.total_pages}</p>
              <p><strong>Stored chunks:</strong> {result.stored_chunks}</p>
              <p className="document-id">
                Document ID: {result.document_id}
              </p>
            </div>
          </div>
        )}
        </div>
        <DocumentList refreshKey={refreshKey} />
    </div>
  )
}
