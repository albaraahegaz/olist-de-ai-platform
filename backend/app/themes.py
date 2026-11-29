"""Keyword themes for Olist review comments (Portuguese + English)."""

from __future__ import annotations

import unicodedata

THEME_LABELS = {
    "delivery": "Delivery",
    "packaging": "Packaging",
    "product": "Product quality",
    "price": "Price",
    "support": "Support / seller",
    "other": "Other",
}

# Stems/phrases after accent folding. "produto" is omitted — it matches almost every comment.
_THEME_TERMS: dict[str, tuple[str, ...]] = {
    "delivery": (
        "entrega",
        "atras",
        "chegou",
        "prazo",
        "correio",
        "demora",
        "frete",
        "transportadora",
        "shipping",
        "delay",
        "delayed",
        "arrived",
        "delivery",
        "courier",
    ),
    "packaging": (
        "embalagem",
        "caixa",
        "lacre",
        "rasgad",
        "amassad",
        "pacote aberto",
        "packing",
        "package",
        "torn box",
        "damaged box",
    ),
    "product": (
        "qualidade",
        "defeito",
        "quebrado",
        "quebrada",
        "nao funciona",
        "nao ligou",
        "danificado",
        "danificada",
        "quality",
        "defect",
        "broken",
        "does not work",
    ),
    "price": (
        "preco",
        "caro",
        "cara",
        "barato",
        "barata",
        "desconto",
        "expensive",
        "cheap",
        "overpriced",
        "price",
    ),
    "support": (
        "atendimento",
        "suporte",
        "vendedor",
        "atendente",
        "reclamei",
        "customer service",
        "seller",
        "support",
    ),
}


def fold(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.lower())
    return "".join(char for char in normalized if not unicodedata.combining(char))


def extract_themes(comment: str) -> list[tuple[str, str]]:
    """Return (theme, matched_term) pairs. Unmatched comments are tagged other."""
    haystack = fold(comment or "")
    if len(haystack.strip()) < 8:
        return []
    hits: list[tuple[str, str]] = []
    seen: set[str] = set()
    for theme, terms in _THEME_TERMS.items():
        for term in terms:
            if term in haystack:
                hits.append((theme, term))
                seen.add(theme)
                break
    if not hits:
        return [("other", "")]
    return hits
