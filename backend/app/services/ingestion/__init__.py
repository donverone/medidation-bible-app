"""Module d'ingestion de documents"""
from app.services.ingestion.document_processor import DocumentProcessor
from app.services.ingestion.text_splitter import TextSplitter

__all__ = ["DocumentProcessor", "TextSplitter"]
