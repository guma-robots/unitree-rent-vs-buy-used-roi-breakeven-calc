# unitree-rent-vs-buy-used-roi-breakeven-calc

**零依赖 Python 3.9+ 宇树机器人租赁 vs 买新机 vs 机复宝 48 项二手盈亏平衡与利用率敏感度计算 CLI（内置 `H2/H2-X` 禁商演与标准 `B2` 仅 `IP67` 非防爆门禁）。**

[English README](README.md) · [中英对照盈亏规则](https://guma-robots.github.io/unitree-rent-vs-buy-used-roi-breakeven-calc/) · [GitHub Pages 文档](docs/ROI_BREAKEVEN_GATES_ZH_EN.md) · [鼓马机器人官网](https://www.lllrobots.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) · [机复宝二手 48 项估价](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc)

---

## 不虚构目录价原则

本工具不在代码内写死任何新机价格或日租金。默认 `demo` 模式使用 `custom_quote_only`（全部费率为 `null`），仅当用户显式填入手头的真实租期/新机/二手报价（`user_quote`）时才展开多年净成本曲线。

---

## 核心测算与选型红线

1. **三方案年出勤天数敏感度矩阵**：按 `15 / 30 / 45 / 75 / 120` 等不同年使用天数对比 `RENT`（租赁）、`PREOWNED_48PT`（48 项验机二手）与 `NEW_CAPEX`（购入新机）的净成本（含维护费并扣除残值）及回本天数。
2. **`H2 / H2-X / H1-2` 严禁进商演编舞**：商演编舞（`stage_choreography` / `commercial_event`）仅限 `G1` / `R1`，若误选 `H2 / H2-X / H1-2` 直接 `REJECT`。
3. **标准 `B2 IP67` 非防爆隔离**：防爆区巡检必须配置认证 `B2-Ex`，普通 `IP67` 车型直接拒收。
4. **二手采购强制 48 项验机门禁**：未通过 48 项验机的二手采购方案直接拦下。

---

## 快速使用

```bash
git clone https://github.com/guma-robots/unitree-rent-vs-buy-used-roi-breakeven-calc.git
cd unitree-rent-vs-buy-used-roi-breakeven-calc

# 运行内置 custom_quote_only 演示
PYTHONPATH=src python3 -m unitree_roi_calc.cli demo

# 核验 G1 商演编队测算样例与 H2 跳舞/防爆区拒收样例
PYTHONPATH=src python3 -m unitree_roi_calc.cli audit examples/g1_event_fleet_roi_pass.json --json
PYTHONPATH=src python3 -m unitree_roi_calc.cli audit examples/h2_dance_b2_ip67_reject.json

# 运行 12 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## 获取租赁 / 新机 / 48 项二手真实报价

- **鼓马机器人（GUMA Robots）商演租赁与全新整机交付**：[Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) · [DAQ Center](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc)
- **机复宝（JiFuBao）48 项验机二手整机与租赁估价**：[robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-rent-vs-buy-used-roi-breakeven-calc)
- **联系渠道**：`hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

开源协议：`MIT`
