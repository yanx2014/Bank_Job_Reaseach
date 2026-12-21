"""LinkedIn reads require an authorized browser implementation.

Never bypass login/challenge pages or enumerate broadened result suggestions.
"""
from .base import AdapterBase


class LinkedInAdapter(AdapterBase):
    provider = "linkedin"
