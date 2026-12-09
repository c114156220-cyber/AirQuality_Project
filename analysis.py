
import pandas as pd
import sqlite3
from pathlib import Path


class DataAnalyzer:

    def __init__(self):
        # 專案根目錄
        self.base_dir = Path(__file__).resolve().parent

        # 資料及資料庫資料夾
        self.data_dir = self.base_dir / "data"
        self.database_dir = self.base_dir / "database"

        # 研究日期範圍
        self.start_date = "2022-01-01"
        self.end_date = "2026-12-07"

        # 氣象測站代碼
        self.station_id = "467441"

        # 高雄市空氣品質測站
        self.pm25_stations = [
            47, 48, 49, 50, 51, 52,
            53, 54, 56, 57, 58, 71
        ]

        # SQLite 資料庫位置
        self.db_path = self.database_dir / "air_quality.db"

        # 確保資料夾存在
        self.data_dir.mkdir(exist_ok=True)
        self.database_dir.mkdir(exist_ok=True)

        print("資料分析模組初始化成功")

    # 讀取 PM2.5 原始資料
    def load_pm25(self):
        file_path = self.data_dir / "pm25_history.csv"

        # 檢查檔案是否存在
        if not file_path.exists():
            print("找不到 PM2.5 資料檔案")
            return None

        # 使用 Pandas 讀取 CSV
        df = pd.read_csv(file_path, encoding="utf-8-sig")

        print("PM2.5 資料讀取成功")
        print("原始資料筆數：", len(df))

        return df


    # PM2.5 資料清理
    def clean_pm25(self, df):

        # 複製資料，避免修改原始資料
        df = df.copy()

        # 轉換日期格式
        df["monitordate"] = pd.to_datetime(
            df["monitordate"],
            errors="coerce"
        )

        # 轉換濃度為數值
        df["concentration"] = pd.to_numeric(
            df["concentration"],
            errors="coerce"
        )

        print("\nPM2.5 資料型態轉換完成")

        print("\n轉換後的資料型態：")
        print(df.dtypes)

        print("\n無效日期數量：")
        print(df["monitordate"].isnull().sum())

        print("\n缺失濃度數量：")
        print(df["concentration"].isnull().sum())


        # 檢查負數濃度
        negative_count = (df["concentration"] < 0).sum()

        print("\n負數濃度數量：", negative_count)

        # 將負數濃度設為缺失值
        df.loc[df["concentration"] < 0, "concentration"] = float("nan")

        # 記錄清理前筆數
        before_count = len(df)

        # 移除缺少日期或濃度的資料
        df = df.dropna(
            subset=["monitordate", "concentration"]
        )

        # 顯示清理結果
        print("\nPM2.5 無效資料清理完成")
        print("清理前筆數：", before_count)
        print("清理後筆數：", len(df))
        print("移除筆數：", before_count - len(df))
        print("剩餘缺失濃度：", df["concentration"].isnull().sum())
        print("剩餘負數濃度：", (df["concentration"] < 0).sum())
        print("保留零濃度筆數：", (df["concentration"] == 0).sum())

        
        # 記錄篩選前筆數
        before_filter = len(df)

        # 高雄市指定測站
        # 篩選研究地區、測站及日期
        df = df[
            (df["county"] == "高雄市") &
            (df["siteid"].isin(self.pm25_stations)) &
            (df["monitordate"] >= pd.Timestamp(self.start_date)) &
            (df["monitordate"] <= pd.Timestamp(self.end_date))
        ]

        print("\n研究範圍檢查")
        print("不符合研究範圍筆數：", before_filter - len(df))

        # 檢查重複資料
        duplicate_count = df.duplicated(
            subset=["siteid", "monitordate"]
        ).sum()

        print("重複資料筆數：", duplicate_count)

        # 移除重複資料
        df = df.drop_duplicates(
            subset=["siteid", "monitordate"]
        )

        # 依照日期及測站排序
        df = df.sort_values(
            by=["monitordate", "siteid"]
        ).reset_index(drop=True)

        # 顯示最終清理結果
        print("\nPM2.5 資料清理結果")
        print("最終資料筆數：", len(df))
        print("測站數量：", df["siteid"].nunique())
        print("最早日期：", df["monitordate"].min())
        print("最新日期：", df["monitordate"].max())

        return df

    # 每日 PM2.5 統計
    def calculate_daily_pm25(self, df):

        # 依照日期進行分組統計
        daily = df.groupby("monitordate").agg(
            pm25=("concentration", "mean"),
            station_count=("siteid", "nunique")
        ).reset_index()

        # 統一日期欄位名稱
        daily = daily.rename(
            columns={"monitordate": "date"}
        )

        # 依照日期排序
        daily = daily.sort_values("date").reset_index(drop=True)

        # 顯示統計結果
        print("\n每日 PM2.5 統計完成")
        print("每日資料筆數：", len(daily))

        print("\n每日資料前五筆：")
        print(daily.head())

        print("\n最少有效測站數：", daily["station_count"].min())
        print("最多有效測站數：", daily["station_count"].max())

        # 儲存每日統計資料
        output_path = self.data_dir / "pm25_daily.csv"
        daily.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        print("\n已儲存：", output_path)

        return daily


    # 各測站 PM2.5 統計
    def calculate_station_pm25(self, df):

        # 依照測站代碼及名稱分組
        station = df.groupby(
            ["siteid", "sitename"]
        ).agg(
            pm25=("concentration", "mean"),
            min_pm25=("concentration", "min"),
            max_pm25=("concentration", "max"),
            record_count=("concentration", "count")
        ).reset_index()

        # 依照平均濃度由高至低排序
        station = station.sort_values(
            "pm25", ascending=False
        ).reset_index(drop=True)

        # 顯示統計結果
        print("\n各測站 PM2.5 統計完成")
        print("測站數量：", len(station))
        print(station.to_string(index=False))

        print("\n有效觀測總筆數：",
              station["record_count"].sum())

        # 輸出各測站統計 CSV
        output_path = self.data_dir / "station_statistics.csv"

        station.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        print("\n各測站統計資料輸出完成")
        print("輸出位置：", output_path)

        return station



    # 讀取歷史氣象資料
    def load_weather_yearly(self):

        # 建立空清單
        weather_list = []

        # 逐年讀取 CSV
        for year in range(2022, 2026):

            file_path = self.data_dir / "weather_yearly" / f"{year}.csv"
            df = pd.read_csv(
                file_path,
                encoding="utf-8-sig",
                comment="*",
                skipinitialspace=True
            )

            print(f"{year} 年氣象資料筆數：", len(df))

            weather_list.append(df)

        # 合併四個年度的資料
        weather = pd.concat(
            weather_list,
            ignore_index=True
        )

        print("\n歷史氣象資料讀取完成")
        print("歷史氣象總筆數：", len(weather))

        print("\n歷史氣象資料前五筆：")
        print(weather.head())

        print("\n資料欄位：")
        print(weather.columns.tolist())

        print("\n資料型態：")
        print(weather.dtypes)

        return weather


    # 歷史氣象資料清理
    def clean_weather_yearly(self, df):

        df = df.copy()

        # 統一欄位名稱
        df = df.rename(columns={
            "# stno": "station_id",
            "yyyymmdd": "date",
            "TX01": "temperature",
            "RH01": "humidity",
            "WD01": "wind_speed",
            "WD02": "wind_direction",
            "PP01": "rainfall"
        })

        # 轉換測站代碼
        df["station_id"] = df["station_id"].astype(str)

        # 轉換日期格式
        df["date"] = pd.to_datetime(
            df["date"].astype(str),
            format="%Y%m%d",
            errors="coerce"
        )

        # 檢查氣象數值
        columns = [
            "temperature",
            "humidity",
            "wind_speed",
            "wind_direction",
            "rainfall"
        ]

        for col in columns:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            )

        print("\n歷史氣象欄位轉換完成")
        print(df.head())

        print("\n資料型態：")
        print(df.dtypes)

        print("\n各欄位缺失值數量：")
        print(df.isnull().sum())

        print("\n氣象數值統計：")
        print(df[columns].describe())

        print("\n負數氣象數值數量：")
        print((df[columns] < 0).sum())

        print("\n氣象測站代碼：")
        print(df["station_id"].unique())

        print("\n最早日期：", df["date"].min())
        print("最新日期：", df["date"].max())

        
        # 檢查負數降雨量的種類及筆數
        negative_rainfall = df.loc[
            df["rainfall"] < 0, "rainfall"
        ]

        print("\n負數降雨量種類及出現次數：")
        print(negative_rainfall.value_counts().sort_index())

        # 檢查零降雨量筆數
        print("\n零降雨量筆數：",
              (df["rainfall"] == 0).sum())

        # 檢查正數降雨量筆數
        print("正數降雨量筆數：",
              (df["rainfall"] > 0).sum())

        # 檢查重複日期
        print("\n重複日期筆數：",
              df.duplicated(subset=["date"]).sum())

        # 檢查目前資料筆數
        print("目前歷史氣象資料筆數：", len(df))


        # 記錄微量降雨筆數
        trace_count = (df["rainfall"] == -9.8).sum()

        # 將雨跡標記轉換為 0 mm
        df.loc[df["rainfall"] == -9.8, "rainfall"] = 0.0

        # 其他負數降雨量設為缺失值
        df.loc[df["rainfall"] < 0, "rainfall"] = float("nan")

        # 處理超出有效範圍的濕度
        df.loc[
            (df["humidity"] < 0) |
            (df["humidity"] > 100),
            "humidity"
        ] = float("nan")

        # 處理負數風速
        df.loc[df["wind_speed"] < 0, "wind_speed"] = float("nan")

        # 記錄清理前資料筆數
        before_count = len(df)

        # 篩選指定氣象測站
        df = df[df["station_id"] == self.station_id].copy()

        # 移除無效日期
        df = df.dropna(subset=["date"])

        # 檢查重複資料
        duplicate_count = df.duplicated(
            subset=["station_id", "date"]
        ).sum()

        # 移除重複資料
        df = df.drop_duplicates(
            subset=["station_id", "date"]
        )

        print("\n歷史氣象資料完整性檢查")
        print("指定測站：", self.station_id)
        print("清理前筆數：", before_count)
        print("重複資料筆數：", duplicate_count)
        print("清理後筆數：", len(df))
        print("移除資料筆數：", before_count - len(df))

        # 記錄清理前資料筆數
        before_count = len(df)

        # 篩選指定氣象測站
        df = df[df["station_id"] == self.station_id].copy()

        # 移除無效日期
        df = df.dropna(subset=["date"])

        # 檢查重複資料
        duplicate_count = df.duplicated(
            subset=["station_id", "date"]
        ).sum()

        # 移除重複資料
        df = df.drop_duplicates(
            subset=["station_id", "date"]
        )

        print("\n歷史氣象資料完整性檢查")
        print("指定測站：", self.station_id)
        print("清理前筆數：", before_count)
        print("重複資料筆數：", duplicate_count)
        print("清理後筆數：", len(df))
        print("移除資料筆數：", before_count - len(df))
        # 依照日期排序
        df = df.sort_values("date").reset_index(drop=True)

        # 顯示清理結果
        print("\n歷史氣象資料清理完成")
        print("微量降雨轉換筆數：", trace_count)
        print("清理後資料筆數：", len(df))
        print("剩餘負數降雨量：", (df["rainfall"] < 0).sum())
        print("零降雨量筆數：", (df["rainfall"] == 0).sum())
        print("正數降雨量筆數：", (df["rainfall"] > 0).sum())

        print("\n清理後各欄位缺失值：")
        print(df.isnull().sum())

        print("\n清理後氣象數值統計：")
        print(df[columns].describe())

        return df
    

    # 讀取逐時氣象資料
    def load_weather_hourly(self):

        file_path = self.data_dir / "weather_hourly.csv"

        # 檢查檔案是否存在
        if not file_path.exists():
            print("找不到逐時氣象資料檔案")
            return None

        # 讀取 CSV
        df = pd.read_csv(
            file_path,
            encoding="utf-8-sig"
        )

        print("\n逐時氣象資料讀取成功")
        print("原始資料筆數：", len(df))

        print("\n逐時氣象資料前五筆：")
        print(df.head())

        print("\n資料欄位：")
        print(df.columns.tolist())

        print("\n資料型態：")
        print(df.dtypes)

        print("\n各欄位缺失值數量：")
        print(df.isnull().sum())

        print("\n氣象測站代碼：")
        print(df["station_id"].unique())

        print("\n最早觀測時間：", df["time"].min())
        print("最新觀測時間：", df["time"].max())

        return df


    # 逐時氣象資料清理
    def clean_weather_hourly(self, df):

        # 複製資料，避免修改原始資料
        df = df.copy()

        # 統一測站代碼型態
        df["station_id"] = df["station_id"].astype(str)

        # 轉換觀測時間並保留台灣時區
        df["time"] = pd.to_datetime(
            df["time"],
            errors="coerce",
            utc=True
        ).dt.tz_convert("Asia/Taipei")

        # 記錄微量降雨筆數
        trace_count = (df["rainfall"] == "T").sum()

        # 暫依專題清理規則將微量降雨轉為 0 mm
        df.loc[df["rainfall"] == "T", "rainfall"] = "0.0"

        print("\n微量降雨轉換筆數：", trace_count)
        # 需要轉換的氣象欄位

        columns = [
            "temperature",
            "humidity",
            "wind_speed",
            "rainfall"
        ]

        for col in columns:

            # 轉換為數值
            numeric = pd.to_numeric(
                df[col], errors="coerce"
            )

            # 檢查無法轉換的原始數值
            invalid = df.loc[
                numeric.isnull() & df[col].notna(),
                col
            ]

            print(f"\n{col} 無法轉換的數值：")
            print(invalid.value_counts())

            df[col] = numeric

        print("\n逐時氣象資料型態轉換完成")
        print(df.dtypes)

        print("\n各欄位缺失值數量：")
        print(df.isnull().sum())

        print("\n氣象數值統計：")
        print(df[columns].describe())

        print("\n負數氣象數值數量：")
        print((df[columns] < 0).sum())

        print("\n重複觀測紀錄數量：")
        print(df.duplicated(
            subset=["station_id", "time"]
        ).sum())

        print("\n最早觀測時間：", df["time"].min())
        print("最新觀測時間：", df["time"].max())

        print("目前資料筆數：", len(df))


        # 記錄負數降雨量筆數
        negative_rainfall = (df["rainfall"] < 0).sum()

        # 負數降雨量設為缺失值
        df.loc[df["rainfall"] < 0, "rainfall"] = float("nan")

        # 處理超出有效範圍的濕度
        df.loc[
            (df["humidity"] < 0) |
            (df["humidity"] > 100),
            "humidity"
        ] = float("nan")

        # 處理負數風速
        df.loc[
            df["wind_speed"] < 0,
            "wind_speed"
        ] = float("nan")


        # 記錄清理前資料筆數
        before_count = len(df)

        # 篩選指定氣象測站
        df = df[df["station_id"] == self.station_id].copy()

        # 移除無效觀測時間
        df = df.dropna(subset=["time"])

        # 檢查重複觀測資料
        duplicate_count = df.duplicated(
            subset=["station_id", "time"]
        ).sum()

        # 移除重複觀測資料
        df = df.drop_duplicates(
            subset=["station_id", "time"]
        )

        print("\n逐時氣象資料完整性檢查")
        print("指定測站：", self.station_id)
        print("清理前筆數：", before_count)
        print("重複觀測筆數：", duplicate_count)
        print("清理後筆數：", len(df))
        print("移除資料筆數：", before_count - len(df))
        # 依照觀測時間排序
        df = df.sort_values("time").reset_index(drop=True)

        # 顯示最終清理結果
        print("\n逐時氣象資料清理完成")
        print("微量降雨轉換筆數：", trace_count)
        print("負數降雨處理筆數：", negative_rainfall)
        print("清理後資料筆數：", len(df))

        print("\n清理後各欄位缺失值：")
        print(df.isnull().sum())

        print("\n剩餘負數降雨量：",
              (df["rainfall"] < 0).sum())

        print("\n清理後氣象數值統計：")
        print(df[columns].describe())

        return df


    # 逐時氣象轉換為每日資料
    def calculate_daily_weather(self, df):

        df = df.copy()

        # 暫時依照台灣當地日曆日期分組
        df["date"] = df["time"].dt.tz_localize(None).dt.normalize()

        # 依照日期進行統計
        daily = df.groupby("date").agg(
            temperature=("temperature", "mean"),
            humidity=("humidity", "mean"),
            wind_speed=("wind_speed", "mean"),
            rainfall=("rainfall", "sum"),
            hour_count=("time", "count"),
            temperature_count=("temperature", "count"),
            humidity_count=("humidity", "count"),
            wind_speed_count=("wind_speed", "count"),
            rainfall_count=("rainfall", "count")
        ).reset_index()

        # 有效觀測時數不足時設為缺失值
        daily.loc[
            daily["temperature_count"] < 18,
            "temperature"
        ] = float("nan")

        daily.loc[
            daily["humidity_count"] < 18,
            "humidity"
        ] = float("nan")

        daily.loc[
            daily["wind_speed_count"] < 18,
            "wind_speed"
        ] = float("nan")

        daily.loc[
            daily["rainfall_count"] < 24,
            "rainfall"
        ] = float("nan")

        # 依照日期排序
        daily = daily.sort_values("date").reset_index(drop=True)

        print("\n每日氣象統計完成")
        print("每日資料筆數：", len(daily))

        print("\n每日氣象資料前五筆：")
        print(daily.head().to_string(index=False))

        print("\n每日氣象資料最後五筆：")
        print(daily.tail().to_string(index=False))

        print("\n每日觀測時數分布：")
        print(daily["hour_count"].value_counts().sort_index())

        print("\n觀測時數不足 24 小時的日期：")
        print(daily.loc[
            daily["hour_count"] < 24,
            ["date", "hour_count"]
        ])

        print("\n每日氣象資料缺失值：")
        print(daily.isnull().sum())

        print("\n最早日期：", daily["date"].min())
        print("最新日期：", daily["date"].max())

        # 檢查每日降雨量缺失的日期
        print("\n每日降雨量缺失紀錄：")

        print(
            daily.loc[
                daily["rainfall"].isnull(),
                ["date", "hour_count", "rainfall_count"]
            ].to_string(index=False)
        )

        # 檢查風速觀測不足 24 小時的日期
        print("\n風速觀測不足 24 小時的日期：")

        print(
            daily.loc[
                daily["wind_speed_count"] < 24,
                ["date", "hour_count", "wind_speed_count"]
            ].to_string(index=False)
        )
        return daily
        

    # 比較歷史與近期氣象資料
    def compare_weather_overlap(self, yearly, daily):

        # 需要比較的氣象欄位
        columns = [
            "date",
            "temperature",
            "humidity",
            "wind_speed",
            "rainfall"
        ]

        # 找出兩份資料共同擁有的日期
        overlap = pd.merge(
            yearly[columns],
            daily[columns],
            on="date",
            how="inner",
            suffixes=("_yearly", "_hourly")
        )

        print("\n氣象資料重疊日期檢查")
        print("重疊日期筆數：", len(overlap))
        print("最早重疊日期：", overlap["date"].min())
        print("最新重疊日期：", overlap["date"].max())

        # 計算兩份資料的絕對差異
        for col in columns[1:]:

            difference = (
                overlap[col + "_yearly"] -
                overlap[col + "_hourly"]
            ).abs()

            print(f"\n{col} 差異統計：")
            print("有效比較筆數：", difference.count())
            print("平均絕對差異：", difference.mean())
            print("最大絕對差異：", difference.max())

        print("\n重疊資料前五筆：")
        print(overlap.head().to_string(index=False))

        return overlap


    # 整合歷史與近期每日氣象資料
    def combine_weather_data(self, yearly, daily):

        # 統一氣象資料欄位
        columns = [
            "date",
            "temperature",
            "humidity",
            "wind_speed",
            "rainfall"
        ]

        # 保留 2022～2025 年歷史氣象資料
        historical = yearly.loc[
            (yearly["date"] >= pd.Timestamp(self.start_date)) &
            (yearly["date"] < pd.Timestamp("2026-01-01")),
            columns
        ].copy()

        # 保留 2026 年研究範圍內的氣象資料
        recent = daily.loc[
            (daily["date"] >= pd.Timestamp("2026-01-01")) &
            (daily["date"] <= pd.Timestamp(self.end_date)),
            columns
        ].copy()

        # 合併兩份氣象資料
        weather = pd.concat(
            [historical, recent],
            ignore_index=True
        )

        # 依照日期排序
        weather = weather.sort_values(
            "date"
        ).reset_index(drop=True)

        # 檢查重複日期
        duplicate_count = weather.duplicated(
            subset=["date"]
        ).sum()

        # 檢查研究期間缺少的日期
        expected_dates = pd.date_range(
            self.start_date,
            self.end_date
        )

        missing_dates = expected_dates.difference(
            weather["date"]
        )

        # 顯示整合結果
        print("\n每日氣象資料整合完成")
        print("歷史氣象資料筆數：", len(historical))
        print("近期氣象資料筆數：", len(recent))
        print("整合後資料筆數：", len(weather))
        print("重複日期筆數：", duplicate_count)

        print("\n最早日期：", weather["date"].min())
        print("最新日期：", weather["date"].max())

        print("\n缺少日期數量：", len(missing_dates))
        print(missing_dates)

        print("\n各欄位缺失值數量：")
        print(weather.isnull().sum())

        print("\n整合資料前五筆：")
        print(weather.head())

        print("\n整合資料最後五筆：")
        print(weather.tail())

        return weather


    # 合併每日 PM2.5 與每日氣象資料
    def merge_data(self, daily_data, combined_weather):

        pm25 = daily_data.copy()
        weather = combined_weather.copy()

        # 統一日期格式
        pm25["date"] = pd.to_datetime(pm25["date"])
        weather["date"] = pd.to_datetime(weather["date"])

        print("\n===== 資料合併 =====")
        print("PM2.5 資料筆數：", len(pm25))
        print("氣象資料筆數：", len(weather))

        # 依照日期進行資料合併
        merged = pd.merge(
            pm25,
            weather,
            on="date",
            how="inner",
            validate="one_to_one"
        )

        # 新增年份及月份
        merged["year"] = merged["date"].dt.year
        merged["month"] = merged["date"].dt.month

        # 季節分類
        merged["season"] = merged["month"].apply(
            lambda m:
            "春季" if m in [3, 4, 5] else
            "夏季" if m in [6, 7, 8] else
            "秋季" if m in [9, 10, 11] else
            "冬季"
        )

        # 依照日期排序
        merged = merged.sort_values("date")
        merged = merged.reset_index(drop=True)

        # 輸出整合資料
        output_path = self.data_dir / "merged_data.csv"

        merged.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig",
            date_format="%Y-%m-%d"
        )

        print("合併後資料筆數：", len(merged))
        print("各欄位缺失值數量：")
        print(merged.isnull().sum())

        print("資料合併完成")
        print("輸出位置：", output_path)

        return merged


    # 年度 PM2.5 統計分析
    def analyze_yearly(self, daily_data):

        df = daily_data.copy()

        # 轉換日期格式
        df["date"] = pd.to_datetime(df["date"])

        # 取得年份
        df["year"] = df["date"].dt.year

        # 依照年份進行分組統計
        yearly = df.groupby("year").agg(
            mean_pm25=("pm25", "mean"),
            max_pm25=("pm25", "max"),
            min_pm25=("pm25", "min"),
            median_pm25=("pm25", "median"),
            std_pm25=("pm25", "std"),
            valid_days=("pm25", "count")
        ).reset_index()

        # 數值保留小數點後兩位
        yearly = yearly.round(2)

        print("\n===== 年度 PM2.5 統計 =====")
        print(yearly.to_string(index=False))

        # 輸出 CSV
        output_path = self.data_dir / "yearly_statistics.csv"

        yearly.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        print("年度統計分析完成")
        print("輸出位置：", output_path)
        print("注意：2026 年資料僅統計至 12 月 7 日")

        return yearly

    
    # 月份 PM2.5 統計分析
    def analyze_monthly(self, daily_data):

        df = daily_data.copy()

        df["date"] = pd.to_datetime(df["date"])
        df["month"] = df["date"].dt.month

        monthly = df.groupby("month").agg(
            mean_pm25=("pm25", "mean"),
            max_pm25=("pm25", "max"),
            min_pm25=("pm25", "min"),
            median_pm25=("pm25", "median"),
            std_pm25=("pm25", "std"),
            valid_days=("pm25", "count")
        ).reset_index()

        monthly = monthly.round(2)

        print("\n===== 月份 PM2.5 統計 =====")
        print(monthly.to_string(index=False))

        output_path = self.data_dir / "monthly_statistics.csv"

        monthly.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        print("月份統計分析完成")
        print("輸出位置：", output_path)

        return monthly


    # 季節 PM2.5 統計分析
    def analyze_seasonal(self, daily_data):

        df = daily_data.copy()

        # 轉換日期格式
        df["date"] = pd.to_datetime(df["date"])

        # 取得月份
        df["month"] = df["date"].dt.month

        # 使用 lambda 進行季節分類
        df["season"] = df["month"].apply(
            lambda m:
            "春季" if m in [3, 4, 5] else
            "夏季" if m in [6, 7, 8] else
            "秋季" if m in [9, 10, 11] else
            "冬季"
        )

        # 設定季節排序
        df["season"] = pd.Categorical(
            df["season"],
            categories=["春季", "夏季", "秋季", "冬季"],
            ordered=True
        )

        # 依照季節進行統計
        seasonal = df.groupby(
            "season", observed=True
        ).agg(
            mean_pm25=("pm25", "mean"),
            max_pm25=("pm25", "max"),
            min_pm25=("pm25", "min"),
            median_pm25=("pm25", "median"),
            std_pm25=("pm25", "std"),
            valid_days=("pm25", "count")
        ).reset_index()

        seasonal = seasonal.round(2)

        print("\n===== 季節 PM2.5 統計 =====")
        print(seasonal.to_string(index=False))

        # 輸出 CSV
        output_path = self.data_dir / "seasonal_statistics.csv"

        seasonal.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        print("季節統計分析完成")
        print("輸出位置：", output_path)

        return seasonal

    
    # 氣象因素相關性分析
    def analyze_correlation(self, merged_data):

        df = merged_data.copy()

        # 選擇需要分析的數值欄位
        columns = [
            "pm25",
            "temperature",
            "humidity",
            "wind_speed",
            "rainfall"
        ]

        # 計算 Pearson 相關係數
        correlation = df[columns].corr(
            method="pearson"
        )

        print("\n===== 氣象因素相關性分析 =====")
        print(correlation.round(4))

        # 取得各氣象因素與 PM2.5 的相關係數
        pm25_correlation = correlation["pm25"].drop("pm25")

        print("\n各氣象因素與 PM2.5 的相關係數：")
        print(pm25_correlation.round(4))

        # 顯示各因素的有效比較筆數
        print("\n有效比較筆數：")

        for col in columns[1:]:
            valid_count = df[["pm25", col]].dropna().shape[0]
            print(f"{col}：{valid_count}")

        # 輸出相關係數矩陣
        output_path = self.data_dir / "correlation_matrix.csv"

        correlation.to_csv(
            output_path,
            encoding="utf-8-sig",
            index_label="variable"
        )

        print("\n相關性分析完成")
        print("輸出位置：", output_path)

        return correlation

    
    # 降雨日與非降雨日比較
    def analyze_rainfall(self, merged_data):

        df = merged_data.copy()

        # 排除缺失降雨量及 PM2.5 資料
        df = df.dropna(
            subset=["rainfall", "pm25"]
        ).copy()

        # 使用 lambda 分類
        df["rain_type"] = df["rainfall"].apply(
            lambda x: "降雨日" if x > 0 else "非降雨日"
        )

        # 依照降雨類型進行統計
        rainfall_stats = df.groupby("rain_type").agg(
            mean_pm25=("pm25", "mean"),
            max_pm25=("pm25", "max"),
            min_pm25=("pm25", "min"),
            median_pm25=("pm25", "median"),
            std_pm25=("pm25", "std"),
            valid_days=("pm25", "count")
        ).reset_index()

        rainfall_stats = rainfall_stats.round(2)

        print("\n===== 降雨日與非降雨日比較 =====")
        print(rainfall_stats.to_string(index=False))

        print("\n有效分析筆數：", len(df))
        print("排除資料筆數：", len(merged_data) - len(df))

        # 輸出 CSV
        output_path = self.data_dir / "rainfall_statistics.csv"

        rainfall_stats.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        print("降雨比較分析完成")
        print("輸出位置：", output_path)

        return rainfall_stats

    
    # PM2.5 移動平均趨勢預測
    def predict_pm25(self, daily_data):

        df = daily_data.copy()

        # 統一日期格式
        df["date"] = pd.to_datetime(df["date"])

        # 依日期排序
        df = df.sort_values("date")

        # 補齊日期，避免缺少日期影響移動平均
        df = df.set_index("date").asfreq("D")
        df = df.reset_index()

        # 計算 7 日移動平均
        df["moving_average_7"] = (
            df["pm25"].rolling(
                window=7,
                min_periods=7
            ).mean()
        )

        # 使用前七天資料預測當日濃度
        df["predicted_pm25"] = (
            df["moving_average_7"].shift(1)
        )

        # 計算預測誤差
        df["error"] = (
            df["pm25"] - df["predicted_pm25"]
        )

        # 排除無法比較的資料
        valid = df.dropna(
            subset=["pm25", "predicted_pm25"]
        )

        # 平均絕對誤差 MAE
        mae = valid["error"].abs().mean()

        # 均方根誤差 RMSE
        rmse = (
            (valid["error"] ** 2).mean()
        ) ** 0.5

        # 預測下一天
        next_date = (
            df["date"].max() + pd.Timedelta(days=1)
        )

        next_prediction = df["moving_average_7"].iloc[-1]

        print("\n===== PM2.5 趨勢預測 =====")
        print("預測方法：7 日移動平均")
        print("有效比較筆數：", len(valid))
        print("MAE：", round(mae, 2))
        print("RMSE：", round(rmse, 2))

        print("\n預測日期：", next_date.strftime("%Y-%m-%d"))
        print("預測 PM2.5：", round(next_prediction, 2))

        print("\n最近十筆預測結果：")
        print(df.tail(10).to_string(index=False))

        # 輸出預測資料
        output_path = self.data_dir / "pm25_prediction.csv"

        df.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig",
            date_format="%Y-%m-%d"
        )

        print("趨勢預測分析完成")
        print("輸出位置：", output_path)

        return df
        # 建立 SQLite3 資料庫
    def save_to_database(
        self,
        clean_data,
        daily_data,
        combined_weather,
        merged_data
    ):

        # 建立資料庫連線
        with sqlite3.connect(self.db_path) as conn:

            # 各測站 PM2.5 資料
            clean_data.to_sql(
                "pm25_station",
                conn,
                if_exists="replace",
                index=False
            )

            # 每日 PM2.5 資料
            daily_data.to_sql(
                "pm25_daily",
                conn,
                if_exists="replace",
                index=False
            )

            # 每日氣象資料
            combined_weather.to_sql(
                "weather_daily",
                conn,
                if_exists="replace",
                index=False
            )

            # 空氣品質與氣象整合資料
            merged_data.to_sql(
                "merged_daily",
                conn,
                if_exists="replace",
                index=False
            )

        print("\n===== SQLite3 資料庫 =====")
        print("資料庫建立成功")
        print("資料庫位置：", self.db_path)
        print("已建立 4 張資料表")
        # 儲存進階分析結果至 SQLite3
    def save_statistics_to_database(self):

        # CSV 檔案與資料表名稱對照
        tables = {
            "yearly_statistics": "yearly_statistics.csv",
            "monthly_statistics": "monthly_statistics.csv",
            "seasonal_statistics": "seasonal_statistics.csv",
            "rainfall_statistics": "rainfall_statistics.csv",
            "correlation_matrix": "correlation_matrix.csv",
            "pm25_prediction": "pm25_prediction.csv"
        }

        success_count = 0

        with sqlite3.connect(self.db_path) as conn:

            for table_name, file_name in tables.items():

                file_path = self.data_dir / file_name

                # 檢查 CSV 是否存在
                if not file_path.exists():
                    print("找不到檔案：", file_name)
                    continue

                # 讀取分析結果
                df = pd.read_csv(
                    file_path,
                    encoding="utf-8-sig"
                )

                # 寫入 SQLite 資料庫
                df.to_sql(
                    table_name,
                    conn,
                    if_exists="replace",
                    index=False
                )

                success_count += 1

                print(
                    f"{table_name} 儲存成功，"
                    f"共 {len(df)} 筆"
                )

        print("\n===== 進階分析資料儲存 =====")
        print("成功建立資料表數量：", success_count)
        print("資料庫位置：", self.db_path)

        # 使用 SQL 查詢指定日期範圍的資料
    def query_by_date(self, start_date, end_date):

        sql = """
            SELECT
                date,
                pm25,
                station_count,
                temperature,
                humidity,
                wind_speed,
                rainfall
            FROM merged_daily
            WHERE DATE(date) BETWEEN ? AND ?
            ORDER BY date
        """

        with sqlite3.connect(self.db_path) as conn:

            result = pd.read_sql_query(
                sql,
                conn,
                params=(start_date, end_date)
            )

        print("\n===== SQL 日期範圍查詢 =====")
        print("開始日期：", start_date)
        print("結束日期：", end_date)
        print("查詢筆數：", len(result))

        print(result.to_string(index=False))

        return result

        # 使用 SQL 進行季節統計分析
    def query_seasonal_statistics(self):

        sql = """
            SELECT
                season,
                ROUND(AVG(pm25), 2) AS mean_pm25,
                ROUND(MAX(pm25), 2) AS max_pm25,
                ROUND(MIN(pm25), 2) AS min_pm25,
                COUNT(pm25) AS valid_days
            FROM merged_daily
            GROUP BY season
            ORDER BY mean_pm25 DESC
        """

        with sqlite3.connect(self.db_path) as conn:

            result = pd.read_sql_query(sql, conn)

        print("\n===== SQL 季節統計分析 =====")
        print(result.to_string(index=False))

        return result

        # 使用 SQL 查詢高濃度日期
    def query_high_pollution(self, threshold=35):

        sql = """
            SELECT
                DATE(date) AS date,
                ROUND(pm25, 2) AS pm25,
                ROUND(temperature, 2) AS temperature,
                ROUND(humidity, 2) AS humidity,
                ROUND(wind_speed, 2) AS wind_speed,
                ROUND(rainfall, 2) AS rainfall,
                season
            FROM merged_daily
            WHERE pm25 >= ?
            ORDER BY merged_daily.pm25 DESC
        """

        with sqlite3.connect(self.db_path) as conn:

            result = pd.read_sql_query(
                sql,
                conn,
                params=(threshold,)
            )

        print("\n===== SQL 高濃度日期查詢 =====")
        print("PM2.5 查詢門檻：", threshold)
        print("符合條件天數：", len(result))

        print("\n濃度最高的前十筆資料：")
        print(result.head(10).to_string(index=False))

        return result
        # SQLite3 資料庫完整性測試
    def verify_database(self):

        expected_tables = {
            "pm25_station": 21240,
            "pm25_daily": 1780,
            "weather_daily": 1779,
            "merged_daily": 1757,
            "yearly_statistics": 5,
            "monthly_statistics": 12,
            "seasonal_statistics": 4,
            "rainfall_statistics": 2,
            "correlation_matrix": 5,
            "pm25_prediction": 1802
        }

        print("\n===== SQLite3 資料庫最終測試 =====")

        if not self.db_path.exists():
            print("找不到資料庫")
            return False

        all_passed = True

        with sqlite3.connect(self.db_path) as conn:

            # 檢查資料庫完整性
            integrity = conn.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            print("資料庫完整性：", integrity)

            if integrity != "ok":
                all_passed = False

            # 取得所有資料表名稱
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()

            table_names = [row[0] for row in tables]

            print("資料表總數：", len(table_names))

            # 檢查資料表及資料筆數
            for table, expected in expected_tables.items():

                if table not in table_names:
                    print(table, "不存在")
                    all_passed = False
                    continue

                count = conn.execute(
                    f'SELECT COUNT(*) FROM "{table}"'
                ).fetchone()[0]

                if count == expected:
                    print(f"{table}: {count} 筆，測試通過")
                else:
                    print(f"{table}: {count} 筆，筆數不符")
                    all_passed = False

            # 檢查整合資料是否有重複日期
            duplicate_count = conn.execute("""
                SELECT COUNT(*) - COUNT(DISTINCT DATE(date))
                FROM merged_daily
            """).fetchone()[0]

            print("重複或無效日期數量：", duplicate_count)

            if duplicate_count != 0:
                all_passed = False

        if all_passed:
            print("\nSQLite3 資料庫最終測試全部通過")
        else:
            print("\nSQLite3 資料庫測試未全部通過")

        return all_passed



