"""Workday discovery via an approved browser; tenant-specific endpoints are not guessed."""
from .base import AdapterBase


class WorkdayAdapter(AdapterBase):
    provider = "workday"
