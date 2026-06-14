import argparse
import calendar
import os
import time
from datetime import date
from collections import defaultdict

import pandas as pd
from dotenv import load_dotenv
from garminconnect import Garmin

load_dotenv()


def get_month_dates(month_str: str) -> list[date]:
    year, month = map(int, month_str.split("-"))
    days_in_month = calendar.monthrange(year, month)[1]
    today = date.today()
    end_day = min(days_in_month, today.day if (year, month) == (today.year, today.month) else days_in_month)
    return [date(year, month, d) for d in range(1, end_day + 1)]


def login() -> Garmin:
    email = os.getenv("GARMIN_EMAIL")
    password = os.getenv("GARMIN_PASSWORD")
    client = Garmin(email=email, password=password, is_cn=False)
    client.login()
    return client


def append_csv(path: str, new_df: pd.DataFrame, key_col: str):
    """Append new rows to CSV, replacing existing rows with same key."""
    if os.path.exists(path):
        existing = pd.read_csv(path)
        existing = existing[~existing[key_col].isin(new_df[key_col])]
        combined = pd.concat([existing, new_df], ignore_index=True)
    else:
        combined = new_df
    combined.to_csv(path, index=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--month", required=True, help="格式：YYYY-MM")
    args = parser.parse_args()

    dates = get_month_dates(args.month)
    month_start = dates[0].isoformat()
    month_end = dates[-1].isoformat()

    print(f"[{args.month}] 抓取 {month_start} ~ {month_end}（{len(dates)} 天）")

    client = login()

    # 一次抓取整月所有活動
    all_activities = client.get_activities_by_date(month_start, month_end)
    time.sleep(1)

    # 按日期分組活動
    acts_by_date: dict[str, list] = defaultdict(list)
    activity_rows = []
    cycling_distance_m = 0
    swimming_distance_m = 0

    for act in all_activities:
        act_date = (act.get("startTimeLocal") or "")[:10]
        activity_type = act.get("activityType", {}).get("typeKey", "") or ""
        acts_by_date[act_date].append(act)

        activity_rows.append({
            "date": act_date,
            "activity_type": activity_type,
            "activity_name": act.get("activityName", ""),
            "duration_min": round((act.get("duration", 0) or 0) / 60, 1),
            "distance_m": int(act.get("distance", 0) or 0),
            "calories": int(act.get("calories", 0) or 0),
            "avg_hr": act.get("averageHR", None),
        })

        if "cycling" in activity_type.lower():
            cycling_distance_m += act.get("distance", 0) or 0
        if "swimming" in activity_type.lower():
            swimming_distance_m += act.get("distance", 0) or 0

    # 逐日抓步數與強度分鐘
    daily_rows = []
    steps_total = 0
    intensity_total = 0
    calories_total = 0

    for d in dates:
        date_str = d.isoformat()

        stats = client.get_stats(date_str)
        time.sleep(1)
        steps = stats.get("totalSteps", 0) or 0
        moderate = stats.get("moderateIntensityMinutes", 0) or 0
        vigorous = stats.get("vigorousIntensityMinutes", 0) or 0
        intensity_minutes = moderate + vigorous * 2

        day_calories = sum(
            a.get("calories", 0) or 0 for a in acts_by_date.get(date_str, [])
        )

        daily_rows.append({
            "date": date_str,
            "steps": int(steps),
            "intensity_minutes": int(intensity_minutes),
            "active_calories": int(day_calories),
        })

        steps_total += steps
        intensity_total += intensity_minutes
        calories_total += day_calories

        print(
            f"[抓取中] {date_str} "
            f"步數:{int(steps):,} "
            f"熱量:{int(day_calories)}KCal"
        )

    cycling_km = round(cycling_distance_m / 1000, 2)
    swimming_m = int(swimming_distance_m)

    os.makedirs("data/output", exist_ok=True)
    append_csv("data/output/daily_summary.csv", pd.DataFrame(daily_rows), "date")
    append_csv("data/output/activity_detail.csv", pd.DataFrame(activity_rows), "date")
    append_csv("data/output/monthly_report.csv", pd.DataFrame([{
        "month": args.month,
        "steps_total": int(steps_total),
        "intensity_minutes_total": int(intensity_total),
        "active_calories_total": int(calories_total),
        "cycling_km": cycling_km,
        "swimming_m": swimming_m,
    }]), "month")

    print(
        f"[完成] 步數:{int(steps_total):,} "
        f"熱血:{int(intensity_total):,}分 "
        f"熱量:{int(calories_total):,}KCal "
        f"騎車:{cycling_km}KM "
        f"游泳:{swimming_m}M"
    )


if __name__ == "__main__":
    main()
