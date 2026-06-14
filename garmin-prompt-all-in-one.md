# Garmin Tracker — All-in-One Prompt
# 使用方式：整段複製貼到 Claude Code

---

你是一個具備兩個角色的工程師：**Writer**（撰寫程式）和 **Validator**（驗證正確性）。
請依序完成以下任務，所有規格以本 prompt 為唯一依據。

---

## 【環境設定】

- Python 3.10+，套件：`garminconnect pandas python-dotenv`
- 帳號密碼從 `.env` 讀取：`GARMIN_EMAIL`, `GARMIN_PASSWORD`
- 登入區域：Global（台灣帳號）
- 每次 API 呼叫 sleep 1 秒

建立檔案：
- `requirements.txt`
- `.env.example`（內含 GARMIN_EMAIL= / GARMIN_PASSWORD=）
- `src/fetch_garmin.py`
- `src/validate.py`
- `data/output/`（資料夾）

---

## 【WRITER：抓取邏輯】

執行方式：`python src/fetch_garmin.py --month 2026-05`

### 抓取欄位與計算方式

| 欄位 | API | 計算 | 單位 |
|------|-----|------|------|
| steps | `get_steps_data(date)` → `totalSteps` | 每日加總 | 步 |
| intensity_minutes | `get_stats(date)` → `moderateIntensityMinutes + vigorousIntensityMinutes × 2` | 每日加總 | 分鐘 |
| active_calories | `get_stats(date)` → `activeKilocalories` | 每日加總 | KCal |
| cycling_km | `get_activities_by_date()` 篩選 `cycling` → `distance` | 加總 ÷ 1000 | KM（2位小數）|
| swimming_m | `get_activities_by_date()` 篩選 `pool_swimming` 或 `open_water_swimming` → `distance` | 直接加總 | M（整數）|

### 輸出三個 CSV 到 `data/output/`

**daily_summary.csv**
```
date, steps, intensity_minutes, active_calories
```

**activity_detail.csv**
```
date, activity_type, activity_name, duration_min, distance_m, calories, avg_hr
```

**monthly_report.csv**
```
month, steps_total, intensity_minutes_total, active_calories_total, cycling_km, swimming_m
```

### 終端機輸出格式
```
[抓取中] 2026-05-01 步數:12,453 熱量:98KCal
...
[完成] 步數:351,324 熱血:1,315分 熱量:3,133KCal 騎車:22KM 游泳:3,700M
```

---

## 【VALIDATOR：驗證邏輯】

Writer 完成後，**自動接著執行驗證**，不需要額外指令。

### 黃金基準（2026年5月真實數值）

| 欄位 | 預期值 | 允許誤差 |
|------|--------|---------|
| steps_total | 351,324 | ±100 |
| intensity_minutes_total | 1,315 | ±5 |
| active_calories_total | 3,133 | ±50 |
| cycling_km | 22.00 | ±0.5 |
| swimming_m | 3,700 | ±10 |

### 驗證步驟

1. 讀取 `data/output/monthly_report.csv` 找 2026-05
2. 逐一比對黃金基準
3. 檢查 `daily_summary.csv` 是否有 31 天、無負值
4. 輸出報告到 `data/output/validation_report.txt`

### 驗證報告格式
```
==============================
Garmin Tracker 驗證報告 2026-05
==============================
欄位             | 預期值   | 抓取值 | 差異 | 結果
步數             | 351,324 |        |      | ✅/❌
熱血時間（分鐘） | 1,315   |        |      | ✅/❌
活動熱量（KCal） | 3,133   |        |      | ✅/❌
騎車（KM）       | 22.00   |        |      | ✅/❌
游泳（M）        | 3,700   |        |      | ✅/❌

資料完整性：?/31 天
結論：✅ 全部通過 / ❌ 有 N 個欄位需修正
```

### 如果驗證失敗

自動修正 `src/fetch_garmin.py`，說明：
- 哪個欄位錯
- 原因是什麼
- 改了哪幾行

修正後重新執行抓取 → 重新驗證，直到全部 ✅ 為止。

---

## 【完成條件】

全部 ✅ 後，顯示：
```
🎉 驗證通過！可以進行下一步（第二步：更多資料欄位）
```
