# Unitree Rent vs Buy vs 48-Pt Pre-Owned ROI Rules (EN / 中文)

Rules implemented in `unitree_roi_calc.roi.evaluate_rent_vs_buy`:

1. **No Fabricated Catalog Prices**
   - `pricing_mode="custom_quote_only"` keeps `rental_day_rate_usd`, `new_capex_per_unit_usd`, and `preowned_48pt_capex_per_unit_usd` as `null` (`CUSTOM_QUOTE_ONLY_ROI_INPUTS`, `WARN`).
   - `pricing_mode="user_quote"` computes `net_cost = capex * (1 - salvage_pct/100) + annual_maint * horizon_years` vs `rental_day_rate * active_days * horizon_years`.

2. **Breakeven & Utilization Sensitivity**
   - Outputs `breakeven_days_per_year_new_vs_rent` and `breakeven_days_per_year_preowned_vs_rent`.
   - Evaluates `RENT` vs `PREOWNED_48PT` vs `NEW_CAPEX` across `sensitivity_days_list`.

3. **Deployment Compliance Gates**
   - `h1_2`, `h2`, `h2_x` inside stage/dance/event fleets raise `H2_NO_STAGE_DANCE` (`REJECT`).
   - Non-`b2_ex` platforms in `zone_1 / zone_2 / atex_ex` raise `NON_EX_IP67_IN_HAZARDOUS_ZONE` (`REJECT`).
   - `preowned_48pt_inspected=False` raises `UNVERIFIED_PREOWNED_WITHOUT_48PT` (`REJECT`).
