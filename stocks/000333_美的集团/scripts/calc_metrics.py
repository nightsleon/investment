#!/usr/bin/env python3
import urllib.request, json
import pandas as pd, numpy as np, python_calamine as pc
from pathlib import Path

BASE = Path("stocks/000333_美的集团")

# 1. Fetch fresh 10Y PE_TTM from Eastmoney
all_rows = []
for page in range(1, 35):
    url = (
        "https://datacenter-web.eastmoney.com/api/data/v1/get?"
        "reportName=RPT_VALUEANALYSIS_DET"
        "&columns=TRADE_DATE,CLOSE_PRICE,TOTAL_MARKET_CAP,TOTAL_SHARES,PE_TTM,PE_LAR,PB_MRQ,PCF_OCF_TTM"
        "&filter=(SECURITY_CODE=%22000333%22)"
        f"&pageSize=100&pageNumber={page}"
        "&sortColumns=TRADE_DATE&sortTypes=-1&source=WEB&client=WEB"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    d = json.loads(urllib.request.urlopen(req, timeout=15).read())
    rows = (d.get("result") or {}).get("data") or []
    if not rows:
        break
    all_rows.extend(rows)

pe_df = pd.DataFrame(all_rows)
pe_df["TRADE_DATE"] = pd.to_datetime(pe_df["TRADE_DATE"])
pe_df = pe_df.sort_values("TRADE_DATE").reset_index(drop=True)
pe_df.to_csv(BASE / "data/pe_history_fresh.csv", index=False)

d10 = pe_df[pe_df["TRADE_DATE"] >= "2016-12-10"].dropna(subset=["PE_TTM"])
cur_pe_em = d10["PE_TTM"].iloc[-1]
p10, p20, p30, p50, p80, p90 = np.percentile(d10["PE_TTM"], [10, 20, 30, 50, 80, 90])
min_dt = d10["TRADE_DATE"].min().strftime("%Y-%m-%d")
max_dt = d10["TRADE_DATE"].max().strftime("%Y-%m-%d")
print(f"=== 10Y PE_TTM ({min_dt} to {max_dt}, n={len(d10)}) ===")
print(f"Latest EM date={max_dt}, close={d10['CLOSE_PRICE'].iloc[-1]}, PE_TTM={cur_pe_em:.2f}, PB={d10['PB_MRQ'].iloc[-1]:.2f}")
print(f"P10={p10:.2f}, P20={p20:.2f}, P30={p30:.2f}, Median(P50)={p50:.2f}, Mean={d10['PE_TTM'].mean():.2f}, P80={p80:.2f}, P90={p90:.2f}, Min={d10['PE_TTM'].min():.2f}, Max={d10['PE_TTM'].max():.2f}")

for test_pe in [14.83, 14.92, 16.0, 17.0, 17.5, 21.38]:
    pct = (d10["PE_TTM"] <= test_pe).mean() * 100
    print(f"  PE={test_pe:.2f} -> 10Y pct = {pct:.1f}%")

d5 = pe_df[pe_df["TRADE_DATE"] >= "2021-12-10"].dropna(subset=["PE_TTM"])
print(f"5Y PE_TTM (n={len(d5)}): median={d5['PE_TTM'].median():.2f}, min={d5['PE_TTM'].min():.2f}, max={d5['PE_TTM'].max():.2f}")

for dt in ["2020-12-31", "2021-12-10", "2021-12-31"]:
    sub = pe_df[pe_df["TRADE_DATE"] <= dt]
    if not sub.empty:
        r = sub.iloc[-1]
        ds = r["TRADE_DATE"].strftime("%Y-%m-%d")
        print(f"At {ds}: close={r['CLOSE_PRICE']}, shares={r['TOTAL_SHARES']/1e8:.2f}亿, MV={r['TOTAL_MARKET_CAP']/1e8:.2f}亿, PE_TTM={r['PE_TTM']:.2f}")

# 2. Load Tonghuashun spreadsheets for 000333 and peers
def load_df(path):
    rows = pc.CalamineWorkbook.from_path(path).get_sheet_by_index(0).to_python()
    hdr = rows[0]
    return pd.DataFrame(rows[1:], columns=hdr).set_index(hdr[0])

def g(df, key, yr):
    try:
        v = df.loc[key, float(yr)]
        if isinstance(v, pd.Series):
            v = v.iloc[0]
        if v in ("--", "", None):
            return 0.0
        if isinstance(v, str) and v.endswith("%"):
            return float(v[:-1])
        return float(v)
    except Exception:
        return 0.0

def calc_company_metrics(code, name, prefix):
    my = load_df(f"{prefix}{code}_main_year.xls")
    by = load_df(f"{prefix}{code}_benefit_year.xls")
    dy = load_df(f"{prefix}{code}_debt_year.xls")
    years = [2019, 2020, 2021, 2022, 2023, 2024, 2025]
    res = {}
    for yr in years:
        rev = g(by, "其中：营业收入(元)", yr) / 1e8
        if rev == 0:
            rev = g(by, "一、营业总收入(元)", yr) / 1e8
        tot_rev = g(by, "一、营业总收入(元)", yr) / 1e8
        cost = g(by, "其中：营业成本(元)", yr) / 1e8
        gm = g(my, "销售毛利率", yr)
        nm_all = g(my, "销售净利率", yr)
        np_p = g(by, "*归属于母公司所有者的净利润(元)", yr) / 1e8
        ded = g(by, "*扣除非经常性损益后的净利润(元)", yr) / 1e8
        ebt = g(by, "四、利润总额(元)", yr) / 1e8
        tax = g(by, "减：所得税费用(元)", yr) / 1e8
        int_exp = abs(g(by, "其中：利息费用(元)", yr)) / 1e8
        eff_tax = (tax / ebt) if ebt > 0 else 0.15
        ebit = ebt + int_exp
        nopat = ebit * (1 - eff_tax)

        ta = g(dy, "资产合计(元)", yr) / 1e8
        eq_p = g(dy, "*归属于母公司所有者权益合计(元)", yr) / 1e8
        eq_all = g(dy, "所有者权益（或股东权益）合计(元)", yr) / 1e8
        tl = g(dy, "负债合计(元)", yr) / 1e8
        cash = g(dy, "货币资金(元)", yr) / 1e8
        tr_fin = g(dy, "交易性金融资产(元)", yr) / 1e8
        cur_nc = g(dy, "一年内到期的非流动资产(元)", yr) / 1e8
        st_debt = g(dy, "短期借款(元)", yr) / 1e8
        cur_lt = g(dy, "一年内到期的非流动负债(元)", yr) / 1e8
        lt_debt = g(dy, "长期借款(元)", yr) / 1e8
        bonds = g(dy, "应付债券(元)", yr) / 1e8
        tot_debt = st_debt + cur_lt + lt_debt + bonds
        ic_all = eq_all + tot_debt
        ic_ex_cash = eq_all + tot_debt - cash - tr_fin - cur_nc  # conservative cash-ex (excludes other non-current CDs if any; for Midea we'll also check exact CDs)
        res[yr] = {
            "rev": rev, "tot_rev": tot_rev, "gm": gm, "nm_all": nm_all,
            "np_p": np_p, "ded": ded, "roe_w": g(my, "净资产收益率", yr),
            "nopat": nopat, "ta": ta, "eq_p": eq_p, "eq_all": eq_all, "tl": tl,
            "tot_debt": tot_debt, "ic_all": ic_all, "ic_ex_cash": ic_ex_cash,
            "cash": cash, "tr_fin": tr_fin, "cur_nc": cur_nc
        }
    print(f"\n=== {code} {name} (2020-2025) ===")
    for i, yr in enumerate([2020, 2021, 2022, 2023, 2024, 2025]):
        r = res[yr]
        rp = res[yr - 1]
        avg_ic_all = (r["ic_all"] + rp["ic_all"]) / 2
        avg_ic_ex = (r["ic_ex_cash"] + rp["ic_ex_cash"]) / 2
        roic_all = r["nopat"] / avg_ic_all * 100
        roic_ex = r["nopat"] / avg_ic_ex * 100 if avg_ic_ex > 0 else np.nan
        avg_ta = (r["ta"] + rp["ta"]) / 2
        avg_eq_p = (r["eq_p"] + rp["eq_p"]) / 2
        nm_p = r["np_p"] / r["rev"] * 100
        at = r["rev"] / avg_ta
        em = avg_ta / avg_eq_p
        dar = r["tl"] / r["ta"] * 100
        print(f"{yr}: rev={r['rev']:.1f}, np={r['np_p']:.1f}, ded={r['ded']:.1f}, roe_w={r['roe_w']:.2f}%, roic_ex={roic_ex:.2f}%, roic_all={roic_all:.2f}%, nm_p={nm_p:.2f}%, at={at:.2f}, em={em:.2f}, dar={dar:.1f}%")

calc_company_metrics("000333", "美的集团", "stocks/000333_美的集团/data/")
for c, n in [("000651", "格力电器"), ("600690", "海尔智家"), ("000921", "海信家电")]:
    calc_company_metrics(c, n, "stocks/000333_美的集团/data/peers/")
