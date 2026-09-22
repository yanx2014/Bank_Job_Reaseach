from __future__ import annotations

from .structured import StructuredFormAdapter


class GreenhouseAdapter(StructuredFormAdapter):
    name = "greenhouse"
    origin_markers = ("boards.greenhouse.io", "job-boards.greenhouse.io")
    text_markers = ("powered by greenhouse", "greenhouse job board")

