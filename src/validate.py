import pandas as pd

MONTH = "2026-05"
EXPECTED_DAYS = 31

GOLDEN = {
    "steps_total":             {"expected": 351324, "tolerance": 100,  "label": "步數",             "fmt": lambda v: f"{int(v):,}"},
    "intensity_minutes_total": {"expected": 1315,   "tolerance": 5,    "label": "熱血時間（分鐘）", "fmt": lambda v: f"{int(v):,}"},
    "active_calories_total":   {"expected": 3133,   "tolerance": 50,   "label": "活動熱量（KCal）", "fmt": lambda v: f"{int(v):,}"},
    "cycling_km":              {"expected": 22.00,  "tolerance": 0.5,  "label": "騎車（KM）",       "fmt": lambda v: f"{float(v):.2f}"},
    "swimming_m":              {"expected": 3700,   "tolerance": 10,   "label": "游泳（M）",         "fmt": lambda v: f"{int(v):,}"},
}


def validate():
    # 讀取 monthly_report.csv
    monthly = pd.read_csv("data/output/monthly_report.csv")
    row = monthly[monthly["month"] == MONTH]
    if row.empty:
        print(f"❌ 找不到 {MONTH} 的月份資料")
        return False

    row = row.iloc[0]

    # 讀取 daily_summary.csv
    daily = pd.read_csv("data/output/daily_summary.csv")
    days_count = len(daily)
    has_negative = (daily[["steps", "intensity_minutes", "active_calories"]] < 0).any().any()

    # 逐欄比對
    results = []
    all_pass = True
    for field, meta in GOLDEN.items():
        actual = row[field]
        expected = meta["expected"]
        diff = actual - expected
        passed = abs(diff) <= meta["tolerance"]
        if not passed:
            all_pass = False
        results.append({
            "label": meta["label"],
            "expected": meta["fmt"](expected),
            "actual": meta["fmt"](actual),
            "diff": f"{diff:+.2f}" if isinstance(diff, float) else f"{int(diff):+,}",
            "result": "✅" if passed else "❌",
            "passed": passed,
            "field": field,
            "actual_raw": actual,
            "expected_raw": expected,
        })

    data_ok = (days_count == EXPECTED_DAYS) and (not has_negative)
    failed_fields = [r for r in results if not r["passed"]]

    # 產生報告
    sep = "=" * 30
    lines = [
        sep,
        f"Garmin Tracker 驗證報告 {MONTH}",
        sep,
        f"{'欄位':<16} | {'預期值':>8} | {'抓取值':>8} | {'差異':>7} | 結果",
        "-" * 60,
    ]
    for r in results:
        lines.append(
            f"{r['label']:<16} | {r['expected']:>8} | {r['actual']:>8} | {r['diff']:>7} | {r['result']}"
        )

    lines.append("")
    lines.append(f"資料完整性：{days_count}/{EXPECTED_DAYS} 天{'✅' if data_ok else '❌'}")
    if has_negative:
        lines.append("  ⚠️  daily_summary.csv 含有負值")

    if all_pass and data_ok:
        conclusion = "✅ 全部通過"
    else:
        n = len(failed_fields) + (0 if data_ok else 1)
        conclusion = f"❌ 有 {n} 個欄位需修正"

    lines.append(f"結論：{conclusion}")
    report = "\n".join(lines)

    with open("data/output/validation_report.txt", "w", encoding="utf-8") as f:
        f.write(report)

    print(report)

    if not all_pass:
        print("\n--- 失敗欄位診斷 ---")
        for r in failed_fields:
            print(f"❌ {r['label']}：預期 {r['expected_raw']}，實際 {r['actual_raw']}，差異 {r['diff']}")
        print("請修正 src/fetch_garmin.py 後重新執行")
        return False

    if not data_ok:
        print(f"\n❌ 資料完整性不通過（{days_count}/{EXPECTED_DAYS} 天）")
        return False

    print("\n🎉 驗證通過！可以進行下一步（第二步：更多資料欄位）")
    return True


if __name__ == "__main__":
    validate()
