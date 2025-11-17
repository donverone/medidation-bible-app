import { MessageCircle, Search, Upload, Settings } from 'lucide-react'

interface SidebarProps {
  view: 'chat' | 'search' | 'upload'
  setView: (view: 'chat' | 'search' | 'upload') => void
  collectionName: string
  setCollectionName: (name: string) => void
}

export default function Sidebar({
  view,
  setView,
  collectionName,
  setCollectionName,
}: SidebarProps) {
  const navItems = [
    { id: 'chat' as const, icon: MessageCircle, label: 'Chat' },
    { id: 'search' as const, icon: Search, label: 'Recherche' },
    { id: 'upload' as const, icon: Upload, label: 'Upload' },
  ]

  return (
    <div className="w-64 bg-white border-r border-gray-200 flex flex-col">
      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setView(item.id)}
            className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
              view === item.id
                ? 'bg-primary-50 text-primary-700'
                : 'text-gray-700 hover:bg-gray-50'
            }`}
          >
            <item.icon className="w-5 h-5" />
            <span className="font-medium">{item.label}</span>
          </button>
        ))}
      </nav>

      {/* Settings */}
      <div className="p-4 border-t border-gray-200">
        <div className="space-y-3">
          <div className="flex items-center gap-2 text-gray-700">
            <Settings className="w-4 h-4" />
            <span className="text-sm font-medium">Configuration</span>
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">
              Collection
            </label>
            <input
              type="text"
              value={collectionName}
              onChange={(e) => setCollectionName(e.target.value)}
              className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="nom_collection"
            />
          </div>
        </div>
      </div>
    </div>
  )
}
