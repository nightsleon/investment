#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""农夫山泉（09633.HK）全量财务精算、估值分位与同行对比计算脚本"""
from pathlib import Path
import numpy as np
import pandas as pd
import yfinance as yf
from python_calamine import CalamineWorkbook

BASE = Path("stocks/09633_农夫山泉")
DATA = BASE / "data"

# 1. 农夫山泉 2019-2025 官方年报精确核验底账（单位：亿元，精确至 0.0001 亿元）
# 2019-2025 租赁负债（流动+非流动）：
# 2019: 0.05941 + 0.30421 = 0.3636
# 2020: 0.14068 + 0.41305 = 0.5537
# 2021: 0.46721 + 0.43304 = 0.9003
# 2022: 0.68678 + 0.31179 = 0.9986
# 2023: 0.58030 + 0.31250 = 0.8928
# 2024: 0.55705 + 0.65909 = 1.2161
# 2025: 0.61838 + 0.40861 = 1.0270
annual_records = [
    {
        "年份": 2019, "营收": 240.2104, "销售成本": 107.1041, "毛利": 133.1063, "经营溢利": 65.1429,
        "利息收入": 2.1693, "FVTPL收益": 0.3575, "财务费用": 0.1553, "税前利润": 64.9876, "所得税": 15.4452, "归母净利": 49.4857,
        "总资产": 177.9647, "归母净资产": 98.8187, "股东权益合计": 98.8187,
        "现金及银行结余": 10.8314, "长期银行存款": 0.0, "FVTPL": 2.0000, "受限质押": 0.0,
        "短期借款": 10.0000, "长期借款": 0.0, "租赁负债": 0.3636,
        "应收账款及票据": 3.0600, "存货": 17.6210, "合同负债": 20.7755,
        "CFO": 74.7184, "CapEx": 33.1306, "实际派息": 96.1760, "财年宣派股息": 1.8000, "股权融资": 0.0, "信托购股": 0.0,
        "资产负债率_%": 44.47,
    },
    {
        "年份": 2020, "营收": 228.7730, "销售成本": 93.6897, "毛利": 135.0833, "经营溢利": 70.6522,
        "利息收入": 1.4789, "FVTPL收益": 0.0, "财务费用": 0.7896, "税前利润": 69.8625, "所得税": 17.0883, "归母净利": 52.7743,
        "总资产": 258.5941, "归母净资产": 154.9228, "股东权益合计": 154.9228,
        "现金及银行结余": 91.1888, "长期银行存款": 0.0, "FVTPL": 0.0, "受限质押": 0.0,
        "短期借款": 24.1396, "长期借款": 0.0, "租赁负债": 0.5537,
        "应收账款及票据": 3.5756, "存货": 18.0545, "合同负债": 22.4732,
        "CFO": 84.2917, "CapEx": 22.7926, "实际派息": 79.7976, "财年宣派股息": 19.1190, "股权融资": 83.1405, "信托购股": 0.0,
        "资产负债率_%": 40.09,
    },
    {
        "年份": 2021, "营收": 296.9641, "销售成本": 120.4019, "毛利": 176.5622, "经营溢利": 94.0725,
        "利息收入": 3.3066, "FVTPL收益": 0.0475, "财务费用": 0.5295, "税前利润": 93.5430, "所得税": 21.9251, "归母净利": 71.6179,
        "总资产": 328.9610, "归母净资产": 207.4163, "股东权益合计": 207.4163,
        "现金及银行结余": 147.8358, "长期银行存款": 11.2146, "FVTPL": 2.0475, "受限质押": 0.0365,
        "短期借款": 25.0011, "长期借款": 0.0, "租赁负债": 0.9003,
        "应收账款及票据": 4.7628, "存货": 18.0923, "合同负债": 23.5095,
        "CFO": 114.0027, "CapEx": 24.8816, "实际派息": 19.1190, "财年宣派股息": 50.6091, "股权融资": 0.0, "信托购股": 0.0,
        "资产负债率_%": 36.95,
    },
    {
        "年份": 2022, "营收": 332.3919, "销售成本": 141.4378, "毛利": 190.9541, "经营溢利": 111.2636,
        "利息收入": 6.2336, "FVTPL收益": 0.0229, "财务费用": 0.7603, "税前利润": 110.5033, "所得税": 25.5508, "归母净利": 84.9525,
        "总资产": 392.5484, "归母净资产": 240.8408, "股东权益合计": 240.8408,
        "现金及银行结余": 152.1116, "长期银行存款": 41.0167, "FVTPL": 0.0, "受限质押": 0.0306,
        "短期借款": 24.2509, "长期借款": 0.0, "租赁负债": 0.9986,
        "应收账款及票据": 4.7859, "存货": 21.0837, "合同负债": 26.7719,
        "CFO": 120.4151, "CapEx": 43.5204, "实际派息": 50.5912, "财年宣派股息": 76.4760, "股权融资": 0.7141, "信托购股": 2.2540,
        "资产负债率_%": 38.65,
    },
    {
        "年份": 2023, "营收": 426.6722, "销售成本": 172.6039, "毛利": 254.0683, "经营溢利": 157.8794,
        "利息收入": 9.9125, "FVTPL收益": 0.0, "财务费用": 0.9974, "税前利润": 156.8820, "所得税": 36.0870, "归母净利": 120.7950,
        "总资产": 491.3713, "归母净资产": 285.7091, "股东权益合计": 285.7091,
        "现金及银行结余": 241.2521, "长期银行存款": 15.1072, "FVTPL": 0.0, "受限质押": 0.0268,
        "短期借款": 31.2062, "长期借款": 0.0, "租赁负债": 0.8928,
        "应收账款及票据": 5.4702, "存货": 30.9173, "合同负债": 35.8492,
        "CFO": 173.0494, "CapEx": 48.6275, "实际派息": 76.4631, "财年宣派股息": 84.3485, "股权融资": 0.0, "信托购股": 0.0,
        "资产负债率_%": 41.85,
    },
    {
        "年份": 2024, "营收": 428.9599, "销售成本": 179.8028, "毛利": 249.1572, "经营溢利": 158.7933,
        "利息收入": 8.6610, "FVTPL收益": 0.6039, "财务费用": 0.9147, "税前利润": 157.8786, "所得税": 36.6455, "归母净利": 121.2330,
        "总资产": 531.6031, "归母净资产": 322.8716, "股东权益合计": 322.8716,
        "现金及银行结余": 107.2205, "长期银行存款": 106.3088, "FVTPL": 15.2944, "受限质押": 0.0768,
        "短期借款": 36.2543, "长期借款": 0.0, "租赁负债": 1.2161,
        "应收账款及票据": 5.8137, "存货": 50.1305, "合同负债": 35.6556,
        "CFO": 110.2214, "CapEx": 64.6079, "实际派息": 84.3485, "财年宣派股息": 85.4731, "股权融资": 0.0, "信托购股": 0.0,
        "资产负债率_%": 39.26,
    },
    {
        "年份": 2025, "营收": 525.5291, "销售成本": 207.4481, "毛利": 318.0810, "经营溢利": 209.8449,
        "利息收入": 5.7967, "FVTPL收益": 1.7126, "财务费用": 0.6690, "税前利润": 209.1759, "所得税": 50.4932, "归母净利": 158.6210,
        "总资产": 651.6913, "归母净资产": 394.6998, "股东权益合计": 394.6998,
        "现金及银行结余": 111.7757, "长期银行存款": 110.8764, "FVTPL": 75.5535, "受限质押": 0.2813,
        "短期借款": 43.9000, "长期借款": 0.0, "租赁负债": 1.0270,
        "应收账款及票据": 5.9815, "存货": 58.4648, "合同负债": 41.9456,
        "CFO": 211.4165, "CapEx": 67.9610, "实际派息": 85.4731, "财年宣派股息": 111.3400, "股权融资": 0.7648, "信托购股": 2.2155,
        "资产负债率_%": 39.43,
    },
]

