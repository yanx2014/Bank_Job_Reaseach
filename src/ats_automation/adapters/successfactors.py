from __future__ import annotations

from .structured import StructuredFormAdapter


class SuccessFactorsAdapter(StructuredFormAdapter):
    name = "successfactors"
    origin_markers = ("successfactors.com", "successfactors.eu")
    text_markers = ("sap successfactors", "powered by successfactors")

