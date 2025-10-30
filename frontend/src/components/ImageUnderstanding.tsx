import { useState, useEffect, useRef } from 'react'
import { uploadFile, understandImage, getUnderstandingStatus, UnderstandStatusResponse } from '../services/api'

function ImageUnderstanding() {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')
  const [isDragging, setIsDragging] = useState(false)
  const [imagePreview, setImagePreview] = useState<string | null>(null)
  const [taskId, setTaskId] = useState<string | null>(null)
  const [taskStatus, setTaskStatus] = useState<UnderstandStatusResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      resetState()
      setFile(e.target.files[0])
      setImagePreview(URL.createObjectURL(e.target.files[0]))
      setMessage('')
    }
  }

  const handleDragEnter = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(true)
  }

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
  }

  const handleDragLeave = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)
  }

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)

    const files = e.dataTransfer.files
    if (files && files.length > 0) {
      const droppedFile = files[0]
      // Check file type
      const validTypes = ['.jpg', '.jpeg', '.png', '.pdf', '.tiff', '.tif']
      const fileExtension = '.' + droppedFile.name.split('.').pop()?.toLowerCase()

      if (validTypes.includes(fileExtension)) {
        resetState()
        setFile(droppedFile)
        setImagePreview(URL.createObjectURL(droppedFile))
        setMessage('')
      } else {
        setMessage('Invalid file type. Please upload: JPG, PNG, PDF, or TIFF')
      }
    }
  }

  const handleClickUpload = () => {
    fileInputRef.current?.click()
  }

  const resetState = () => {
    setTaskId(null)
    setTaskStatus(null)
    setImagePreview(null)
    setError('')
    setMessage('')
  }

  const handleUpload = async () => {
    if (!file) {
      setMessage('Please select a file first')
      return
    }

    setUploading(true)
    setMessage('Uploading...')
    setError('')  // Clear any previous errors

    try {
      // Upload file
      const uploadResult = await uploadFile(file)

      if (!uploadResult.success || !uploadResult.file_id) {
        setMessage('')
        setError('Upload failed: ' + uploadResult.message)
        setUploading(false)
        return
      }

      setMessage('Upload successful! Starting image understanding...')

      // Start image understanding task
      const understandResult = await understandImage(
        uploadResult.file_id,
        '<image>\nImage description:'
      )

      if (understandResult.success && understandResult.task_id) {
        setMessage('Image understanding task created successfully!')
        setTaskId(understandResult.task_id)
        setLoading(true)
        setUploading(false)
      } else {
        setMessage('')
        setError('Failed to create image understanding task')
        setUploading(false)
      }
    } catch (error: any) {
      setMessage('')
      setError('Error: ' + (error.response?.data?.detail || error.message))
      setUploading(false)
    }
  }

  // Poll for task status
  useEffect(() => {
    if (!taskId) return

    const checkStatus = async () => {
      try {
        const status = await getUnderstandingStatus(taskId)
        setTaskStatus(status)

        // If task is still processing, check again after 1 second for more real-time updates
        if (status.status === 'pending' || status.status === 'processing') {
          setTimeout(checkStatus, 1000)
        } else {
          setLoading(false)
        }
      } catch (err: any) {
        setError('Failed to fetch task status: ' + err.message)
        setLoading(false)
      }
    }

    checkStatus()
  }, [taskId])

  const handleNewImage = () => {
    setFile(null)
    resetState()
  }

  return (
    <div className="image-understanding">
      <div className="file-upload">
        <h2>Upload Image</h2>

        <div
          className={`upload-area ${isDragging ? 'dragging' : ''}`}
          onDragEnter={handleDragEnter}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".jpg,.jpeg,.png,.pdf,.tiff,.tif"
            onChange={handleFileChange}
            disabled={uploading}
            style={{ display: 'none' }}
          />

          {!file ? (
            <div className="drop-zone" onClick={handleClickUpload}>
              <svg
                className="upload-icon"
                width="64"
                height="64"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="17 8 12 3 7 8" />
                <line x1="12" y1="3" x2="12" y2="15" />
              </svg>
              <p className="drop-text">
                {isDragging
                  ? 'Drop file here'
                  : 'Drag & drop an image here or click to browse'}
              </p>
              <p className="drop-hint">Supports: JPG, PNG, PDF, TIFF</p>
            </div>
          ) : (
            <div className="file-info">
              <svg
                className="file-icon"
                width="48"
                height="48"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
              >
                <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z" />
                <polyline points="13 2 13 9 20 9" />
              </svg>
              <div className="file-details">
                <p className="file-name">{file.name}</p>
                <p className="file-size">{(file.size / 1024).toFixed(2)} KB</p>
              </div>
              <button
                className="change-file-btn"
                onClick={handleClickUpload}
                disabled={uploading}
              >
                Change File
              </button>
            </div>
          )}

          <button
            className="upload-btn"
            onClick={handleUpload}
            disabled={!file || uploading}
          >
            {uploading ? 'Processing...' : 'Upload & Understand'}
          </button>

          {message && <p className="message">{message}</p>}
        </div>
      </div>

      {/* Image Preview */}
      {imagePreview && (
        <div className="image-preview">
          <h4>Image Preview</h4>
          <div style={{ display: 'inline-block' }}>
            <img src={imagePreview} alt="Preview" style={{ maxWidth: '100%', height: 'auto' }} />
          </div>
        </div>
      )}

      {/* Task Status and Results */}
      {taskId && (
        <div className="ocr-result">
          <h2>Understanding Results</h2>

          {error && <div className="error">❌ {error}</div>}

          {!error && taskStatus && (
            <>
              <div className="status-info">
                <p>
                  <strong>Status:</strong> {taskStatus.status}
                </p>
                {taskStatus.progress !== undefined && (
                  <>
                    <p>
                      <strong>Progress:</strong> {taskStatus.progress.toFixed(1)}%
                    </p>
                    <div className="progress-bar">
                      <div
                        className="progress-fill"
                        style={{ width: `${taskStatus.progress}%` }}
                      ></div>
                    </div>
                  </>
                )}
              </div>

              {loading && <div className="loading">⏳ Processing image...</div>}

              {taskStatus.status === 'completed' && taskStatus.result && (
                <div className="result-content">
                  <h3>Image Description</h3>

                  <div className="result-metadata">
                    <p>
                      Confidence: {(taskStatus.result.confidence * 100).toFixed(1)}%
                    </p>
                    <p>
                      Processing Time: {taskStatus.result.processing_time.toFixed(2)}s
                    </p>
                  </div>

                  <div className="result-text">
                    <h4>Description:</h4>
                    <div className="markdown-rendered">
                      <p>{taskStatus.result.description}</p>
                    </div>
                  </div>

                  <div className="actions">
                    <button onClick={handleNewImage}>
                      Analyze Another Image
                    </button>
                  </div>
                </div>
              )}

              {taskStatus.status === 'failed' && (
                <div className="error">
                  ❌ Task failed: {taskStatus.error || 'Unknown error'}
                </div>
              )}
            </>
          )}
        </div>
      )}
    </div>
  )
}

export default ImageUnderstanding