df = pd.DataFrame(annual_records)

rows = []
for i in range(1, len(df)):
    prev = df.iloc[i - 1]
    cur = df.iloc[i]
    avg_assets = (prev["总资产"] + cur["总资产"]) / 2
    avg_eq = (prev["归母净资产"] + cur["归母净资产"]) / 2
    weighted_roe = cur["归母净利"] / avg_eq * 100
    simple_roe = cur["归母净利"] / cur["归母净资产"] * 100
    net_margin = cur["归母净利"] / cur["营收"] * 100
    gross_margin = cur["毛利"] / cur["营收"] * 100
    asset_turnover = cur["营收"] / avg_assets
    eq_multiplier = avg_assets / avg_eq

    eff_tax = cur["所得税"] / cur["税前利润"]
    core_ebit = cur["经营溢利"] - cur["利息收入"] - cur["FVTPL收益"]
    nopat_core = core_ebit * (1 - eff_tax)
    nopat_full = cur["经营溢利"] * (1 - eff_tax)

    def ic_full(r):
        return r["股东权益合计"] + r["短期借款"] + r["长期借款"] + r["租赁负债"]

    def pure_cash(r):
        return r["现金及银行结余"] + r["长期银行存款"] + r["FVTPL"]

    def ic_ex_cash(r):
        return ic_full(r) - pure_cash(r)

    avg_ic_full = (ic_full(prev) + ic_full(cur)) / 2
    avg_ic_ex_cash = (ic_ex_cash(prev) + ic_ex_cash(cur)) / 2

    roic_full = nopat_full / avg_ic_full * 100
    roic_ex_cash = nopat_core / avg_ic_ex_cash * 100

    fcf = cur["CFO"] - cur["CapEx"]
    net_cash_ratio = cur["CFO"] / cur["归母净利"]
    capex_rev = cur["CapEx"] / cur["营收"] * 100
    lynch_cash = pure_cash(cur) - cur["长期借款"]
    net_fin_cash = pure_cash(cur) - cur["短期借款"] - cur["长期借款"]

    rows.append({
        "年份": int(cur["年份"]),
        "营收": round(cur["营收"], 2),
        "归母净利润": round(cur["归母净利"], 2),
        "股东应占溢利": round(cur["归母净利"], 2),
        "毛利率": round(gross_margin, 2),
        "净利率": round(net_margin, 2),
        "加权ROE": round(weighted_roe, 2),
        "简单ROE": round(simple_roe, 2),
        "总资产周转率": round(asset_turnover, 3),
        "权益乘数": round(eq_multiplier, 3),
        "资产负债率": round(cur["资产负债率_%"], 2),
        "ROIC_扣现": round(roic_ex_cash, 2),
        "ROIC_全资本": round(roic_full, 2),
        "经营现金流": round(cur["CFO"], 2),
        "资本开支": round(cur["CapEx"], 2),
        "自由现金流": round(fcf, 2),
        "净现比": round(net_cash_ratio, 2),
        "CapEx占营收_%": round(capex_rev, 2),
        "现金头寸": round(lynch_cash, 2),
        "扣全债现金": round(net_fin_cash, 2),
        "应收账款": round(cur["应收账款及票据"], 2),
        "存货": round(cur["存货"], 2),
        "合同负债": round(cur["合同负债"], 2),
        "实际派息": round(cur["实际派息"], 2),
        "财年宣派股息": round(cur["财年宣派股息"], 2),
        "股权融资": round(cur["股权融资"], 2),
        "平均IC_扣现": round(avg_ic_ex_cash, 2),
        "平均IC_全资本": round(avg_ic_full, 2),
    })

