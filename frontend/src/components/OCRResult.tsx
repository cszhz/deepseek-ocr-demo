import { useState, useEffect } from 'react'
import { getTaskStatus, TaskStatusResponse } from '../services/api'
import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import remarkGfm from 'remark-gfm'
import rehypeKatex from 'rehype-katex'
import 'katex/dist/katex.min.css'

interface OCRResultProps {
  taskId: string
  imagePreview: string | null
}

function OCRResult({ taskId, imagePreview }: OCRResultProps) {
  const [taskStatus, setTaskStatus] = useState<TaskStatusResponse | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const checkStatus = async () => {
      try {
        const status = await getTaskStatus(taskId)
        setTaskStatus(status)

        // If task is still processing, check again after 2 seconds
        if (status.status === 'pending' || status.status === 'processing') {
          setTimeout(checkStatus, 2000)
        }
      } catch (err: any) {
        setError('Failed to fetch task status: ' + err.message)
      }
    }

    checkStatus()
  }, [taskId])

  const handleDownload = (format: string) => {
    const url = `http://localhost:8000/api/v1/recognize/${taskId}/export?format=${format}`
    const link = document.createElement('a')
    link.href = url
    link.download = `ocr_result.${format}`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const preprocessMarkdown = (markdown: string) => {
    // Convert LaTeX-style \[...\] to $$...$$
    let processed = markdown.replace(/\\\[([\s\S]*?)\\\]/g, (_match, p1) => {
      // If the block starts with = or other operators, move them outside
      const trimmed = p1.trim()
      const startsWithOperator = /^[=+\-*/<>]/.test(trimmed)

      if (startsWithOperator) {
        const operator = trimmed[0]
        const rest = trimmed.substring(1).trim()
        return `${operator} $$${rest}$$`
      }

      return `$$${p1}$$`
    })
    // Convert LaTeX-style \(...\) to $...$
    processed = processed.replace(/\\\((.*?)\\\)/g, (_match, p1) => `$${p1}$`)

    return processed
  }

  if (error) {
    return <div className="error">❌ {error}</div>
  }

  if (!taskStatus) {
    return <div className="loading">⏳ Loading...</div>
  }

  return (
    <div className="ocr-result">
      <h2>OCR Results</h2>

      <div className="status-info">
        <p>Task ID: {taskStatus.task_id}</p>
        <p>Status: {taskStatus.status.toUpperCase()}</p>
        <p>Progress: {taskStatus.progress}%</p>

        {taskStatus.status === 'processing' && (
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${taskStatus.progress}%` }}
            />
          </div>
        )}
      </div>

      {taskStatus.status === 'completed' && taskStatus.result && (
        <div className="result-content">
          <h3>Recognized Text</h3>

          <div className="result-metadata">
            <p>Confidence: {(taskStatus.result.confidence * 100).toFixed(1)}%</p>
            <p>Characters: {taskStatus.result.char_count}</p>
            <p>Processing Time: {taskStatus.result.processing_time.toFixed(2)}s</p>
          </div>

          {imagePreview && (
            <div className="image-preview">
              <h4>Uploaded Image:</h4>
              <img src={imagePreview} alt="Uploaded document" />
            </div>
          )}

          <div className="result-text">
            <div className="markdown-container">
              <div className="markdown-source">
                <h4>Markdown Output:</h4>
                <pre>{taskStatus.result.markdown || taskStatus.result.text}</pre>
              </div>
              <div className="markdown-preview">
                <h4>Markdown Preview:</h4>
                <details style={{marginBottom: '10px', padding: '10px', background: '#f0f0f0', borderRadius: '4px'}}>
                  <summary style={{cursor: 'pointer', fontWeight: 'bold'}}>Debug: Converted Markdown</summary>
                  <pre style={{marginTop: '10px', fontSize: '0.8em', whiteSpace: 'pre-wrap'}}>
                    {preprocessMarkdown(taskStatus.result.markdown || taskStatus.result.text)}
                  </pre>
                </details>
                <div className="markdown-rendered">
                  <ReactMarkdown
                    remarkPlugins={[remarkMath, remarkGfm]}
                    rehypePlugins={[[rehypeKatex, {
                      throwOnError: false,
                      errorColor: '#cc0000',
                      strict: false
                    }]]}
                  >
                    {preprocessMarkdown(taskStatus.result.markdown || taskStatus.result.text)}
                  </ReactMarkdown>
                </div>
              </div>
            </div>
          </div>

          <div className="actions">
            <button onClick={() => navigator.clipboard.writeText(taskStatus.result!.text)}>
              📋 Copy Text
            </button>
            <button onClick={() => handleDownload('txt')}>
              📄 Download TXT
            </button>
            <button onClick={() => handleDownload('md')}>
              📝 Download Markdown
            </button>
            <button onClick={() => handleDownload('json')}>
              📦 Download JSON
            </button>
          </div>
        </div>
      )}

      {taskStatus.status === 'failed' && (
        <div className="error">
          ❌ Recognition failed: {taskStatus.error}
        </div>
      )}
    </div>
  )
}

export default OCRResult
