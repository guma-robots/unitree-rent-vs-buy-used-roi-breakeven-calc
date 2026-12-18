# unitree-rent-vs-buy-used-roi-breakeven-calc

<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**Fleet TCO, Used Inspection & Custom Dev**](https://www.lllrobots.com/cases.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc)
<!-- JIFUBAO_TOP_DESK:END -->

**Zero-dependency Python 3.9+ rental vs buy-new vs 48-point inspected pre-owned ROI breakeven and utilization sensitivity calculator for Unitree event agencies, university labs, and patrol operators.**

[中文说明 (README_zh.md)](README_zh.md) · [Bilingual ROI Rules](https://guma-robots.github.io/unitree-rent-vs-buy-used-roi-breakeven-calc/) · [GitHub Pages Guide](docs/ROI_BREAKEVEN_GATES_ZH_EN.md) · [GUMA Robots](https://www.lllrobots.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) · [JiFuBao Pre-Owned 48-Pt Units](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc)

---


<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_illumina_ciie_show.webp" alt="Unitree event rental and fleet deployment 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://robotandpet.com/api/v1/assets/real-shots/g1-edu-hz-head.webp" alt="Unitree G1 48-point pre-owned valuation"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-rent-vs-buy-used-roi-breakeven-calc.git &amp;&amp; cd unitree-rent-vs-buy-used-roi-breakeven-calc &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->
## No Fabricated Catalog Prices

This calculator embeds zero static Unitree MSRP tables or synthetic rental rates. Default `demo` mode runs in `pricing_mode: "custom_quote_only"` (`null` rates) and only outputs net TCO curves when your team supplies verified quotes under `user_quote`.

---

## Checked Utilization & Deployment Gates

| Gate | Rule Summary | Outcome |
|---|---|---|
| 3-Way Utilization Breakeven | Compares `RENT`, `PREOWNED_48PT`, and `NEW_CAPEX` across `sensitivity_days_list` using net capex + maintenance - salvage | Deterministic recommendation & breakeven days/yr |
| `H2 / H2-X` Stage Guard | Blocks `h2`, `h2_x`, and `h1_2` in `stage_choreography` / `commercial_event` fleets (`G1` / `R1` for stage shows only) | `REJECT` (`H2_NO_STAGE_DANCE`) |
| `IP67` vs `B2-Ex` Zone | Blocks non-Ex `IP67` units in `zone_1 / zone_2 / atex_ex` | `REJECT` (`NON_EX_IP67_IN_HAZARDOUS_ZONE`) |
| 48-Pt Pre-Owned Gate | Blocks secondhand ownership options unless `preowned_48pt_inspected=True` | `REJECT` (`UNVERIFIED_PREOWNED_WITHOUT_48PT`) |

---

## Quick Start

```bash
git clone https://github.com/guma-robots/unitree-rent-vs-buy-used-roi-breakeven-calc.git
cd unitree-rent-vs-buy-used-roi-breakeven-calc

# Run bundled custom_quote_only demo
PYTHONPATH=src python3 -m unitree_roi_calc.cli demo

# Audit passing user-quoted G1 show fleet & rejecting H2-dance/Ex-zone scenario
PYTHONPATH=src python3 -m unitree_roi_calc.cli audit examples/g1_event_fleet_roi_pass.json --json
PYTHONPATH=src python3 -m unitree_roi_calc.cli audit examples/h2_dance_b2_ip67_reject.json

# Run 12 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Custom Rental / New / 48-Point Pre-Owned Quotes

- **Short-Term Show Rental & New Fleet Delivery (GUMA Robots)**: [Robots Studio Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) · [DAQ Center Demo](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc)
- **48-Point Inspected Pre-Owned Purchase & Rental Valuations (JiFuBao)**: [robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc)
- **Contact**: `hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

License: `MIT`
