# 📖 Bible Méditation RAG

Application de méditation de la Parole de DIEU utilisant une architecture RAG (Retrieval-Augmented Generation) pour fournir des réponses contextuelles basées sur les Écritures.

## ✨ Fonctionnalités

- 🤖 **Multi-Provider LLM** : Support OpenAI, Google Gemini, et OpenRouter
- 🗄️ **Vector Databases** : Chroma et FAISS pour la recherche sémantique
- 📚 **Ingestion Multi-Format** : TXT, PDF, CSV, JSON
- 💬 **Chat Intelligent** : Conversations basées sur les passages bibliques
- 🔍 **Recherche Sémantique** : Trouvez des passages pertinents instantanément
- 🎨 **Interface Moderne** : Frontend React style NotebookLM
- 🚀 **Démo Streamlit** : Application standalone facile à démarrer
- 🐳 **Docker Ready** : Déploiement simplifié avec Docker Compose
- ✅ **Tests Unitaires** : Couverture des composants critiques
- 📊 **Monitoring** : Endpoints de santé et métriques

## 🏗️ Architecture

```
┌─────────────────┐
│   Frontend      │
│   React / UI    │
└────────┬────────┘
         │
         ↓
┌─────────────────┐      ┌──────────────┐
│   Backend API   │ ←──→ │   LLM API    │
│   FastAPI       │      │ (Multi-Prov) │
└────────┬────────┘      └──────────────┘
         │
         ↓
┌─────────────────┐      ┌──────────────┐
│   RAG Service   │ ←──→ │  Vector DB   │
│                 │      │ Chroma/FAISS │
└────────┬────────┘      └──────────────┘
         │
         ↓
┌─────────────────┐
│   PostgreSQL    │
│   + pgvector    │
└─────────────────┘
```

## 🚀 Démarrage Rapide

### Prérequis

- Docker & Docker Compose
- Python 3.11+
- Node.js 20+ (pour le frontend)
- Clé API pour au moins un provider LLM (OpenAI, Gemini, ou OpenRouter)

### Installation avec Docker (Recommandé)

1. **Cloner le dépôt**

```bash
git clone <repository-url>
cd medidation-bible-app
```

2. **Configurer les variables d'environnement**

```bash
cp .env.example .env
# Éditer .env et ajouter vos clés API
```

3. **Démarrer les services**

```bash
docker-compose up -d
```

4. **Accéder aux applications**

- Backend API: http://localhost:8000
- Documentation API: http://localhost:8000/docs
- Frontend React: http://localhost:3000
- Démo Streamlit: http://localhost:8501

### Installation Locale (Développement)

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configurer l'environnement
cp ../.env.example .env
# Éditer .env

# Démarrer le serveur
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

#### Streamlit

```bash
# À la racine du projet
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 📖 Guide d'Utilisation

### 1. Ingestion de Documents

**Via l'API:**

```bash
curl -X POST "http://localhost:8000/ingest/upload?collection_name=bible_verses" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@ma_bible.txt"
```

**Via Streamlit:**

1. Aller dans l'onglet "Upload"
2. Choisir un fichier (TXT, PDF, CSV, JSON)
3. Cliquer sur "Ingérer le document"

### 2. Recherche Sémantique

**Via l'API:**

```bash
curl -X POST "http://localhost:8000/search/" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "passages sur l'\''amour de Dieu",
    "top_k": 5,
    "collection_name": "bible_verses"
  }'
```

**Via le Frontend:**

1. Aller dans l'onglet "Recherche"
2. Entrer votre requête
3. Ajuster le nombre de résultats
4. Cliquer sur "Rechercher"

### 3. Chat avec RAG

**Via l'API:**

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Comment puis-je grandir dans la foi?",
    "collection_name": "bible_verses"
  }'
```

**Via le Frontend:**

1. Aller dans l'onglet "Chat"
2. Poser votre question
3. Recevoir une réponse basée sur les Écritures avec sources citées

## 🔧 Configuration

### Providers LLM

#### OpenAI

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

#### Google Gemini

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-1.5-pro
GEMINI_EMBEDDING_MODEL=models/text-embedding-004
```

#### OpenRouter

```env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=openai/gpt-4-turbo
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```

### Vector Databases

#### Chroma (Par défaut)

```env
VECTOR_DB_TYPE=chroma
CHROMA_PERSIST_DIR=./chroma_db
```

#### FAISS

```env
VECTOR_DB_TYPE=faiss
FAISS_INDEX_PATH=./faiss_index
```

## 🧪 Tests

```bash
cd backend
pytest
pytest --cov=app --cov-report=html
```

## 📚 Documentation

- [Architecture Détaillée](docs/architecture.md)
- [Spécification API](docs/api-spec.yaml)
- [Guide de Contribution](CONTRIBUTING.md)
- [CHANGELOG](CHANGELOG.md)

## 🛠️ Stack Technique

### Backend
- **FastAPI** - Framework web moderne et rapide
- **Pydantic** - Validation de données
- **SQLAlchemy** - ORM pour PostgreSQL
- **ChromaDB / FAISS** - Bases de données vectorielles
- **OpenAI / Gemini / OpenRouter** - Providers LLM

### Frontend
- **React 18** - Bibliothèque UI
- **TypeScript** - Typage statique
- **TailwindCSS** - Framework CSS
- **Vite** - Build tool
- **Axios** - Client HTTP

### Démo
- **Streamlit** - Framework pour applications ML

### Infrastructure
- **Docker & Docker Compose** - Containerisation
- **PostgreSQL + pgvector** - Base de données
- **Nginx** - Serveur web (production)

## 📈 Roadmap

### V0.2 (À venir)
- [ ] Authentification utilisateur
- [ ] Historique de conversations persistant
- [ ] Support multi-langues
- [ ] Export de conversations en PDF
- [ ] Notifications et rappels de méditation

### V0.3 (Futur)
- [ ] Application mobile (React Native)
- [ ] Plans de lecture guidés
- [ ] Partage de méditations
- [ ] API publique pour développeurs

## 🤝 Contribution

Les contributions sont les bienvenues ! Consultez [CONTRIBUTING.md](CONTRIBUTING.md) pour les guidelines.

## 📄 Licence

Ce projet est sous licence MIT. Voir [LICENSE](LICENSE) pour plus de détails.

## 🙏 Remerciements

- Communauté open-source pour les outils et bibliothèques
- Tous les contributeurs de ce projet
- Sources de données bibliques libres de droits

## 📞 Support

- 📧 Email: support@example.com
- 💬 Discord: [Lien serveur]
- 🐛 Issues: [GitHub Issues](https://github.com/votre-repo/issues)

## ⚠️ Note Importante

Cette application est un outil d'aide à la méditation. Les réponses générées par l'IA doivent être vérifiées avec des sources bibliques fiables et des enseignants qualifiés.

---

Développé avec ❤️ pour la méditation de la Parole de DIEU
