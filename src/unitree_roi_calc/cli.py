"""CLI entrypoint for unitree-rent-vs-buy-used-roi-breakeven-calc."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .roi import DEFAULT_DEMO_ROI, RoiReport, evaluate_rent_vs_buy


def _format_report(report: RoiReport) -> str:
    be_new = "N/A" if report.breakeven_days_per_year_new_vs_rent is None else f"{report.breakeven_days_per_year_new_vs_rent:.1f} d/yr"
    be_used = "N/A" if report.breakeven_days_per_year_preowned_vs_rent is None else f"{report.breakeven_days_per_year_preowned_vs_rent:.1f} d/yr"
    lines = [
        f"Unitree Rent vs Buy-New vs 48-Pt Pre-Owned ROI [{report.status}]",
        (
            f"  Scenario / Fleet : {report.scenario_id} | {report.platform.upper()} x {report.fleet_qty}"
            f" | {report.horizon_years}yr @ {report.annual_active_days_per_unit} d/yr | mode={report.pricing_mode}"
        ),
        (
            f"  Recommendation   : {report.recommended_option} | breakeven_new={be_new}"
            f" | breakeven_preowned_48pt={be_used}"
        ),
    ]
    for pt in report.sensitivity:
        if pt.rental_net_cost_usd is None:
            lines.append(f"  - {pt.annual_days_per_unit:3d} d/yr -> {pt.lowest_cost_option}")
        else:
            lines.append(
                f"  - {pt.annual_days_per_unit:3d} d/yr: rent=${pt.rental_net_cost_usd:,.0f}"
                f" | preowned_48pt=${pt.buy_preowned_48pt_net_cost_usd:,.0f}"
                f" | new=${pt.buy_new_net_cost_usd:,.0f} -> {pt.lowest_cost_option}"
            )
    if not report.findings:
        lines.append("  Checks           : ALL DEPLOYMENT & ROI GATES PASSED (0 warnings, 0 blockers)")
    else:
        for finding in report.findings:
            lines.append(f"  [{finding.severity:6s}] {finding.code}: {finding.message}")
            lines.append(f"           Fix: {finding.remediation}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-roi-calc",
        description="Zero-dependency Unitree rental vs buy-new vs 48-pt pre-owned ROI calculator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd_name in ("demo", "audit"):
        cmd = sub.add_parser(cmd_name)
        if cmd_name == "audit":
            cmd.add_argument("manifest", type=Path, help="Path to JSON ROI scenario manifest")
        cmd.add_argument("--json", action="store_true", help="Emit structured JSON report")
        cmd.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = dict(DEFAULT_DEMO_ROI) if args.command == "demo" else json.loads(args.manifest.read_text(encoding="utf-8"))
        report = evaluate_rent_vs_buy(payload)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(_format_report(report))

    if report.status == "REJECT":
        return 1
    if args.strict and report.status == "WARN":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
