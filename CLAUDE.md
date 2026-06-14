# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 指令

```bash
# 環境設定
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 抓取指定月份的 Garmin 資料
python src/fetch_garmin.py --month 2026-06

# 驗證抓取的資料是否符合預期值
python src/validate.py
```

## 架構說明

兩支獨立腳本，無共用模組，除 `argparse` 外不依賴 CLI 框架。

**`src/fetch_garmin.py`** — 主要資料流程：
1. 透過 `garminconnect` 套件用 `.env` 中的帳密登入 Garmin Connect
2. 一次呼叫 `get_activities_by_date` 抓取整月所有活動
3. 逐日呼叫 `get_stats` 抓取步數與強度分鐘，每次呼叫間 `time.sleep(1)` 避免觸發限流
4. 透過 `append_csv()` 寫入三份 CSV，該函式以 key 欄去重，支援重複執行不產生重複資料

**`src/validate.py`** — 黃金值回歸驗證：
- `GOLDEN` dict 定義各欄位的預期值、容許誤差、顯示標籤與格式化函式
- 讀取 `data/output/monthly_report.csv` 並逐欄比對，差異在容許範圍內為通過
- 結果輸出至 `data/output/validation_report.txt`
- 每次驗證新月份前須更新頂部的 `MONTH` 與 `EXPECTED_DAYS` 常數

## 輸出檔案

所有輸出存於 `data/output/`（已在 `.gitignore` 中排除）：

| 檔案 | Key 欄 | 內容 |
|------|--------|------|
| `monthly_report.csv` | `month` | 每月一列：步數、強度分鐘、熱量、騎車 KM、游泳 M |
| `daily_summary.csv` | `date` | 每日一列：步數、強度分鐘、活動熱量 |
| `activity_detail.csv` | `date` | 每筆活動一列：類型、名稱、時長、距離、熱量、平均心率 |

## 強度分鐘計算邏輯

```
intensity_minutes = 中強度分鐘 + 高強度分鐘 × 2
```

依照 WHO 建議（高強度算雙倍），此公式定義於 `fetch_garmin.py`，驗證邏輯修改時需保持一致。
