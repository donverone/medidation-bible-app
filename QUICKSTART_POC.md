# 🚀 Guide de Démarrage Rapide - Bible Chatbot RAG POC

Ce guide vous permettra de démarrer le POC du chatbot Bible RAG en **moins de 10 minutes**.

---

## ⚡ Installation Express (5 minutes)

### Étape 1: Cloner et Installer

```bash
# Cloner le dépôt
git clone <repository-url>
cd medidation-bible-app

# Créer un environnement virtuel
python -m venv venv

# Activer l'environnement
# Linux/Mac:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# Installer les dépendances du notebook
cd notebooks
pip install -r requirements.txt
```

### Étape 2: Configuration

```bash
# À la racine du projet, créer le fichier .env
cd ..
cp .env.example .env

# Éditer .env et ajouter votre clé API
nano .env  # ou votre éditeur préféré
```

**Contenu minimal du .env**:
```bash
# Choisir OpenAI OU Gemini

# Option 1: OpenAI (Recommandé pour la qualité)
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-votre-clé-ici

# Option 2: Google Gemini (Gratuit avec limites)
# LLM_PROVIDER=gemini
# GOOGLE_API_KEY=votre-clé-ici
```

### Étape 3: Lancer le Notebook

```bash
cd notebooks
jupyter notebook bible_chatbot_rag_poc.ipynb
```

---

## 🎯 Utilisation Rapide (3 minutes)

### Dans le Notebook

1. **Exécuter les cellules d'installation** (0-3):
   - Installation des bibliothèques
   - Imports
   - Configuration

2. **Charger les données d'exemple** (cellule 4):
   ```python
   raw_documents = DocumentProcessor.load_directory(str(Config.DATA_DIR))
   ```
   > ✅ Le fichier d'exemple `sample_bible_verses.txt` est déjà inclus !

3. **Créer le système RAG** (cellules 5-8):
   - Chunking
   - Embeddings
   - Vector store
   - Chatbot

4. **Poser votre première question** (cellule 9):
   ```python
   chatbot.chat("Que dit la Bible sur l'amour de Dieu ?")
   ```

---

## 📊 Test Complet (2 minutes)

### Questions de Test Recommandées

```python
# Test 1: Amour
chatbot.chat("Comment puis-je aimer mon prochain selon la Bible ?", top_k=3)

# Test 2: Foi
chatbot.chat("Qu'est-ce que la foi selon les Écritures ?", top_k=3)

# Test 3: Prière
chatbot.chat("Comment devrais-je prier ?", top_k=3)

# Test 4: Paix
chatbot.chat("Comment avoir la paix de Dieu dans ma vie ?", top_k=3)
```

### Recherche Sémantique Pure

```python
# Chercher sans génération de réponse
results = search_engine.search("passages sur la gratitude", top_k=5)
search_engine.display_results(results)
```

---

## 🔑 Obtenir les Clés API

### OpenAI (Payant - Meilleure Qualité)

