# Architecture Technique - Bible Méditation RAG

## Vue d'Ensemble

Bible Méditation RAG est une application de méditation biblique utilisant une architecture RAG (Retrieval-Augmented Generation) pour fournir des réponses contextuelles et précises basées sur les Écritures.

## Architecture Globale

```
┌─────────────────────────────────────────────────────────────────┐
│                        Couche Présentation                      │
├─────────────────┬───────────────────┬───────────────────────────┤
│  Frontend React │  Streamlit Demo   │   API Clients Externes    │
│  (Port 3000)    │  (Port 8501)      │   (HTTP/REST)             │
└────────┬────────┴────────┬──────────┴──────────┬────────────────┘
         │                 │                     │
         └─────────────────┴─────────────────────┘
                           │
                           ↓
         ┌─────────────────────────────────────────────┐
         │         Backend API (FastAPI)               │
         │            (Port 8000)                      │
         ├─────────────────────────────────────────────┤
         │  • Health & Metrics                         │
         │  • Ingestion Endpoints                      │
         │  • Search Endpoints                         │
         │  • Chat Endpoints                           │
         └────────┬────────────────────┬────────────────┘
                  │                    │
         ┌────────▼────────┐  ┌────────▼────────┐
         │   RAG Service   │  │  LLM Adapter    │
         │                 │  │  (Multi-Prov)   │
         └────────┬────────┘  └────────┬────────┘
                  │                    │
         ┌────────▼────────┐  ┌────────▼────────┐
         │   Vector DB     │  │   LLM APIs      │
         │  Chroma/FAISS   │  │  (External)     │
         └─────────────────┘  └─────────────────┘
                  │
         ┌────────▼────────┐
         │   PostgreSQL    │
         │   + pgvector    │
         └─────────────────┘
```

## Composants Principaux

### 1. Backend API (FastAPI)

#### Structure des Dossiers

```
backend/
├── app/
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── health.py      # Health check et métriques
│   │   │   ├── ingestion.py   # Upload et ingestion
│   │   │   ├── search.py      # Recherche sémantique
│   │   │   └── chat.py        # Chat avec RAG
│   │   └── dependencies.py    # Dépendances FastAPI
│   ├── core/
│   │   ├── config.py          # Configuration (Pydantic Settings)
│   │   └── security.py        # Sécurité et auth
│   ├── services/
│   │   ├── llm/               # Adapters LLM
│   │   ├── vector_db/         # Adapters Vector DB
│   │   ├── ingestion/         # Traitement documents
│   │   └── rag/               # Service RAG principal
│   └── main.py                # Point d'entrée FastAPI
└── tests/                     # Tests unitaires
```

#### Endpoints Principaux

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/health` | GET | Health check |
| `/metrics` | GET | Métriques de collections |
| `/ingest/upload` | POST | Upload fichier |
| `/ingest/file` | POST | Ingestion fichier local |
| `/search/` | POST | Recherche sémantique |
| `/chat/` | POST | Chat avec RAG |
| `/chat/stream` | POST | Chat streaming |

### 2. LLM Adapter (Pattern Strategy)

Architecture permettant de basculer facilement entre différents providers LLM.

```python
┌────────────────────┐
│  BaseLLMAdapter    │  ← Interface abstraite
│  (ABC)             │
└─────────┬──────────┘
          │
    ┌─────┴─────┬─────────┬─────────────┐
    │           │         │             │
┌───▼───┐  ┌────▼───┐ ┌───▼────┐  ┌────▼────┐
│OpenAI │  │ Gemini │ │OpenRout│  │Future...│
│Adapter│  │Adapter │ │ Adapter│  │         │
└───────┘  └────────┘ └────────┘  └─────────┘
```

#### Interface Commune

- `complete(request)` → Génération de texte
- `embed(request)` → Génération d'embeddings
- `stream_complete(request)` → Streaming de texte

#### Sélection du Provider

Via variable d'environnement `LLM_PROVIDER`:
- `openai` → OpenAI GPT-4, GPT-3.5
- `gemini` → Google Gemini 1.5 Pro
- `openrouter` → Accès multi-modèles

### 3. Vector Database Adapter

Architecture similaire pour les bases de données vectorielles.

```python
┌────────────────────────┐
│  BaseVectorDBAdapter   │  ← Interface abstraite
│  (ABC)                 │
└──────────┬─────────────┘
           │
    ┌──────┴──────┬──────────┐
    │             │          │
┌───▼──────┐  ┌───▼────┐ ┌──▼─────┐
│ Chroma   │  │ FAISS  │ │Future..│
│ Adapter  │  │Adapter │ │        │
└──────────┘  └────────┘ └────────┘
```

#### Interface Commune

- `initialize()` → Initialisation
- `add_documents()` → Ajout de documents
- `search()` → Recherche de similarité
- `delete_documents()` → Suppression
- `get_stats()` → Statistiques

#### Comparaison Chroma vs FAISS

| Critère | ChromaDB | FAISS |
|---------|----------|-------|
| Persistance | Oui (disque) | Non (mémoire) |
| Scalabilité | Bonne | Excellente |
| Métadonnées | Filtrage avancé | Basique |
| Performance | Bonne | Très rapide |
| Setup | Simple | Moyen |
| Use Case | Production | Prototyping/Cache |

### 4. Service RAG

Le cœur de l'application qui orchestre la recherche et la génération.

#### Pipeline RAG

```
1. Requête Utilisateur
        ↓
2. Génération Embedding (LLM)
        ↓
3. Recherche Vector DB (Top-K)
        ↓
4. Récupération Documents
        ↓