out_df = pd.DataFrame(rows)
out_df.to_csv(DATA / "annual_core.csv", index=False)
print("=== 2020-2025 核心年度财务精算 ===")
print(out_df[["年份","营收","归母净利润","毛利率","净利率","加权ROE","总资产周转率","权益乘数","ROIC_扣现","ROIC_全资本"]].to_string(index=False))
print("\n=== 现金流与营运底表 ===")
print(out_df[["年份","经营现金流","资本开支","自由现金流","净现比","CapEx占营收_%","现金头寸","扣全债现金","应收账款","存货","合同负债"]].to_string(index=False))

d5 = out_df[out_df["年份"] >= 2021]
d6 = out_df[out_df["年份"] >= 2020]
print("\n=== 近5年(2021-2025)累计 ===")
print("累计归母净利:", round(d5["归母净利润"].sum(), 2), "累计CFO:", round(d5["经营现金流"].sum(), 2),
      "累计CapEx:", round(d5["资本开支"].sum(), 2), "累计FCF:", round(d5["自由现金流"].sum(), 2),
      "净现比:", round(d5["经营现金流"].sum() / d5["归母净利润"].sum(), 3),
      "FCF/净利:", round(d5["自由现金流"].sum() / d5["归母净利润"].sum() * 100, 1), "%",
      "CapEx/营收:", round(d5["资本开支"].sum() / d5["营收"].sum() * 100, 2), "%")
