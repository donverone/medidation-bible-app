"""Adapters pour les bases de données vectorielles"""
from app.services.vector_db.factory import get_vector_db_adapter

__all__ = ["get_vector_db_adapter"]
