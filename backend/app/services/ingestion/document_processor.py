"""
Processeur de documents pour différents formats
"""
import os
import json
import csv
from typing import List, Dict, Any
from pathlib import Path
import pandas as pd
from pypdf import PdfReader


class DocumentProcessor:
    """Processeur de documents multi-formats"""

    @staticmethod
    async def process_file(file_path: str) -> List[Dict[str, Any]]:
        """
        Process un fichier et extrait le contenu

        Args:
            file_path: Chemin du fichier

        Returns:
            List[Dict[str, Any]]: Liste de documents extraits avec métadonnées
        """
        extension = Path(file_path).suffix.lower()

        if extension == ".txt":
            return await DocumentProcessor._process_txt(file_path)
        elif extension == ".pdf":
            return await DocumentProcessor._process_pdf(file_path)
        elif extension == ".csv":
            return await DocumentProcessor._process_csv(file_path)
        elif extension == ".json":
            return await DocumentProcessor._process_json(file_path)
        else:
            raise ValueError(f"Format de fichier non supporté: {extension}")

    @staticmethod
    async def _process_txt(file_path: str) -> List[Dict[str, Any]]:
        """Process un fichier TXT"""
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        return [{
            "content": content,
            "metadata": {
                "source": os.path.basename(file_path),
                "type": "txt",
            }
        }]

    @staticmethod
    async def _process_pdf(file_path: str) -> List[Dict[str, Any]]:
        """Process un fichier PDF"""
        reader = PdfReader(file_path)
        documents = []

        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()
            if text.strip():
                documents.append({
                    "content": text,
                    "metadata": {
                        "source": os.path.basename(file_path),
                        "type": "pdf",
                        "page": page_num + 1,
                    }
                })

        return documents

    @staticmethod
    async def _process_csv(file_path: str) -> List[Dict[str, Any]]:
        """
        Process un fichier CSV
        Format attendu: colonnes 'book', 'chapter', 'verse', 'text'
        ou une colonne 'content' générique
        """
        df = pd.read_csv(file_path)
        documents = []

        # Vérifier si c'est un format biblique spécifique
        if all(col in df.columns for col in ["book", "chapter", "verse", "text"]):
            for _, row in df.iterrows():
                documents.append({
                    "content": row["text"],
                    "metadata": {
                        "source": os.path.basename(file_path),
                        "type": "csv",
                        "book": row["book"],
                        "chapter": int(row["chapter"]),
                        "verse": int(row["verse"]),
                    }
                })
        elif "content" in df.columns:
            for idx, row in df.iterrows():
                metadata = {
                    "source": os.path.basename(file_path),
                    "type": "csv",
                    "row": idx,
                }
                # Ajouter toutes les autres colonnes comme métadonnées
                for col in df.columns:
                    if col != "content":
                        metadata[col] = row[col]

                documents.append({
                    "content": row["content"],
                    "metadata": metadata
                })
        else:
            # Concaténer toutes les colonnes
            for idx, row in df.iterrows():
                content = " | ".join(str(val) for val in row.values)
                documents.append({
                    "content": content,
                    "metadata": {
                        "source": os.path.basename(file_path),
                        "type": "csv",
                        "row": idx,
                    }
                })

        return documents

    @staticmethod
    async def _process_json(file_path: str) -> List[Dict[str, Any]]:
        """
        Process un fichier JSON
        Format attendu: liste d'objets avec au moins un champ 'content' ou 'text'
        """
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        documents = []

        # Si c'est une liste
        if isinstance(data, list):
            for idx, item in enumerate(data):
                if isinstance(item, dict):
                    content = item.get("content") or item.get("text") or json.dumps(item)
                    metadata = {
                        "source": os.path.basename(file_path),
                        "type": "json",
                        "index": idx,
                    }
                    # Ajouter les autres champs comme métadonnées
                    for key, value in item.items():
                        if key not in ["content", "text"] and isinstance(value, (str, int, float, bool)):
                            metadata[key] = value

                    documents.append({
                        "content": content,
                        "metadata": metadata
                    })
                else:
                    documents.append({
                        "content": str(item),
                        "metadata": {
                            "source": os.path.basename(file_path),
                            "type": "json",
                            "index": idx,
                        }
                    })

        # Si c'est un objet unique
        elif isinstance(data, dict):
            content = data.get("content") or data.get("text") or json.dumps(data)
            metadata = {
                "source": os.path.basename(file_path),
                "type": "json",
            }
            for key, value in data.items():
                if key not in ["content", "text"] and isinstance(value, (str, int, float, bool)):
                    metadata[key] = value

            documents.append({
                "content": content,
                "metadata": metadata
            })

        return documents
