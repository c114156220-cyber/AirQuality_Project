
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
        stations = [
            47, 48, 49, 50, 51, 52,
            53, 54, 56, 57, 58, 71
        ]

        # 篩選研究地區、測站及日期
        df = df[
            (df["county"] == "高雄市") &
            (df["siteid"].isin(stations)) &
            (df["monitordate"] >= pd.Timestamp("2022-01-01")) &
            (df["monitordate"] <= pd.Timestamp("2026-12-07"))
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
        daily.to_csv(
            "data/pm25_daily.csv",
            index=False,
            encoding="utf-8-sig"
        )

        print("\n已儲存：data/pm25_daily.csv")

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

        return station



    




if __name__ == "__main__":
    analyzer = DataAnalyzer()

    pm25 = analyzer.load_pm25()

    if pm25 is not None:
        clean_data = analyzer.clean_pm25(pm25)

        daily_data = analyzer.calculate_daily_pm25(clean_data)

        station_data = analyzer.calculate_station_pm25(clean_data)



