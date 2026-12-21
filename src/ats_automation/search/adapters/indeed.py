"""Indeed read-only browser adapter; native filtering requires observed controls."""
from .base import AdapterBase


class IndeedAdapter(AdapterBase):
    provider = "indeed"