print("累计现金流实际派息(2021-2025):", round(d5["实际派息"].sum(), 2), "占FCF:", round(d5["实际派息"].sum() / d5["自由现金流"].sum() * 100, 1), "%")
print("累计财年宣派股息(2021-2025):", round(d5["财年宣派股息"].sum(), 2), "占FCF:", round(d5["财年宣派股息"].sum() / d5["自由现金流"].sum() * 100, 1), "%")

print("\n=== 近6年(2020-2025)累计 ===")
print("累计归母净利:", round(d6["归母净利润"].sum(), 2), "累计CFO:", round(d6["经营现金流"].sum(), 2),
      "累计CapEx:", round(d6["资本开支"].sum(), 2), "累计FCF:", round(d6["自由现金流"].sum(), 2),
      "净现比:", round(d6["经营现金流"].sum() / d6["归母净利润"].sum(), 3),
      "FCF/净利:", round(d6["自由现金流"].sum() / d6["归母净利润"].sum() * 100, 1), "%",
      "CapEx/营收:", round(d6["资本开支"].sum() / d6["营收"].sum() * 100, 2), "%")

# 2. 2025产品结构
prod_rows = [
    {"业务": "茶饮料产品", "收入_亿元": 215.96, "2024_亿元": 167.45, "分部溢利_亿元": 103.74},
    {"业务": "包装饮用水产品", "收入_亿元": 187.09, "2024_亿元": 159.52, "分部溢利_亿元": 70.01},
    {"业务": "功能饮料产品", "收入_亿元": 57.62, "2024_亿元": 49.32, "分部溢利_亿元": 26.96},
    {"业务": "果汁饮料产品", "收入_亿元": 51.76, "2024_亿元": 40.85, "分部溢利_亿元": 17.77},
    {"业务": "其他产品(含农产品等)", "收入_亿元": 13.09, "2024_亿元": 11.82, "分部溢利_亿元": 4.70},
]
prod_df = pd.DataFrame(prod_rows)
prod_df["同比_%"] = ((prod_df["收入_亿元"] / prod_df["2024_亿元"] - 1) * 100).round(2)
prod_df.to_csv(DATA / "product_structure.csv", index=False)

# 3. 历史每日 PE(TTM) 与收益线估值计算 (2020-09-08 至 2026-12-14)
px_raw = yf.Ticker("9633.HK").history(start="2020-09-08", end="2026-12-15", auto_adjust=False)["Close"]
fx_hist = yf.Ticker("HKDCNY=X").history(start="2020-09-01", end="2026-12-15")["Close"]
px_raw.index = px_raw.index.tz_localize(None).normalize()
fx_hist.index = fx_hist.index.tz_localize(None).normalize()
fx_aligned = fx_hist.reindex(px_raw.index, method="ffill").bfill()

# 官方PIT归母净利TTM(亿元):
# 2019FY=49.4857, 2019H1=28.7675, 2020H1=28.6450 -> 2020H1 TTM = 49.4857 + 28.6450 - 28.7675 = 49.3632
# 2020FY=52.7743 (披露日 2021-03-25)
# 2021H1=40.1292 -> 2021H1 TTM = 52.7743 + 40.1292 - 28.6450 = 64.2585 (披露日 2021-08-25)
# 2021FY=71.6179 (披露日 2022-03-28)
# 2022H1=46.0833 -> 2022H1 TTM = 71.6179 + 46.0833 - 40.1292 = 77.5720 (披露日 2022-08-24)
# 2022FY=84.9525 (披露日 2023-03-28)
# 2023H1=57.7542 -> 2023H1 TTM = 84.9525 + 57.7542 - 46.0833 = 96.6234 (披露日 2023-08-29)
# 2023FY=120.7950 (披露日 2024-03-26)
# 2024H1=62.3958 -> 2024H1 TTM = 120.7950 + 62.3958 - 57.7542 = 125.4366 (披露日 2024-08-27)
# 2024FY=121.2330 (披露日 2025-03-25)
# 2025H1=76.2208 -> 2025H1 TTM = 121.2330 + 76.2208 - 62.3958 = 135.0580 (披露日 2025-08-26)
# 2025FY=158.6210 (披露日 2026-03-24)
# 2026H1=88.8685 -> 2026H1 TTM = 158.6210 + 88.8685 - 76.2208 = 171.2687 (披露日 2026-08-25)
pit_schedule = [
    ("2020-09-08", 49.3632),
    ("2021-03-25", 52.7743),
    ("2021-08-25", 64.2585),
    ("2022-03-28", 71.6179),
    ("2022-08-24", 77.5720),
    ("2023-03-28", 84.9525),
    ("2023-08-29", 96.6234),
    ("2024-03-26", 120.7950),
    ("2024-08-27", 125.4366),
    ("2025-03-25", 121.2330),
    ("2025-08-26", 135.0580),
    ("2026-03-24", 158.6210),
    ("2026-08-25", 171.2687),
]

