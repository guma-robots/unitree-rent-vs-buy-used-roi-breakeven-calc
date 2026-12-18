"""Zero-dependency Unitree rental vs buy-new vs 48-pt pre-owned ROI breakeven calculator."""

from .roi import (
    DEFAULT_DEMO_ROI,
    RoiFinding,
    RoiReport,
    SensitivityPoint,
    evaluate_rent_vs_buy,
)

__all__ = [
    "DEFAULT_DEMO_ROI",
    "RoiFinding",
    "RoiReport",
    "SensitivityPoint",
    "evaluate_rent_vs_buy",
]
__version__ = "1.0.0"
