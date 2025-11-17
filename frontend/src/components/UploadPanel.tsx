import { useState } from 'react'
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import apiService from '../services/api'
import { IngestResponse } from '../types'

interface UploadPanelProps {
  collectionName: string
}

export default function UploadPanel({ collectionName }: UploadPanelProps) {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<IngestResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const allowedExtensions = ['txt', 'pdf', 'csv', 'json']

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      const extension = selectedFile.name.split('.').pop()?.toLowerCase()
      if (extension && allowedExtensions.includes(extension)) {
        setFile(selectedFile)
        setError(null)
        setResult(null)
      } else {
        setError(`Format non supporté. Formats acceptés: ${allowedExtensions.join(', ')}`)
        setFile(null)
      }
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setUploading(true)
    setError(null)
    setResult(null)

    try {
      const response = await apiService.uploadFile(file, collectionName)
      setResult(response)
      setFile(null)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Erreur lors de l\'upload')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="h-full overflow-y-auto p-6">
      <div className="max-w-3xl mx-auto space-y-6">
        {/* Header */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            Upload de Documents
          </h2>
          <p className="text-gray-600">
            Importez vos documents bibliques pour les ajouter à la base de connaissance
          </p>
        </div>

        {/* File Input */}
        <div className="bg-white border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-primary-500 transition-colors">
          <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400" />

          <label className="cursor-pointer">
            <span className="text-primary-600 hover:text-primary-700 font-medium">
              Choisir un fichier
            </span>
            <input
              type="file"
              className="hidden"
              onChange={handleFileChange}
              accept=".txt,.pdf,.csv,.json"
            />
          </label>

          <p className="text-sm text-gray-500 mt-2">
            Formats acceptés: {allowedExtensions.join(', ')}
          </p>

          {file && (
            <div className="mt-4 flex items-center justify-center gap-2 text-gray-700">
              <FileText className="w-5 h-5" />
              <span className="font-medium">{file.name}</span>
            </div>
          )}
        </div>

        {/* Upload Button */}
        {file && (
          <button
            onClick={handleUpload}
            disabled={uploading}
            className="w-full py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 flex items-center justify-center gap-2"
          >
            {uploading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Ingestion en cours...
              </>
            ) : (
              <>
                <Upload className="w-5 h-5" />
                Ingérer le document
              </>
            )}
          </button>
        )}

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-medium text-red-900">Erreur</p>
              <p className="text-sm text-red-700">{error}</p>
            </div>
          </div>
        )}

        {/* Success Result */}
        {result && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-start gap-3 mb-3">
              <CheckCircle className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium text-green-900">Ingestion réussie!</p>
                <p className="text-sm text-green-700">
                  Le document a été traité avec succès
                </p>
              </div>
            </div>

            <div className="bg-white rounded p-3 space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Documents traités:</span>
                <span className="font-medium">{result.documents_processed}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Chunks créés:</span>
                <span className="font-medium">{result.chunks_created}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Collection:</span>
                <span className="font-medium">{result.collection_name}</span>
              </div>
            </div>
          </div>
        )}

        {/* Info */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p className="font-medium text-blue-900 mb-2">ℹ️ Formats supportés</p>
          <ul className="text-sm text-blue-700 space-y-1">
            <li><strong>TXT:</strong> Fichiers texte simples</li>
            <li><strong>PDF:</strong> Documents PDF (extraction par page)</li>
            <li><strong>CSV:</strong> Format biblique (book, chapter, verse, text) ou générique</li>
            <li><strong>JSON:</strong> Objets avec champ 'content' ou 'text'</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
