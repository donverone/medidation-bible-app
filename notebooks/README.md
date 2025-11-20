# 📖 Bible Chatbot RAG - Proof of Concept

## 🎯 Vue d'Ensemble

Ce répertoire contient un **Proof of Concept (POC) complet** d'un chatbot basé sur l'architecture **RAG (Retrieval-Augmented Generation)** pour l'étude interactive de la Bible.

### 🌟 Fonctionnalités

- ✅ **Ingestion Multi-Format**: Support PDF, DOC, DOCX, TXT
- ✅ **Vectorisation Intelligente**: Embeddings sémantiques avec OpenAI ou Google Gemini
- ✅ **Recherche Sémantique**: Trouvez les passages bibliques pertinents instantanément
- ✅ **Chatbot Conversationnel**: Posez des questions et recevez des réponses avec citations
- ✅ **Multi-LLM**: Support OpenAI GPT-4, Google Gemini, et OpenRouter
- ✅ **Évaluation**: Métriques de performance et qualité
- ✅ **Documentation**: Notebook didactique avec explications détaillées

---

## 📋 Table des Matières

1. [Installation](#installation)
2. [Configuration](#configuration)
3. [Structure du Projet](#structure-du-projet)
4. [Guide d'Utilisation](#guide-dutilisation)
5. [Architecture](#architecture)
6. [Exemples](#exemples)
7. [FAQ](#faq)
8. [Ressources](#ressources)

---

## 🚀 Installation

### Prérequis

- **Python 3.11+**
- **Jupyter Notebook** ou **JupyterLab**
- **Clé API** pour au moins un provider LLM:
  - [OpenAI API Key](https://platform.openai.com/api-keys)
  - [Google AI Studio API Key](https://makersuite.google.com/app/apikey)

### Installation Rapide

```bash
# 1. Cloner le dépôt
git clone <repository-url>
cd medidation-bible-app/notebooks

# 2. Créer un environnement virtuel
python -m venv venv

# Sur Linux/Mac
source venv/bin/activate

# Sur Windows
venv\Scripts\activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer Jupyter
jupyter notebook
```

### Installation Détaillée

Si vous préférez installer manuellement :

```bash
pip install langchain langchain-community langchain-openai langchain-google-genai
pip install chromadb faiss-cpu
pip install pypdf2 python-docx docx2txt
pip install openai google-generativeai
pip install python-dotenv tqdm pandas numpy
pip install jupyter ipywidgets
```

---

## ⚙️ Configuration

### 1. Créer le Fichier `.env`

À la **racine du projet** (pas dans `notebooks/`), créez un fichier `.env` :

```bash
# .env
# Provider LLM (choisir: 'openai' ou 'gemini')
LLM_PROVIDER=openai

# OpenAI Configuration
OPENAI_API_KEY=sk-votre-clé-openai-ici
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# Google Gemini Configuration
GOOGLE_API_KEY=votre-clé-google-ici
GEMINI_MODEL=gemini-1.5-pro
GEMINI_EMBEDDING_MODEL=models/text-embedding-004

# Vector Database (choisir: 'chroma' ou 'faiss')
VECTOR_DB_TYPE=chroma

# Paramètres de chunking
CHUNK_SIZE=500
CHUNK_OVERLAP=50

# Paramètres de recherche
TOP_K=5
```

### 2. Préparer les Données

Placez vos fichiers Bible dans le répertoire `data/bibles/` :

```bash
medidation-bible-app/
├── data/
│   └── bibles/
│       ├── bible_louis_segond.pdf
│       ├── bible_niv.pdf
│       ├── bible_kjv.txt
│       └── ...
```

**Formats supportés**:
- `.pdf` - Fichiers PDF
- `.doc`, `.docx` - Documents Word
- `.txt` - Fichiers texte

---

## 📁 Structure du Projet

```
notebooks/
├── README.md                          # Ce fichier
├── requirements.txt                   # Dépendances Python
├── bible_chatbot_rag_poc.ipynb       # Notebook principal
└── examples/                          # (à venir) Notebooks d'exemples

data/
├── bibles/                            # Vos fichiers Bible
├── chroma_db/                         # Base vectorielle ChromaDB
├── faiss_index/                       # Base vectorielle FAISS
└── conversation_history.json          # Historique exporté

docs/
├── POC_ARCHITECTURE.md                # Architecture détaillée
└── architecture.md                    # Architecture globale
```

---

## 📚 Guide d'Utilisation

### Démarrage Rapide

1. **Ouvrir le notebook** :
   ```bash
   jupyter notebook bible_chatbot_rag_poc.ipynb
   ```

2. **Exécuter les cellules dans l'ordre** :
   - ✅ Installation des bibliothèques
   - ✅ Configuration
   - ✅ Chargement des documents
   - ✅ Chunking et vectorisation
   - ✅ Création du chatbot
   - ✅ Tests et exemples

3. **Poser vos questions** :
   ```python
   chatbot.chat("Comment puis-je aimer mon prochain selon la Bible ?")
   ```

### Workflow Complet

#### Étape 1: Chargement des Documents

```python
# Charger tous les documents du répertoire
raw_documents = DocumentProcessor.load_directory(str(Config.DATA_DIR))
print(f"✅ {len(raw_documents)} documents chargés")
```

#### Étape 2: Chunking

```python
# Découper en chunks
splitter = BibleTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(raw_documents)
print(f"✅ {len(chunks)} chunks créés")
```

#### Étape 3: Vectorisation et Indexation

```python
# Créer le vector store
embeddings_model = get_embeddings_model()
vs_manager = VectorStoreManager(embeddings_model)
vector_store = vs_manager.create_chroma_store(
    documents=chunks,
    collection_name="bible_verses"
)
print(f"✅ Vector store créé")
```

#### Étape 4: Recherche Sémantique

```python
# Rechercher des passages
search_engine = SemanticSearchEngine(vector_store)
results = search_engine.search("Que dit la Bible sur l'amour ?", top_k=5)
search_engine.display_results(results)
```

#### Étape 5: Chatbot RAG

```python
# Créer le chatbot
llm = get_llm_model()
chatbot = BibleChatbot(search_engine, llm)

# Poser une question
response = chatbot.chat(
    "Comment puis-je grandir dans la foi selon les Écritures ?",
    top_k=5
)
```

---

## 🏗️ Architecture

### Vue d'Ensemble

Le système est basé sur l'architecture **RAG (Retrieval-Augmented Generation)** :

```
Question → Recherche Vectorielle → Contexte → LLM → Réponse + Sources
```

### Composants Principaux

| Composant | Rôle | Technologie |
|-----------|------|-------------|
| **DocumentProcessor** | Chargement multi-format | PyPDF2, python-docx |
| **BibleTextSplitter** | Chunking intelligent | LangChain TextSplitter |
| **Embeddings** | Vectorisation | OpenAI / Gemini |
| **VectorStore** | Stockage vectoriel | ChromaDB / FAISS |
| **SemanticSearchEngine** | Recherche sémantique | Similarité cosinus |
| **BibleChatbot** | Orchestration RAG | LangChain |
| **LLM** | Génération de réponses | GPT-4 / Gemini |

### Pipeline RAG Détaillé

```
┌─────────────────────┐
│  User Question      │
└──────────┬──────────┘
           │
           ↓
┌──────────────────────┐
│ 1. Query Embedding   │  ← Convertir question en vecteur
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│ 2. Vector Search     │  ← Chercher Top-K passages similaires
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│ 3. Context Building  │  ← Assembler les passages
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│ 4. Prompt Engineering│  ← Construire prompt avec contexte
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│ 5. LLM Generation    │  ← Générer réponse avec GPT-4/Gemini
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│ 6. Response + Sources│  ← Retourner avec citations
└──────────────────────┘
```

**Documentation complète** : Voir [`docs/POC_ARCHITECTURE.md`](../docs/POC_ARCHITECTURE.md)

---

## 💡 Exemples

### Exemple 1: Question sur l'Amour

```python
response = chatbot.chat(
    "Comment puis-je aimer mon prochain selon la Bible ?",
    top_k=5
)
```

**Sortie** :
```
💬 CHATBOT BIBLE RAG
================================================================================

❓ Question:
   Comment puis-je aimer mon prochain selon la Bible ?

✨ Réponse:

D'après les Écritures, aimer son prochain est un commandement fondamental.
[Source 1] nous dit : "Tu aimeras ton prochain comme toi-même". Cela implique
plusieurs aspects pratiques :

1. **Compassion Active** : [Source 2] nous montre que l'amour n'est pas qu'un
   sentiment, mais une action concrète...

📚 Sources citées (5):
   [Source 1] - Très pertinent (score: 0.2341)
   Fichier: bible_louis_segond.pdf
   ...
```

### Exemple 2: Recherche Sémantique Pure

```python
# Rechercher sans génération
results = search_engine.search(
    "passages sur la prière",
    top_k=3
)

for result in results:
    print(f"Score: {result['score']:.4f}")
    print(f"Contenu: {result['content'][:200]}...")
```

### Exemple 3: Comparaison de Versions

```python
# Trouver le même verset dans différentes versions
query = "Au commencement Dieu créa les cieux et la terre"
results = search_engine.search(query, top_k=10)

# Grouper par version
versions = {}
for r in results:
    version = r['metadata']['file_name']
    if version not in versions:
        versions[version] = []
    versions[version].append(r)

for version, passages in versions.items():
    print(f"📖 {version}: {len(passages)} résultats")
```

### Exemple 4: Session de Méditation

```python
meditation_questions = [
    "Comment avoir la paix de Dieu ?",
    "Que dit la Bible sur la gratitude ?",
    "Comment développer une relation avec Dieu ?"
]

for question in meditation_questions:
    chatbot.chat(question, top_k=3)
    print("\n" + "="*80 + "\n")
```

---

## 🔧 Personnalisation

### Ajuster les Paramètres de Chunking

```python
# Chunks plus petits pour plus de précision
splitter = BibleTextSplitter(
    chunk_size=300,     # Plus petit
    chunk_overlap=30    # Moins d'overlap
)

# Chunks plus grands pour plus de contexte
splitter = BibleTextSplitter(
    chunk_size=800,     # Plus grand
    chunk_overlap=100   # Plus d'overlap
)
```

### Changer le Provider LLM

```python
# Dans la cellule de configuration
Config.LLM_PROVIDER = "gemini"  # ou "openai"

# Recharger les modèles
embeddings_model = get_embeddings_model()
llm = get_llm_model()
```

### Ajuster la Température du LLM

```python
# Plus créatif (0.8-1.0)
Config.TEMPERATURE = 0.9

# Plus précis/factuel (0.3-0.5)
Config.TEMPERATURE = 0.4

# Recharger le LLM
llm = get_llm_model()
```

### Filtrer par Métadonnées

```python
# Rechercher uniquement dans certains livres
results = search_engine.search(
    query="amour",
    top_k=5,
    filter_metadata={"book": "1 Corinthiens"}
)
```

---

## ❓ FAQ

### Q: Quels formats de Bible sont supportés ?

**R**: PDF, DOC, DOCX, et TXT. Le système extrait automatiquement le texte de chaque format.

### Q: Combien de temps prend l'ingestion d'une Bible complète ?

**R**: Environ 10-15 minutes avec OpenAI (dépend de la taille et du nombre de versions). Le goulot d'étranglement est la génération des embeddings.

### Q: Puis-je utiliser le POC sans clé API ?

**R**: Non, vous avez besoin d'au moins une clé API (OpenAI ou Google) pour les embeddings et la génération. Google Gemini offre un tier gratuit généreux.

### Q: ChromaDB ou FAISS, lequel choisir ?

**R**:
- **ChromaDB**: Recommandé. Persistance automatique, filtrage métadonnées avancé.
- **FAISS**: Plus rapide mais pas de persistance native. Bon pour le prototypage.

### Q: Comment améliorer la qualité des réponses ?

**R**:
1. Augmenter `top_k` (plus de contexte)
2. Ajuster `chunk_size` (chunks plus petits = plus précis)
3. Utiliser GPT-4 au lieu de GPT-3.5
4. Affiner le prompt système
5. Ajouter des métadonnées structurées (livre, chapitre, verset)

### Q: Le système peut-il gérer plusieurs langues ?

**R**: Oui ! Chargez simplement des Bibles dans différentes langues. Les embeddings modernes sont multilingues.

### Q: Comment exporter l'historique des conversations ?

**R**:
```python
history = chatbot.get_history()
import json
with open('history.json', 'w') as f:
    json.dump(history, f, ensure_ascii=False, indent=2)
```

### Q: Puis-je déployer ce POC en production ?

**R**: Le POC est conçu pour l'apprentissage et le prototypage. Pour la production, considérez :
- Authentification utilisateur
- Rate limiting
- Cache des embeddings
- Base de données pour l'historique
- Monitoring et logging
- API REST (voir le backend FastAPI du projet principal)

---

## 📊 Performances Attendues

### Métriques Typiques

| Métrique | Valeur | Notes |
|----------|--------|-------|
| **Latence totale** | ~2-3s | Query → Response |
| **Précision@5** | 85% | Top-5 résultats pertinents |
| **Throughput** | ~25 req/min | Dépend des limites API |
| **Ingestion** | ~600 doc/min | Avec batch processing |

### Facteurs de Performance

**Vitesse**:
- ✅ FAISS > ChromaDB pour la recherche
- ✅ Gemini embeddings gratuit mais parfois plus lent
- ✅ Cache des embeddings améliore drastiquement

**Qualité**:
- ✅ GPT-4 > GPT-3.5 pour les réponses
- ✅ text-embedding-3-large > text-embedding-3-small
- ✅ Chunks plus petits = meilleure précision

**Coût**:
- 💰 OpenAI: ~$0.50 pour indexer une Bible complète
- 💰 Gemini: Gratuit jusqu'à 1500 req/jour
- 💰 GPT-4: ~$0.02 par requête chatbot

---

## 🛠️ Troubleshooting

### Erreur: "ModuleNotFoundError: No module named 'langchain'"

**Solution**:
```bash
pip install -r requirements.txt
```

### Erreur: "AuthenticationError: Invalid API key"

**Solution**:
1. Vérifiez que le fichier `.env` est à la racine du projet
2. Vérifiez que la clé API est valide
3. Rechargez l'environnement :
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

### Erreur: "No documents found in directory"

**Solution**:
1. Vérifiez que les fichiers sont dans `data/bibles/`
2. Vérifiez les extensions de fichiers (.pdf, .docx, .txt)
3. Vérifiez les permissions de lecture

### Latence très élevée (>10s)

**Causes possibles**:
- Rate limiting API
- Connexion Internet lente
- `top_k` trop élevé (>10)
- Documents non optimisés

**Solutions**:
- Réduire `top_k`
- Utiliser FAISS au lieu de ChromaDB
- Activer le cache des embeddings

### Réponses de faible qualité

**Solutions**:
1. Augmenter `top_k` (plus de contexte)
2. Ajuster le prompt système
3. Vérifier la qualité des documents sources
4. Utiliser GPT-4 au lieu de GPT-3.5
5. Affiner les paramètres de chunking

---

## 📚 Ressources

### Documentation

- [Documentation LangChain](https://python.langchain.com/)
- [ChromaDB Docs](https://docs.trychroma.com/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [Google Gemini Docs](https://ai.google.dev/docs)
- [Architecture POC Détaillée](../docs/POC_ARCHITECTURE.md)

### Tutoriels

- [RAG from Scratch](https://www.pinecone.io/learn/retrieval-augmented-generation/)
- [LangChain RAG Tutorial](https://python.langchain.com/docs/use_cases/question_answering/)
- [Vector Databases Explained](https://www.pinecone.io/learn/vector-database/)

### Papers

- [RAG Paper (Lewis et al., 2020)](https://arxiv.org/abs/2005.11401)
- [Dense Passage Retrieval](https://arxiv.org/abs/2004.04906)
- [HNSW Algorithm](https://arxiv.org/abs/1603.09320)

### Communauté

- [LangChain Discord](https://discord.gg/langchain)
- [ChromaDB Discord](https://discord.gg/chroma)
- [r/LangChain Reddit](https://www.reddit.com/r/LangChain/)

---

## 🤝 Contribution

Ce POC fait partie du projet **Bible Méditation RAG**. Pour contribuer :

1. Fork le dépôt
2. Créez une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit vos changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

Voir [`CONTRIBUTING.md`](../CONTRIBUTING.md) pour plus de détails.

---

## 📄 Licence

Ce projet est sous licence MIT. Voir [`LICENSE`](../LICENSE) pour plus de détails.

---

## 🙏 Avertissement Spirituel

Ce système est un **outil d'aide** à la méditation biblique. Les réponses générées par l'IA doivent toujours être vérifiées avec :

- ✝️ La lecture directe des Écritures
- 👨‍🏫 L'accompagnement d'enseignants qualifiés
- 🙏 La prière et la méditation personnelle
- 💡 Le discernement spirituel

**"Toute Écriture est inspirée de Dieu, et utile pour enseigner, pour convaincre, pour corriger, pour instruire dans la justice" - 2 Timothée 3:16**

---

## 📞 Support

- 📧 Email: support@example.com
- 💬 Discord: [Lien serveur]
- 🐛 Issues: [GitHub Issues](https://github.com/votre-repo/issues)

---

**Développé avec ❤️ pour la méditation de la Parole de DIEU**

Que ce chatbot RAG soit une bénédiction dans votre marche spirituelle ! 🙏