1. Aller sur [OpenAI Platform](https://platform.openai.com/)
2. Se connecter ou créer un compte
3. Aller dans **API Keys**
4. Cliquer sur **Create new secret key**
5. Copier la clé (commence par `sk-...`)

**Coût estimé**: ~$0.50 pour indexer une Bible complète, ~$0.02 par question

### Google Gemini (Gratuit - Bonnes Performances)

1. Aller sur [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Se connecter avec un compte Google
3. Cliquer sur **Get API Key**
4. Créer un nouveau projet ou utiliser un existant
5. Copier la clé API

**Limites gratuites**: 60 requêtes/minute, 1500/jour

---

## 📁 Ajouter Vos Propres Bibles

### Option 1: Fichiers TXT

Créez un fichier `.txt` avec le format suivant:

```txt
Livre: Genèse
Chapitre: 1
Verset: 1
Au commencement, Dieu créa les cieux et la terre.

Livre: Genèse
Chapitre: 1
Verset: 2
La terre était informe et vide...
```

Placez-le dans `data/bibles/ma_bible.txt`

### Option 2: PDF

Téléchargez une Bible en PDF et placez-la dans `data/bibles/`.

### Option 3: DOCX

Utilisez un document Word et placez-le dans `data/bibles/`.

### Recharger les Documents

```python
# Dans le notebook, re-exécuter:
raw_documents = DocumentProcessor.load_directory(str(Config.DATA_DIR))
chunks = splitter.split_documents(raw_documents)
vector_store = vs_manager.create_chroma_store(chunks, "bible_verses")
```

---

## ⚙️ Configurations Rapides

### Changer de Provider LLM

```python
# Dans la cellule de configuration
Config.LLM_PROVIDER = "gemini"  # ou "openai"

# Recharger
embeddings_model = get_embeddings_model()
llm = get_llm_model()
chatbot = BibleChatbot(search_engine, llm)
```

### Ajuster les Paramètres

```python
# Plus de contexte (réponses plus complètes)
chatbot.chat("Ma question ?", top_k=10)

# Réponses plus créatives
Config.TEMPERATURE = 0.9
llm = get_llm_model()

# Réponses plus précises/factuelles
Config.TEMPERATURE = 0.3
llm = get_llm_model()

# Chunks plus petits (meilleure précision)
Config.CHUNK_SIZE = 300
splitter = BibleTextSplitter(300, 30)
```

---

## 🐛 Problèmes Courants

### "No module named 'langchain'"

```bash
pip install -r requirements.txt
```

### "Invalid API key"

Vérifiez que:
1. Le fichier `.env` est à la **racine** du projet (pas dans `notebooks/`)
2. La clé API est correcte
3. Vous avez rechargé l'environnement:
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

### "No documents found"

Vérifiez que `data/bibles/sample_bible_verses.txt` existe:
```bash
ls -la ../data/bibles/
```

### Latence très élevée

- Vérifiez votre connexion Internet
- Réduisez `top_k` à 3
- Utilisez FAISS au lieu de ChromaDB (plus rapide)

### "Rate limit exceeded"

Vous avez dépassé les limites de l'API. Solutions:
- Attendez quelques minutes
- Passez à un plan payant (OpenAI)
- Utilisez Gemini (limites plus élevées gratuitement)

---

## 📊 Exemple de Session Complète

```python
# 1. Charger documents
raw_documents = DocumentProcessor.load_directory(str(Config.DATA_DIR))
print(f"📚 {len(raw_documents)} documents chargés")

# 2. Chunking
splitter = BibleTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(raw_documents)
print(f"✂️ {len(chunks)} chunks créés")

# 3. Créer vector store
embeddings_model = get_embeddings_model()
vs_manager = VectorStoreManager(embeddings_model)
vector_store = vs_manager.create_chroma_store(chunks, "bible_verses")
print(f"🗄️ Vector store créé")

# 4. Créer chatbot
llm = get_llm_model()
search_engine = SemanticSearchEngine(vector_store)
chatbot = BibleChatbot(search_engine, llm)
print(f"🤖 Chatbot prêt!")

# 5. Poser des questions
chatbot.chat("Comment puis-je grandir dans la foi ?", top_k=5)
chatbot.chat("Que dit la Bible sur la prière ?", top_k=5)
chatbot.chat("Comment aimer mon prochain ?", top_k=5)

# 6. Exporter l'historique
history = chatbot.get_history()
import json
with open('../data/conversation_history.json', 'w', encoding='utf-8') as f:
    json.dump(history, f, ensure_ascii=False, indent=2)
print(f"💾 Historique exporté!")
```

---

## 🎓 Prochaines Étapes

Une fois le POC fonctionnel:

### Niveau 1: Personnalisation
- [ ] Ajouter vos propres fichiers Bible
- [ ] Tester différents paramètres (chunk_size, top_k, temperature)
- [ ] Comparer OpenAI vs Gemini
- [ ] Exporter et analyser l'historique

### Niveau 2: Optimisation
- [ ] Ajuster les prompts système
- [ ] Implémenter le filtrage par métadonnées
- [ ] Tester FAISS vs ChromaDB
- [ ] Optimiser les performances

### Niveau 3: Production
- [ ] Utiliser le backend FastAPI complet (voir `backend/`)
- [ ] Déployer avec Docker
- [ ] Ajouter authentification
- [ ] Créer interface utilisateur (Streamlit/React)

---

## 📚 Documentation Complète

- **README Notebooks**: `notebooks/README.md`
- **Architecture POC**: `docs/POC_ARCHITECTURE.md`
- **Architecture Globale**: `docs/architecture.md`
- **README Projet**: `README.md`

---

## 🆘 Besoin d'Aide ?

### Resources

- [Documentation LangChain](https://python.langchain.com/)
- [ChromaDB Docs](https://docs.trychroma.com/)
- [OpenAI API Docs](https://platform.openai.com/docs)

### Support

- 📧 Email: support@example.com
- 💬 Discord: [Lien serveur]
- 🐛 Issues: [GitHub Issues](https://github.com/votre-repo/issues)

---

## ✅ Checklist de Démarrage

- [ ] Python 3.11+ installé
- [ ] Environnement virtuel créé et activé
- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Fichier `.env` créé avec clé API
- [ ] Jupyter lancé (`jupyter notebook`)
- [ ] Cellules d'installation exécutées
- [ ] Documents chargés (au moins `sample_bible_verses.txt`)
- [ ] Vector store créé
- [ ] Première question posée avec succès
- [ ] Réponse reçue avec citations de sources

**Si toutes les cases sont cochées, félicitations ! 🎉 Votre chatbot RAG Bible est opérationnel !**

---

**Développé avec ❤️ pour la méditation de la Parole de DIEU**

Que ce chatbot soit une bénédiction dans votre marche spirituelle ! 🙏
