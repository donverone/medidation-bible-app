/**
 * Types TypeScript pour l'application
 */

export interface Message {
  role: 'user' | 'assistant' | 'system'
  content: string
  sources?: Source[]
}

export interface Source {
  index: number
  content: string
  metadata: Record<string, any>
  score: number
}

export interface SearchResult {
  content: string
  metadata: Record<string, any>
  score: number
}

export interface ChatResponse {
  answer: string
  sources: Source[]
  model: string
  usage?: {
    prompt_tokens: number
    completion_tokens: number
    total_tokens: number
  }
}

export interface SearchResponse {
  query: string
  results: SearchResult[]
  count: number
}

export interface IngestResponse {
  success: boolean
  documents_processed: number
  chunks_created: number
  document_ids: string[]
  collection_name: string
}
