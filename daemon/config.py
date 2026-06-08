from dataclasses import dataclass


@dataclass
class Config:
    interval: float
    use_cache: bool = False
    screenshot: bool = True
