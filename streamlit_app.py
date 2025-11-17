"""
Application de démonstration Streamlit pour Bible Méditation RAG

Cette démo permet de :
- Uploader des documents bibliques
- Effectuer des recherches sémantiques
- Poser des questions et obtenir des réponses basées sur les Écritures
"""
import os
import sys
import asyncio
from pathlib import Path
import streamlit as st

# Ajouter le backend au path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.core.config import settings
from app.services.llm.factory import get_current_llm_adapter
from app.services.llm.base import Message
from app.services.rag.rag_service import RAGService


# Configuration de la page
st.set_page_config(
    page_title="Bible Méditation RAG",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styles CSS personnalisés
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .source-box {
        background-color: #f0f2f6;
        border-left: 5px solid #1f77b4;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .user-message {
        background-color: #e3f2fd;
    }
    .assistant-message {
        background-color: #f5f5f5;
    }
</style>
""", unsafe_allow_html=True)


# Initialisation de l'état de session
if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag_service" not in st.session_state:
    st.session_state.rag_service = RAGService()

if "collection_name" not in st.session_state:
    st.session_state.collection_name = "bible_verses"


def main():
    """Fonction principale de l'application"""

    # En-tête
    st.markdown('<h1 class="main-header">📖 Bible Méditation RAG</h1>', unsafe_allow_html=True)
    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")

        # Provider LLM
        st.subheader("🤖 LLM Provider")
        st.info(f"Provider actuel: **{settings.LLM_PROVIDER.upper()}**")
        st.caption(f"Modèle: {getattr(settings, f'{settings.LLM_PROVIDER.upper()}_MODEL', 'N/A')}")

        # Vector DB
        st.subheader("🗄️ Vector Database")
        st.info(f"Type: **{settings.VECTOR_DB_TYPE.upper()}**")

        # Collection
        st.subheader("📚 Collection")
        st.session_state.collection_name = st.text_input(
            "Nom de la collection",
            value=st.session_state.collection_name
        )

        # Statistiques
        if st.button("📊 Afficher les statistiques"):
            with st.spinner("Chargement des statistiques..."):
                try:
                    stats = asyncio.run(
                        st.session_state.rag_service.get_collection_stats(
                            st.session_state.collection_name
                        )
                    )
                    st.json(stats)
                except Exception as e:
                    st.error(f"Erreur: {e}")

        st.markdown("---")

        # Réinitialiser la conversation
        if st.button("🗑️ Nouvelle conversation"):
            st.session_state.messages = []
            st.rerun()

    # Onglets principaux
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "🔍 Recherche", "📤 Upload"])

    # TAB 1: Chat
    with tab1:
        st.header("💬 Conversation avec les Écritures")

        # Afficher l'historique
        for message in st.session_state.messages:
            role = message["role"]
            content = message["content"]

            if role == "user":
                st.markdown(f'<div class="chat-message user-message">👤 **Vous:** {content}</div>',
                           unsafe_allow_html=True)
            elif role == "assistant":
                st.markdown(f'<div class="chat-message assistant-message">🤖 **Assistant:** {content}</div>',
                           unsafe_allow_html=True)

                # Afficher les sources si disponibles
                if "sources" in message:
                    with st.expander("📚 Sources citées"):
                        for source in message["sources"]:
                            st.markdown(f"""
                            <div class="source-box">
                                <strong>[Source {source['index']}]</strong> (Score: {source['score']:.3f})<br>
                                {source['content']}<br>
                                <em>Métadonnées: {source['metadata']}</em>
                            </div>
                            """, unsafe_allow_html=True)

        # Input utilisateur
        user_input = st.chat_input("Posez votre question sur les Écritures...")

        if user_input:
            # Ajouter le message utilisateur
            st.session_state.messages.append({"role": "user", "content": user_input})

            # Afficher le message utilisateur immédiatement
            st.markdown(f'<div class="chat-message user-message">👤 **Vous:** {user_input}</div>',
                       unsafe_allow_html=True)

            # Générer la réponse
            with st.spinner("🤔 Réflexion en cours..."):
                try:
                    # Convertir l'historique
                    conversation_history = [
                        Message(role=msg["role"], content=msg["content"])
                        for msg in st.session_state.messages[:-1]  # Exclure le dernier message (déjà dans query)
                    ]

                    # Appeler le service RAG
                    response = asyncio.run(
                        st.session_state.rag_service.chat(
                            query=user_input,
                            collection_name=st.session_state.collection_name,
                            conversation_history=conversation_history if conversation_history else None
                        )
                    )

                    # Ajouter la réponse
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response["answer"],
                        "sources": response["sources"]
                    })

                    st.rerun()

                except Exception as e:
                    st.error(f"❌ Erreur: {e}")

    # TAB 2: Recherche
    with tab2:
        st.header("🔍 Recherche Sémantique")

        query = st.text_input("Entrez votre recherche:", placeholder="Ex: passages sur l'amour de Dieu")

        col1, col2 = st.columns([3, 1])
        with col1:
            top_k = st.slider("Nombre de résultats", min_value=1, max_value=20, value=5)
        with col2:
            search_button = st.button("🔍 Rechercher", use_container_width=True)

        if search_button and query:
            with st.spinner("🔍 Recherche en cours..."):
                try:
                    results = asyncio.run(
                        st.session_state.rag_service.search(
                            query=query,
                            top_k=top_k,
                            collection_name=st.session_state.collection_name
                        )
                    )

                    st.success(f"✅ {len(results)} résultats trouvés")

                    for idx, result in enumerate(results, 1):
                        with st.expander(f"📄 Résultat {idx} (Score: {result.score:.3f})"):
                            st.markdown(f"**Contenu:**\n\n{result.document.content}")
                            st.markdown("**Métadonnées:**")
                            st.json(result.document.metadata)

                except Exception as e:
                    st.error(f"❌ Erreur: {e}")

    # TAB 3: Upload
    with tab3:
        st.header("📤 Upload de Documents")

        st.info(f"Formats acceptés: {', '.join(settings.ALLOWED_EXTENSIONS)}")

        uploaded_file = st.file_uploader(
            "Choisissez un fichier",
            type=settings.ALLOWED_EXTENSIONS
        )

        collection_upload = st.text_input(
            "Collection de destination",
            value=st.session_state.collection_name
        )

        if uploaded_file and st.button("📤 Ingérer le document"):
            with st.spinner("📥 Ingestion en cours..."):
                try:
                    # Sauvegarder temporairement le fichier
                    temp_dir = Path("./temp_uploads")
                    temp_dir.mkdir(exist_ok=True)

                    temp_file_path = temp_dir / uploaded_file.name
                    with open(temp_file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    # Ingérer le fichier
                    result = asyncio.run(
                        st.session_state.rag_service.ingest_file(
                            file_path=str(temp_file_path),
                            collection_name=collection_upload
                        )
                    )

                    # Nettoyer
                    temp_file_path.unlink()

                    # Afficher les résultats
                    st.success("✅ Ingestion réussie!")
                    st.json(result)

                except Exception as e:
                    st.error(f"❌ Erreur lors de l'ingestion: {e}")

        # Section d'aide
        with st.expander("ℹ️ Formats de fichiers supportés"):
            st.markdown("""
            ### Formats supportés:

            **TXT**: Fichiers texte simples
            - Un seul document contenant le texte intégral

            **PDF**: Documents PDF
            - Extraction par page
            - Chaque page devient un document séparé

            **CSV**: Fichiers CSV
            - Format biblique: colonnes `book`, `chapter`, `verse`, `text`
            - Format générique: colonne `content` + métadonnées

            **JSON**: Fichiers JSON
            - Liste d'objets avec champ `content` ou `text`
            - Objets uniques avec métadonnées
            """)


if __name__ == "__main__":
    main()
