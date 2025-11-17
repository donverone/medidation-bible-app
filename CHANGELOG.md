# Changelog

Tous les changements notables de ce projet seront documentés dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/lang/fr/).

## [0.1.0] - 2024-01-17

### Ajouté

#### Backend
- Architecture FastAPI production-ready avec endpoints REST
- Adapter LLM multi-provider (Pattern Strategy)
  - Support OpenAI (GPT-4, GPT-3.5-turbo)
  - Support Google Gemini (Gemini 1.5 Pro)
  - Support OpenRouter (accès à multiples modèles)
- Intégration Vector Database
  - ChromaDB pour recherche sémantique persistante
  - FAISS pour recherche en mémoire haute performance
- Module d'ingestion de documents
  - Support TXT, PDF, CSV, JSON
  - Chunking sémantique intelligent
  - Génération automatique d'embeddings
- Service RAG (Retrieval-Augmented Generation)
  - Recherche de passages pertinents
  - Chat conversationnel avec sources citées
  - Streaming de réponses
- Endpoints API
  - `/health` - Health check et statut
  - `/metrics` - Statistiques de collections
  - `/ingest/upload` - Upload de documents
  - `/search/` - Recherche sémantique
  - `/chat/` - Chat avec RAG
- Configuration via variables d'environnement
- Tests unitaires pour composants critiques
- Documentation OpenAPI/Swagger automatique

#### Frontend React
- Interface moderne style NotebookLM
- Architecture à 3 panneaux
  - Sidebar de navigation
  - Panel de chat conversationnel
  - Panel de recherche sémantique
  - Panel d'upload de documents
- Composants React réutilisables
- Styling avec TailwindCSS
- TypeScript pour la sécurité des types
- Service API centralisé (Axios)
- Gestion d'état local avec hooks
- Affichage des sources citées
- Responsive design

#### Démo Streamlit
- Application standalone one-file
- Interface utilisateur intuitive
- 3 onglets principaux
  - Chat conversationnel
  - Recherche sémantique
  - Upload de documents
- Affichage des statistiques
- Sélection dynamique de collection
- Support tous les formats de documents
- Visualisation des résultats de recherche
- Historique de conversation

#### Infrastructure
- Docker Compose pour orchestration
  - PostgreSQL avec pgvector
  - Backend FastAPI
  - Frontend React (optionnel)
  - Streamlit (optionnel)
- Dockerfiles optimisés multi-stage
- Configuration CORS
- Health checks automatiques
- Volumes persistants pour données
- Network isolation

#### Documentation
- README complet en français
- Guide d'installation détaillé
- Guide d'utilisation avec exemples
- Documentation d'architecture
- Spécification OpenAPI
- CHANGELOG
- Exemples de requêtes cURL

#### DevOps
- Configuration pytest avec coverage
- Scripts de développement
- Variables d'environnement documentées
- .gitignore complet

### Sécurité
- Configuration des secrets via variables d'environnement
- Validation Pydantic des entrées
- CORS configuré
- Pas de données sensibles dans le code
- Health checks pour monitoring

### Technique
- Python 3.11+
- FastAPI 0.109+
- React 18
- TypeScript 5
- Docker & Docker Compose
- PostgreSQL 16 avec pgvector
- ChromaDB 0.4+
- FAISS
- Streamlit 1.30+
- TailwindCSS 3

## [À venir] - Version 0.2

### Prévu
- Authentification et autorisation
- Historique de conversations persistant
- Gestion multi-utilisateurs
- API rate limiting
- Cache Redis
- Monitoring avec Prometheus
- Logs structurés
- Tests d'intégration
- Tests end-to-end
- CI/CD avec GitHub Actions
- Déploiement automatisé

---

Pour toute question ou suggestion, n'hésitez pas à ouvrir une issue.
