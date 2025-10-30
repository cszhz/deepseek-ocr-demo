import { useState, useRef } from 'react'
import { uploadFile, recognizeImage } from '../services/api'

interface FileUploadProps {
  onTaskCreated: (taskId: string, imagePreview: string) => void
  onReset: () => void
}

function FileUpload({ onTaskCreated, onReset }: FileUploadProps) {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      onReset() // Clear previous results
      setFile(e.target.files[0])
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
        onReset() // Clear previous results
        setFile(droppedFile)
        setMessage('')
      } else {
        setMessage('Invalid file type. Please upload: JPG, PNG, PDF, or TIFF')
      }
    }
  }

  const handleClickUpload = () => {
    fileInputRef.current?.click()
  }

  const handleUpload = async () => {
    if (!file) {
      setMessage('Please select a file first')
      return
    }

    console.log('[FileUpload] Starting upload...')
    setUploading(true)
    setMessage('Uploading...')

    try {
      // Create image preview URL
      const imagePreviewUrl = URL.createObjectURL(file)
      console.log('[FileUpload] Image preview URL created:', imagePreviewUrl)

      // Upload file
      console.log('[FileUpload] Calling uploadFile API...')
      const uploadResult = await uploadFile(file)
      console.log('[FileUpload] Upload result:', uploadResult)

      if (!uploadResult.success || !uploadResult.file_id) {
        console.error('[FileUpload] Upload failed:', uploadResult.message)
        setMessage('Upload failed: ' + uploadResult.message)
        return
      }

      console.log('[FileUpload] Upload successful, file_id:', uploadResult.file_id)
      setMessage('Upload successful! Starting OCR...')

      // Start OCR recognition
      console.log('[FileUpload] Calling recognizeImage API...')
      const recognizeResult = await recognizeImage(uploadResult.file_id, {
        language: 'en',
        output_format: 'markdown'
      })
      console.log('[FileUpload] Recognize result:', recognizeResult)

      if (recognizeResult.success && recognizeResult.task_id) {
        console.log('[FileUpload] OCR task created, task_id:', recognizeResult.task_id)
        setMessage('OCR task created successfully!')
        onTaskCreated(recognizeResult.task_id, imagePreviewUrl)
        console.log('[FileUpload] onTaskCreated called')
      } else {
        console.error('[FileUpload] Failed to create OCR task')
        setMessage('Failed to create OCR task')
      }
    } catch (error: any) {
      console.error('[FileUpload] Error occurred:', error)
      setMessage('Error: ' + (error.response?.data?.detail || error.message))
    } finally {
      console.log('[FileUpload] Finally block - setting uploading to false')
      setUploading(false)
    }
  }

  return (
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
          {uploading ? 'Processing...' : 'Upload & Recognize'}
        </button>

        {message && <p className="message">{message}</p>}
      </div>
    </div>
  )
}

export default FileUpload
