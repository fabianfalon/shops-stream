"""Excepciones de la capa de aplicación (políticas de acceso, etc.)."""


class OrderAccessDenied(Exception):
    """El actor no tiene permiso para acceder o modificar esta orden."""
