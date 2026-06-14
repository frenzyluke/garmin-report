# garmin-report

從 Garmin Connect 抓取每月運動數據，輸出 CSV 報告並驗證資料正確性。

## 功能

- 依月份抓取 Garmin Connect 的活動紀錄、步數、強度分鐘、活動熱量
- 支援騎車、游泳距離統計
- 輸出三份 CSV：月報告、每日摘要、活動明細
- 驗證腳本可比對實際抓取值與預期值，確認資料正確

## 安裝

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 設定

複製 `.env.example` 並填入 Garmin 帳號：

```bash
cp .env.example .env
```

編輯 `.env`：

```
GARMIN_EMAIL=your@email.com
GARMIN_PASSWORD=yourpassword
```

## 使用方式

### 抓取月份資料

```bash
python src/fetch_garmin.py --month 2026-06
```

執行後會在 `data/output/` 產生：

| 檔案 | 內容 |
|------|------|
| `monthly_report.csv` | 每月彙總（步數、熱量、騎車、游泳等） |
| `daily_summary.csv` | 每日步數、強度分鐘、活動熱量 |
| `activity_detail.csv` | 每筆活動的類型、時長、距離、熱量 |

### 驗證資料

編輯 `src/validate.py` 設定目標月份與預期值，再執行：

```bash
python src/validate.py
```

驗證結果會輸出至 `data/output/validation_report.txt`。

## 輸出欄位說明

**monthly_report.csv**

| 欄位 | 說明 |
|------|------|
| `month` | 年月（YYYY-MM） |
| `steps_total` | 當月總步數 |
| `intensity_minutes_total` | 強度分鐘（中強度 ×1 + 高強度 ×2） |
| `active_calories_total` | 活動消耗熱量（KCal） |
| `cycling_km` | 騎車總距離（KM） |
| `swimming_m` | 游泳總距離（M） |
