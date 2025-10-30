import { useState } from 'react'
import FileUpload from './components/FileUpload'
import OCRResult from './components/OCRResult'
import ImageUnderstanding from './components/ImageUnderstanding'
import ObjectDetection from './components/ObjectDetection'
import './App.css'

type TabType = 'ocr' | 'understanding' | 'detection'

function App() {
  const [activeTab, setActiveTab] = useState<TabType>('ocr')
  const [taskId, setTaskId] = useState<string | null>(null)
  const [uploadedImage, setUploadedImage] = useState<string | null>(null)

  const handleTaskCreated = (newTaskId: string, imagePreview: string) => {
    setTaskId(newTaskId)
    setUploadedImage(imagePreview)
  }

  const handleReset = () => {
    setTaskId(null)
    setUploadedImage(null)
  }

  const handleTabChange = (tab: TabType) => {
    setActiveTab(tab)
    // Reset state when switching tabs
    handleReset()
  }

  return (
    <div className="App">
      <header>
        <h1>🔍 DeepSeek-OCR</h1>
        <p>AI-Powered Text Recognition</p>
      </header>

      <nav className="tab-navigation">
        <button
          className={`tab-button ${activeTab === 'ocr' ? 'active' : ''}`}
          onClick={() => handleTabChange('ocr')}
        >
          📝 文本提取与识别
        </button>
        <button
          className={`tab-button ${activeTab === 'understanding' ? 'active' : ''}`}
          onClick={() => handleTabChange('understanding')}
        >
          🖼️ 图片理解
        </button>
        <button
          className={`tab-button ${activeTab === 'detection' ? 'active' : ''}`}
          onClick={() => handleTabChange('detection')}
        >
          🎯 物体检测
        </button>
      </nav>

      <main>
        {activeTab === 'ocr' && (
          <>
            <FileUpload onTaskCreated={handleTaskCreated} onReset={handleReset} />
            {taskId && <OCRResult taskId={taskId} imagePreview={uploadedImage} />}
          </>
        )}

        {activeTab === 'understanding' && <ImageUnderstanding />}

        {activeTab === 'detection' && <ObjectDetection />}
      </main>

      <footer>
        <p>Powered by DeepSeek-OCR | MVP Version 1.0</p>
      </footer>
    </div>
  )
}

export default App
