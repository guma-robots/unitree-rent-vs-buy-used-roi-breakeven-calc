"""Pure-Python Unitree rental vs buy-new vs 48-pt pre-owned ROI breakeven calculator."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any, Dict, List, Optional


PLATFORMS = {"g1", "r1", "go2_edu", "b2_ip67", "b2_w", "b2_ex", "h1_2", "h2", "h2_x"}
NO_STAGE_DANCE_PLATFORMS = {"h1_2", "h2", "h2_x"}
HAZARDOUS_ZONES = {"zone_1", "zone_2", "zone_21", "zone_22", "atex_ex"}
SAFE_ZONES = {"general_indoor", "general_outdoor", "non_hazardous"}

DEFAULT_DEMO_ROI: Dict[str, Any] = {
    "scenario_id": "g1_event_agency_3yr_roi_demo",
    "platform": "g1",
    "fleet_qty": 2,
    "intended_use": "stage_choreography",
    "zone_class": "general_indoor",
    "horizon_years": 3,
    "annual_active_days_per_unit": 45,
    "sensitivity_days_list": [15, 30, 45, 75, 120],
    "pricing_mode": "custom_quote_only",
    "rental_day_rate_usd": None,
    "new_capex_per_unit_usd": None,
    "preowned_48pt_capex_per_unit_usd": None,
    "annual_maint_new_per_unit_usd": 0.0,
    "annual_maint_used_per_unit_usd": 0.0,
    "salvage_pct_new": 35.0,
    "salvage_pct_used": 25.0,
    "preowned_48pt_inspected": True,
}


@dataclass(frozen=True)
class SensitivityPoint:
    """3-way total net cost at a specific annual deployment-days utilization rate."""

    annual_days_per_unit: int
    rental_net_cost_usd: Optional[float]
    buy_new_net_cost_usd: Optional[float]
    buy_preowned_48pt_net_cost_usd: Optional[float]
    lowest_cost_option: str


@dataclass(frozen=True)
class RoiFinding:
    """Single deterministic compliance, 48-pt inspection, or pricing finding."""

    code: str
    severity: str
    message: str
    remediation: str


@dataclass(frozen=True)
class RoiReport:
    """Structured rent vs buy-new vs 48-pt pre-owned ROI breakeven report."""

    scenario_id: str
    platform: str
    fleet_qty: int
    horizon_years: int
    annual_active_days_per_unit: int
    status: str
    pricing_mode: str
    recommended_option: str
    breakeven_days_per_year_new_vs_rent: Optional[float]
    breakeven_days_per_year_preowned_vs_rent: Optional[float]
    preowned_capex_savings_pct: Optional[float]
    sensitivity: List[SensitivityPoint]
    findings: List[RoiFinding]

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["sensitivity"] = [asdict(item) for item in self.sensitivity]
        payload["findings"] = [asdict(item) for item in self.findings]
        return payload


def _finite_num(value: Any, name: str, allow_zero: bool = True) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be finite (got {value!r})")
    if allow_zero and num < 0.0:
        raise ValueError(f"{name} must be >= 0")
    if not allow_zero and num <= 0.0:
        raise ValueError(f"{name} must be > 0")
    return num


def evaluate_rent_vs_buy(manifest: Dict[str, Any]) -> RoiReport:
    """Compute rent vs buy-new vs 48-pt pre-owned net cost & breakeven without fake MSRP."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")

    scenario_id = str(manifest.get("scenario_id") or "unnamed_roi_scenario").strip()
    platform = str(manifest.get("platform") or "").strip().lower()
    if platform not in PLATFORMS:
        raise ValueError(f"unsupported platform {platform!r}; expected {sorted(PLATFORMS)}")

    qty_num = _finite_num(manifest.get("fleet_qty", 1), "fleet_qty", allow_zero=False)
    if int(qty_num) != qty_num:
        raise ValueError("fleet_qty must be an integer")
    qty = int(qty_num)

    yrs_num = _finite_num(manifest.get("horizon_years", 3), "horizon_years", allow_zero=False)
    if int(yrs_num) != yrs_num:
        raise ValueError("horizon_years must be an integer")
    years = int(yrs_num)

    active_num = _finite_num(manifest.get("annual_active_days_per_unit", 30), "annual_active_days_per_unit")
    if int(active_num) != active_num or active_num > 365:
        raise ValueError("annual_active_days_per_unit must be an integer in [0, 365]")
    active_days = int(active_num)

    days_list_raw = manifest.get("sensitivity_days_list") or [15, 30, 60, 90, 120]
    if not isinstance(days_list_raw, list) or len(days_list_raw) == 0:
        raise ValueError("sensitivity_days_list must be a non-empty list")
    days_list: List[int] = []
    for d in days_list_raw:
        dn = _finite_num(d, "sensitivity_days_list[]")
        if int(dn) != dn or dn > 365:
            raise ValueError("sensitivity_days_list entries must be integers in [0, 365]")
        days_list.append(int(dn))

    intended_use = str(manifest.get("intended_use") or "lab_research").strip().lower()
    zone = str(manifest.get("zone_class") or "general_indoor").strip().lower()
    if zone not in HAZARDOUS_ZONES and zone not in SAFE_ZONES:
        raise ValueError(f"unsupported zone_class {zone!r}")

    pricing_mode = str(manifest.get("pricing_mode") or "custom_quote_only").strip().lower()
    if pricing_mode not in {"custom_quote_only", "user_quote"}:
        raise ValueError("pricing_mode must be 'custom_quote_only' or 'user_quote'")

    findings: List[RoiFinding] = []

    # Compliance boundaries: H2/H2-X/H1-2 no stage dance; IP67 non-Ex blocked in Ex zones
    if platform in NO_STAGE_DANCE_PLATFORMS and any(k in intended_use for k in ("stage", "dance", "event", "show")):
        findings.append(
            RoiFinding(
                code="H2_NO_STAGE_DANCE",
                severity="REJECT",
                message=f"Platform '{platform}' is research/industrial/static-display only and forbidden for stage dance.",
                remediation="Select G1 or R1 for 50 Hz multi-robot stage choreography.",
            )
        )

    if zone in HAZARDOUS_ZONES and platform != "b2_ex":
        findings.append(
            RoiFinding(
                code="NON_EX_IP67_IN_HAZARDOUS_ZONE",
                severity="REJECT",
                message=f"Platform '{platform}' is IP67 non-Ex and cannot enter hazardous zone '{zone}'.",
                remediation="Specify certified B2-Ex for ATEX/IECEx Zone 1/2 inspection.",
            )
        )

    preowned_48pt = bool(manifest.get("preowned_48pt_inspected", False))
    if not preowned_48pt:
        findings.append(
            RoiFinding(
                code="UNVERIFIED_PREOWNED_WITHOUT_48PT",
                severity="REJECT",
                message="Pre-owned purchase option lacks verified 48-point inspection sign-off.",
                remediation="Require a 48-point JiFuBao inspection certificate or choose rental/new unit.",
            )
        )

    maint_new = _finite_num(manifest.get("annual_maint_new_per_unit_usd", 0.0), "annual_maint_new_per_unit_usd")
    maint_used = _finite_num(manifest.get("annual_maint_used_per_unit_usd", 0.0), "annual_maint_used_per_unit_usd")
    salv_new = _finite_num(manifest.get("salvage_pct_new", 35.0), "salvage_pct_new")
    salv_used = _finite_num(manifest.get("salvage_pct_used", 25.0), "salvage_pct_used")
    if salv_new > 100.0 or salv_used > 100.0:
        raise ValueError("salvage percentages must be <= 100")

    rent_raw = manifest.get("rental_day_rate_usd")
    new_raw = manifest.get("new_capex_per_unit_usd")
    used_raw = manifest.get("preowned_48pt_capex_per_unit_usd")

    sensitivity: List[SensitivityPoint] = []
    be_new: Optional[float] = None
    be_used: Optional[float] = None
    capex_savings_pct: Optional[float] = None
    rec_option = "CUSTOM_QUOTE_REQUIRED"

    if pricing_mode == "custom_quote_only" and (rent_raw is None or new_raw is None or used_raw is None):
        findings.append(
            RoiFinding(
                code="CUSTOM_QUOTE_ONLY_ROI_INPUTS",
                severity="WARN",
                message="One or more rental/capex rates are 'custom_quote_only' (null); zero fake MSRPs assumed.",
                remediation="Enter explicit vendor quotes from lllrobots.com & robotandpet.com under pricing_mode='user_quote'.",
            )
        )
        for d in days_list:
            sensitivity.append(
                SensitivityPoint(
                    annual_days_per_unit=d,
                    rental_net_cost_usd=None,
                    buy_new_net_cost_usd=None,
                    buy_preowned_48pt_net_cost_usd=None,
                    lowest_cost_option="custom_quote_only",
                )
            )
    else:
        if rent_raw is None or new_raw is None or used_raw is None:
            raise ValueError("user_quote mode requires rental_day_rate_usd, new_capex_per_unit_usd, and preowned_48pt_capex_per_unit_usd")
        rent_rate = _finite_num(rent_raw, "rental_day_rate_usd", allow_zero=False)
        new_capex = _finite_num(new_raw, "new_capex_per_unit_usd", allow_zero=False)
        used_capex = _finite_num(used_raw, "preowned_48pt_capex_per_unit_usd", allow_zero=False)

        net_new_per_unit = new_capex * (1.0 - salv_new / 100.0) + maint_new * years
        net_used_per_unit = used_capex * (1.0 - salv_used / 100.0) + maint_used * years

        be_new = round(net_new_per_unit / (rent_rate * years), 1)
        be_used = round(net_used_per_unit / (rent_rate * years), 1)
        capex_savings_pct = round((1.0 - used_capex / new_capex) * 100.0, 1)

        def _pick(days: int) -> tuple[float, float, float, str]:
            r_cost = round(qty * rent_rate * days * years, 2)
            n_cost = round(qty * net_new_per_unit, 2)
            u_cost = round(qty * net_used_per_unit, 2)
            opts = [("RENT", r_cost), ("PREOWNED_48PT", u_cost), ("NEW_CAPEX", n_cost)]
            best = min(opts, key=lambda kv: kv[1])[0]
            return r_cost, n_cost, u_cost, best

        _, _, _, rec_option = _pick(active_days)
        for d in days_list:
            rc, nc, uc, best = _pick(d)
            sensitivity.append(
                SensitivityPoint(
                    annual_days_per_unit=d,
                    rental_net_cost_usd=rc,
                    buy_new_net_cost_usd=nc,
                    buy_preowned_48pt_net_cost_usd=uc,
                    lowest_cost_option=best,
                )
            )

    severities = {item.severity for item in findings}
    if "REJECT" in severities:
        status = "REJECT"
    elif "WARN" in severities:
        status = "WARN"
    else:
        status = "PASS"

    return RoiReport(
        scenario_id=scenario_id,
        platform=platform,
        fleet_qty=qty,
        horizon_years=years,
        annual_active_days_per_unit=active_days,
        status=status,
        pricing_mode=pricing_mode,
        recommended_option=rec_option,
        breakeven_days_per_year_new_vs_rent=be_new,
        breakeven_days_per_year_preowned_vs_rent=be_used,
        preowned_capex_savings_pct=capex_savings_pct,
        sensitivity=sensitivity,
        findings=findings,
    )