shares = 112.464664  # 亿股
pe_df = pd.DataFrame({"close_hkd": px_raw, "fx": fx_aligned})
pe_df["mktcap_rmb"] = pe_df["close_hkd"] * shares * pe_df["fx"]
pe_df["ttm_profit"] = np.nan
for dt_str, p_val in pit_schedule:
    pe_df.loc[pe_df.index >= pd.Timestamp(dt_str), "ttm_profit"] = p_val
pe_df["pe_ttm"] = pe_df["mktcap_rmb"] / pe_df["ttm_profit"]
pe_df.to_csv(DATA / "pe_history_20261214.csv")

cur_close_hkd = float(pe_df["close_hkd"].iloc[-1])
cur_fx = float(pe_df["fx"].iloc[-1])
cur_mktcap_hkd = cur_close_hkd * shares
cur_mktcap_rmb = cur_mktcap_hkd * cur_fx
cur_ttm_profit = float(pe_df["ttm_profit"].iloc[-1])
cur_pe = float(pe_df["pe_ttm"].iloc[-1])
cur_pct = float((pe_df["pe_ttm"] <= cur_pe).mean() * 100)
med_pe = float(pe_df["pe_ttm"].median())

print("\n=== 农夫山泉实时估值与历史分位 (2020-09-08 至 2026-12-14) ===")
print(f"最新收盘价(HKD): {cur_close_hkd:.2f} | 汇率 HKDCNY: {cur_fx:.5f}")
print(f"总市值(HKD): {cur_mktcap_hkd:.2f} 亿 | 总市值(RMB): {cur_mktcap_rmb:.2f} 亿元")
print(f"2026H1 滚动归母TTM: {cur_ttm_profit:.2f} 亿元 | 表观 PE(TTM): {cur_pe:.2f} 倍")
print(f"历史 PE(TTM) 样本天数: {len(pe_df)} | 最小值: {pe_df['pe_ttm'].min():.2f} | 10%分位: {pe_df['pe_ttm'].quantile(0.1):.2f} | 25%分位: {pe_df['pe_ttm'].quantile(0.25):.2f} | 中位数: {med_pe:.2f} | 75%分位: {pe_df['pe_ttm'].quantile(0.75):.2f} | 最大值: {pe_df['pe_ttm'].max():.2f}")
print(f"当前 PE 处于历史分位: {cur_pct:.1f}%")

# 2026H1 最新净现金与扣现金 PE
cash_26h1 = 210.8039 + 54.2578 + 111.1047  # 376.17 亿 (不含受限0.08亿及质押0.20亿)
st_debt_26h1 = 51.8550
lease_26h1 = 0.6773 + 0.2005 # 0.8778
lynch_cash_26h1 = cash_26h1 # 长期有息债=0
net_fin_cash_26h1 = cash_26h1 - st_debt_26h1
net_fin_cash_incl_lease = cash_26h1 - st_debt_26h1 - lease_26h1
ex_cash_pe = (cur_mktcap_rmb - lynch_cash_26h1) / cur_ttm_profit
ex_all_debt_pe = (cur_mktcap_rmb - net_fin_cash_26h1) / cur_ttm_profit
print(f"2026H1 纯净现金(林奇口径): {lynch_cash_26h1:.2f} 亿 (占市值 {lynch_cash_26h1/cur_mktcap_rmb*100:.2f}%) | 扣全债现金: {net_fin_cash_26h1:.2f} 亿 (占市值 {net_fin_cash_26h1/cur_mktcap_rmb*100:.2f}%)")
print(f"扣林奇净现金后PE: {ex_cash_pe:.2f} 倍 | 扣全债净现金后PE: {ex_all_debt_pe:.2f} 倍")
# 期后2026-08-19已派发2025末期股息 111.34 亿后的静态扣减对比
print(f"若扣除期后8月已派111.34亿股息后林奇现金: {lynch_cash_26h1 - 111.34:.2f} 亿 (占比 {(lynch_cash_26h1 - 111.34)/cur_mktcap_rmb*100:.2f}%) | 对应扣现金PE: {(cur_mktcap_rmb - (lynch_cash_26h1 - 111.34))/cur_ttm_profit:.2f} 倍")

