
import { useEffect, useRef, useState } from 'react'
import { Send, Plus, Bot, User, FileText, LoaderCircle } from 'lucide-react'
import { chatAPI } from '../services/api'

export default function Chat() {
  const [messages, setMessages] = useState([])
  const [query, setQuery] = useState('')
  const [conversationId, setConversationId] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const handleSend = async (event) => {
    event.preventDefault()

    const question = query.trim()

    if (!question || loading) return

    setQuery('')
    setError('')
    setMessages((prev) => [
      ...prev,
      { role: 'user', content: question },
    ])

    setLoading(true)

    try {
      const response = await chatAPI.sendMessage({
        query: question,
        conversation_id: conversationId,
        k: 5,
      })

      const data = response.data

      setConversationId(data.conversation_id)

      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: data.answer,
          sources: data.sources || [],
          rewrittenQuery: data.rewritten_query,
        },
      ])
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Something went wrong. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  const handleNewChat = () => {
    setMessages([])
    setConversationId(null)
    setQuery('')
    setError('')
  }

  return (
    <div className="chat-page">
      <div className="page-heading chat-heading">
        <div>
          <h1>AI Assistant</h1>
          <p>Ask questions about your uploaded documents.</p>
        </div>

        <button
          type="button"
          className="new-chat-button"
          onClick={handleNewChat}
        >
          <Plus size={17} />
          New Chat
        </button>
      </div>

      <div className="chat-container">
        <div className="chat-messages">
          {messages.length === 0 && (
            <div className="chat-empty">
              <div className="chat-empty-icon">
                <Bot size={35} />
              </div>

              <h2>How can I help you?</h2>

              <p>
                Ask questions about your uploaded PDFs.
                I'll find relevant information and provide source citations.
              </p>

              <div className="suggestion-list">
                <button
                  type="button"
                  onClick={() => setQuery('Summarize the uploaded document.')}
                >
                  Summarize the document
                </button>

                <button
                  type="button"
                  onClick={() => setQuery('What are the main topics covered?')}
                >
                  Find the main topics
                </button>
              </div>
            </div>
          )}

          {messages.map((message, index) => (
            <div
              className={`chat-message ${message.role}`}
              key={index}
            >
              <div className="message-avatar">
                {message.role === 'user'
                  ? <User size={19} />
                  : <Bot size={19} />}
              </div>

              <div className="message-content">
                <span className="message-role">
                  {message.role === 'user' ? 'You' : 'AI Assistant'}
                </span>

                <div className="message-text">
                  {message.content}
                </div>

                {message.rewrittenQuery && (
                  <details className="rewritten-query">
                    <summary>View processed query</summary>
                    <p>{message.rewrittenQuery}</p>
                  </details>
                )}

                {message.sources?.length > 0 && (
                  <div className="message-sources">
                    <h4>
                      <FileText size={16} />
                      Sources ({message.sources.length})
                    </h4>

                    {message.sources.map((source, sourceIndex) => (
                      <div
                        className="source-item"
                        key={`${source.document_id}-${source.page_number}-${sourceIndex}`}
                      >
                        <FileText size={15} />
                        <span>{source.filename}</span>
                        <span className="source-page">
                          Page {source.page_number}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="chat-message assistant">
              <div className="message-avatar">
                <Bot size={19} />
              </div>

              <div className="message-content">
                <span className="message-role">AI Assistant</span>
                <div className="typing-indicator">
                  <LoaderCircle size={17} />
                  Searching documents and generating answer...
                </div>
              </div>
            </div>
          )}

          {error && (
            <div className="chat-error">
              {error}
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        <form className="chat-input-area" onSubmit={handleSend}>
          <textarea
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Ask something about your documents..."
            rows={2}
            disabled={loading}
            onKeyDown={(event) => {
              if (
                event.key === 'Enter' &&
                !event.shiftKey
              ) {
                event.preventDefault()
                handleSend(event)
              }
            }}
          />

          <button
            type="submit"
            className="send-button"
            disabled={loading || !query.trim()}
            aria-label="Send message"
          >
            <Send size={19} />
          </button>
        </form>

        <p className="chat-disclaimer">
          AI-generated answers may contain mistakes. Verify important information
          using the cited document pages.
        </p>
      </div>
    </div>
  )
}
