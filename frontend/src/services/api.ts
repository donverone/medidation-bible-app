/**
 * Service API pour communiquer avec le backend
 */
import axios from 'axios'
import { ChatResponse, SearchResponse, IngestResponse } from '../types'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const apiService = {
  // Health check
  async healthCheck() {
    const response = await api.get('/health')
    return response.data
  },

  // Chat
  async chat(
    query: string,
    collectionName: string = 'bible_verses',
    conversationHistory?: Array<{ role: string; content: string }>
  ): Promise<ChatResponse> {
    const response = await api.post<ChatResponse>('/chat/', {
      query,
      collection_name: collectionName,
      conversation_history: conversationHistory,
      stream: false,
    })
    return response.data
  },

  // Search
  async search(
    query: string,
    topK: number = 5,
    collectionName: string = 'bible_verses'
  ): Promise<SearchResponse> {
    const response = await api.post<SearchResponse>('/search/', {
      query,
      top_k: topK,
      collection_name: collectionName,
    })
    return response.data
  },

  // Upload and ingest
  async uploadFile(
    file: File,
    collectionName: string = 'bible_verses'
  ): Promise<IngestResponse> {
    const formData = new FormData()
    formData.append('file', file)

    const response = await api.post<IngestResponse>(
      `/ingest/upload?collection_name=${collectionName}`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  // Get stats
  async getStats(collectionName: string = 'bible_verses') {
    const response = await api.get('/metrics', {
      params: { collection_name: collectionName },
    })
    return response.data
  },
}

export default apiService