# 4. 修正一美元原则 (5年跨度：2020-12-31 到 2026-12-14)
# 查 2020-12-31 及 2021-12-31 市值(人民币)
p_2020 = pe_df.loc[:pd.Timestamp("2020-12-31")].iloc[-1]
p_2021 = pe_df.loc[:pd.Timestamp("2021-12-31")].iloc[-1]
mcap_2020 = float(p_2020["mktcap_rmb"])
mcap_2021 = float(p_2021["mktcap_rmb"])
pe_2020 = float(p_2020["pe_ttm"])

# 近5年(2021-2025)留存利润(按财年归母净利 - 财年现金分红宣派，或实际现金流派息) + 股权再融资(2022 0.714 + 2025 0.765 = 1.48亿，因无定增配股)
net_5y = float(d5["归母净利润"].sum()) # 557.82 亿
div_paid_5y = float(d5["实际派息"].sum()) # 316.00 亿
div_decl_5y = float(d5["财年宣派股息"].sum()) # 408.25 亿
eq_fin_5y = float(d5["股权融资"].sum()) # 1.48 亿
retained_paid = net_5y - div_paid_5y + eq_fin_5y
retained_decl = net_5y - div_decl_5y + eq_fin_5y
delta_mcap_2020 = cur_mktcap_rmb - mcap_2020
delta_profit_5y = 158.6210 - 52.7743 # 2025 vs 2020: +105.85 亿 (若用2026H1 TTM 171.27 vs 2020 52.77 = +118.50 亿)
delta_profit_ttm = cur_ttm_profit - 52.7743

print("\n=== 修正一美元原则 (以2020年末为5年起点至最新) ===")
print(f"2020-12-31 收盘价HKD: {p_2020['close_hkd']:.2f} | 汇率: {p_2020['fx']:.4f} | 总市值RMB: {mcap_2020:.2f} 亿 (PE={pe_2020:.2f}x)")
print(f"最新总市值RMB: {cur_mktcap_rmb:.2f} 亿 | 市值增量(相对2020年末): {delta_mcap_2020:.2f} 亿")
print(f"2021-2025 累计归母净利: {net_5y:.2f} 亿 | 现金流实付分红: {div_paid_5y:.2f} 亿 | 财年归属宣派分红: {div_decl_5y:.2f} 亿 | 外部股权融资(员工期权行权): {eq_fin_5y:.2f} 亿")
print(f"增量权益资本分母(现金实付口径): {retained_paid:.2f} 亿 | 口径A(表观市值增量/分母): {delta_mcap_2020/retained_paid:.2f}x")
print(f"增量权益资本分母(财年宣派口径): {retained_decl:.2f} 亿 | 口径A(表观市值增量/分母): {delta_mcap_2020/retained_decl:.2f}x")
print(f"估值归一化 口径B (历史PE中位数 {med_pe:.2f}x × 5年净利增量 {delta_profit_5y:.2f}亿 = {med_pe*delta_profit_5y:.2f}亿):")
print(f"  现金实付分母口径 B: {med_pe*delta_profit_5y / retained_paid:.2f}x | 财年宣派分母口径 B: {med_pe*delta_profit_5y / retained_decl:.2f}x")
print(f"  若按最新TTM利润增量({delta_profit_ttm:.2f}亿): {med_pe*delta_profit_ttm / retained_paid:.2f}x / {med_pe*delta_profit_ttm / retained_decl:.2f}x")
