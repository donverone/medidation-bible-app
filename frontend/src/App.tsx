import { useState } from 'react'
import { BookOpen, Search, MessageCircle, Upload } from 'lucide-react'
import Sidebar from './components/Sidebar'
import ChatPanel from './components/ChatPanel'
import SearchPanel from './components/SearchPanel'
import UploadPanel from './components/UploadPanel'
import { Message } from './types'

type View = 'chat' | 'search' | 'upload'

function App() {
  const [view, setView] = useState<View>('chat')
  const [messages, setMessages] = useState<Message[]>([])
  const [collectionName, setCollectionName] = useState('bible_verses')

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <Sidebar
        view={view}
        setView={setView}
        collectionName={collectionName}
        setCollectionName={setCollectionName}
      />

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center gap-3">
            <BookOpen className="w-8 h-8 text-primary-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                Bible Méditation RAG
              </h1>
              <p className="text-sm text-gray-500">
                Méditation guidée par l'Intelligence Artificielle
              </p>
            </div>
          </div>
        </header>

        {/* Content Area */}
        <main className="flex-1 overflow-hidden">
          {view === 'chat' && (
            <ChatPanel
              messages={messages}
              setMessages={setMessages}
              collectionName={collectionName}
            />
          )}
          {view === 'search' && (
            <SearchPanel collectionName={collectionName} />
          )}
          {view === 'upload' && (
            <UploadPanel collectionName={collectionName} />
          )}
        </main>
      </div>
    </div>
  )
}

export default App