if __name__ == "__main__":
    analyzer = DataAnalyzer()

    pm25 = analyzer.load_pm25()

    
    if pm25 is not None:
        clean_data = analyzer.clean_pm25(pm25)

        daily_data = analyzer.calculate_daily_pm25(clean_data)

        station_data = analyzer.calculate_station_pm25(clean_data)

        yearly_data = analyzer.analyze_yearly(daily_data)
        prediction_data = analyzer.predict_pm25(daily_data)
        monthly_data = analyzer.analyze_monthly(daily_data)
        seasonal_data = analyzer.analyze_seasonal(daily_data)

    weather_yearly = analyzer.load_weather_yearly()

    clean_weather = analyzer.clean_weather_yearly(weather_yearly)
    print("\n回傳資料型態：", type(clean_weather))
    print("回傳資料筆數：", len(clean_weather))
    weather_hourly = analyzer.load_weather_hourly()

    if weather_hourly is not None:
        clean_hourly = analyzer.clean_weather_hourly(weather_hourly)

        print("\n回傳資料型態：", type(clean_hourly))
        print("回傳資料筆數：", len(clean_hourly))
        daily_weather = analyzer.calculate_daily_weather(clean_hourly)
        overlap_weather = analyzer.compare_weather_overlap(
            clean_weather,
            daily_weather
        )
        combined_weather = analyzer.combine_weather_data(
            clean_weather,
            daily_weather
        )
        if pm25 is not None:
            merged_data = analyzer.merge_data(
                daily_data,
                combined_weather
            )

            print(merged_data.head())
            analyzer.save_to_database(
                clean_data,
                daily_data,
                combined_weather,
                merged_data
            )
            correlation_data = analyzer.analyze_correlation(
                merged_data
            )
            rainfall_data = analyzer.analyze_rainfall(
                merged_data
            )
            analyzer.save_statistics_to_database()
            analyzer.query_by_date(
        "2026-12-01",
        "2026-12-07"
    )
            analyzer.query_seasonal_statistics()
            analyzer.query_high_pollution(35)
            analyzer.verify_database()