5. Construction Contexte
        ↓
6. Prompt Engineering
        ↓
7. Génération Réponse (LLM)
        ↓
8. Post-Processing
        ↓
9. Réponse + Sources
```

#### Méthodes Principales

- `ingest_file()` → Ingestion complète (parse → chunk → embed → store)
- `search()` → Recherche sémantique pure
- `chat()` → Conversation avec RAG
- `stream_chat()` → Conversation streamée

### 5. Module d'Ingestion

#### Pipeline d'Ingestion

```
Fichier (TXT/PDF/CSV/JSON)
        ↓
1. DocumentProcessor.process_file()
   → Parse selon le format
   → Extraction métadonnées
        ↓
2. TextSplitter.split_documents()
   → Chunking sémantique
   → Préservation métadonnées
        ↓
3. LLMAdapter.embed()
   → Génération embeddings
   → Batch processing
        ↓
4. VectorDB.add_documents()
   → Upsert dans Vector DB
   → Indexation
        ↓
   Documents Indexés
```

#### Formats Supportés

- **TXT**: Texte simple
- **PDF**: Extraction par page
- **CSV**: Format biblique (book/chapter/verse) ou générique
- **JSON**: Objets avec champ content/text

#### Stratégie de Chunking

- Taille configurable (défaut: 500 chars)
- Overlap configurable (défaut: 50 chars)
- Découpage intelligent aux phrases
- Préservation du contexte

### 6. Frontend React

#### Architecture Composants

```
App.tsx
 ├── Sidebar.tsx           (Navigation)
 ├── ChatPanel.tsx         (Conversation)
 ├── SearchPanel.tsx       (Recherche)
 └── UploadPanel.tsx       (Upload)
```

#### Services

- `apiService` → Client HTTP centralisé (Axios)
- State management → React Hooks (useState, useEffect)

#### Styling

- TailwindCSS pour le design système
- Responsive design mobile-first
- Dark mode ready

### 7. Démo Streamlit

Application standalone pour démonstration rapide.

#### Fonctionnalités

- Upload de documents
- Recherche interactive
- Chat conversationnel
- Affichage statistiques
- Configuration provider

## Flux de Données

### Flux d'Ingestion

```
Utilisateur upload fichier
    → Backend reçoit fichier
    → Sauvegarde temporaire
    → DocumentProcessor parse
    → TextSplitter chunk
    → LLM génère embeddings (batch)
    → VectorDB indexe documents
    → Nettoyage fichier temporaire
    → Retour statistiques
```

### Flux de Chat

```
Utilisateur pose question
    → Backend reçoit query
    → LLM génère query embedding
    → VectorDB recherche Top-K similaires
    → Récupération documents + métadonnées
    → Construction prompt avec contexte
    → LLM génère réponse
    → Post-processing et citation sources
    → Retour réponse + sources
```

## Sécurité

### Authentification & Autorisation

- JWT tokens (prévu v0.2)
- Hash bcrypt pour mots de passe
- Validation Pydantic de toutes les entrées

### Protection des Données

- Variables d'environnement pour secrets
- Pas de logs de données sensibles
- CORS configuré
- Rate limiting (prévu v0.2)

### Validation

- Pydantic models pour validation automatique
- Limites de taille d'upload
- Filtrage des extensions de fichiers
- Sanitization des inputs

## Performance

### Optimisations

- **Batch Processing**: Embeddings générés par batch de 100
- **Caching**: Singleton pattern pour adapters
- **Async/Await**: Opérations I/O asynchrones
- **Connection Pooling**: SQLAlchemy pour PostgreSQL
- **Vector Search**: Index HNSW (ChromaDB) ou Flat (FAISS)

### Scalabilité

#### Verticale
- Augmentation ressources containers
- PostgreSQL tuning
- Vector DB en mémoire (FAISS)

#### Horizontale (v0.3)
- Load balancer devant backend
- Multiple workers FastAPI
- Redis pour cache distribué
- Vector DB distribué

## Monitoring & Observabilité

### Health Checks

- `/health` → Statut application
- `/metrics` → Métriques collections
- Docker healthchecks automatiques

### Logs

- Python logging configuré
- Niveaux: DEBUG, INFO, WARNING, ERROR
- Logs structurés (prévu)

### Métriques (Prévu)

- Prometheus metrics
- Grafana dashboards
- Alerting

## Évolution vers Production

### Phase 1: POC (Actuel - v0.1)
- ✅ Backend fonctionnel
- ✅ Frontend React
- ✅ Démo Streamlit
- ✅ Docker Compose
- ✅ Tests unitaires basiques

### Phase 2: MVP (v0.2)
- [ ] Authentification
- [ ] Historique persistant
- [ ] Rate limiting
- [ ] Monitoring complet
- [ ] Tests d'intégration
- [ ] CI/CD

### Phase 3: Production (v0.3)
- [ ] Scalabilité horizontale
- [ ] Cache distribué (Redis)
- [ ] CDN pour frontend
- [ ] Backup automatisé
- [ ] Disaster recovery
- [ ] SLA monitoring

## Technologies & Versions

### Backend
- Python 3.11+
- FastAPI 0.109+
- Pydantic 2.5+
- SQLAlchemy 2.0+
- ChromaDB 0.4+
- FAISS 1.7+

### Frontend
- Node.js 20+
- React 18
- TypeScript 5
- TailwindCSS 3
- Vite 5

### Infrastructure
- Docker 24+
- Docker Compose 2.0+
- PostgreSQL 16 + pgvector
- Nginx (production)

## Références

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [React Documentation](https://react.dev/)
