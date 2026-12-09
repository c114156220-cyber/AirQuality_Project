
import pandas as pd
from pathlib import Path

# 1. 讀取 PM2.5 資料
pm25 = pd.read_csv(
    "data/pm25_history.csv",
    parse_dates=["monitordate"]
)

print("========================")
print("PM2.5 資料檢查")
print("========================")

print("總資料筆數：", len(pm25))
print("測站數量：", pm25["siteid"].nunique())
print("日期數量：", pm25["monitordate"].nunique())

# 2. 檢查重複資料
print(
    "重複資料筆數：",
    pm25.duplicated(
        subset=["siteid", "monitordate"]
    ).sum()
)

# 3. 統計各測站資料筆數
print("各測站資料筆數：")

print(
    pm25.groupby(
        ["siteid", "sitename"]
    ).size()
)

# 4. 讀取逐時氣象資料
weather = pd.read_csv(
    "data/weather_hourly.csv"
)

print("========================")
print("逐時氣象資料檢查")
print("========================")

print("總資料筆數：", len(weather))
print("測站數量：", weather["station_id"].nunique())

print(
    "重複資料筆數：",
    weather.duplicated(
        subset=["station_id", "time"]
    ).sum()
)

print("各欄位缺失值：")
print(weather.isnull().sum())

# 5. 檢查歷史氣象資料
print("========================")
print("歷史氣象資料檢查")
print("========================")

folder = Path("data/weather_yearly")

total = 0
all_dates = []

for file in sorted(folder.glob("*.csv")):

    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        comment="*",
        skipinitialspace=True
    )

    total += len(df)

    dates = pd.to_datetime(
        df["yyyymmdd"].astype(str),
        format="%Y%m%d",
        errors="coerce"
    )

    all_dates.extend(dates.dropna().tolist())

    print("檔案：", file.name)
    print("資料筆數：", len(df))
    print("最早日期：", dates.min())
    print("最新日期：", dates.max())
    print("無法辨識的日期：", dates.isnull().sum())
    print("資料欄位：", df.columns.tolist())
    print("------------------------")

print("歷史氣象總資料筆數：", total)

# 6. 檢查歷史氣象缺少哪些日期
expected_dates = pd.date_range(
    "2022-01-01",
    "2025-12-31"
)

missing_dates = expected_dates.difference(
    pd.DatetimeIndex(all_dates)
)

print("歷史氣象缺少日期數量：", len(missing_dates))
print("缺少的日期：")
print(missing_dates)


# 7. 檢查 PM2.5 缺少的日期
print("========================")
print("PM2.5 日期完整性檢查")
print("========================")

expected_dates = pd.date_range(
    "2022-01-01",
    "2026-12-07"
)

actual_dates = pd.DatetimeIndex(
    pm25["monitordate"].drop_duplicates()
)

missing_dates = expected_dates.difference(actual_dates)

print("理論日期數量：", len(expected_dates))
print("實際日期數量：", len(actual_dates))
print("缺少日期數量：", len(missing_dates))

print("缺少的日期：")
print(missing_dates)

# 8. 計算資料覆蓋率
expected_count = len(expected_dates) * 12
actual_count = len(pm25)

coverage = actual_count / expected_count * 100

print("理論資料筆數：", expected_count)
print("實際資料筆數：", actual_count)
print("資料筆數差額：", expected_count - actual_count)
print("資料覆蓋率：", round(coverage, 2), "%")