
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


class DataVisualizer:

    def __init__(self):

        # 專案根目錄
        self.base_dir = Path(__file__).resolve().parent

        # 資料及圖表資料夾
        self.data_dir = self.base_dir / "data"
        self.charts_dir = self.base_dir / "charts"

        # 建立圖表資料夾
        self.charts_dir.mkdir(exist_ok=True)

        # 設定中文字型
        plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]

        # 避免負號顯示異常
        plt.rcParams["axes.unicode_minus"] = False

    # 讀取 PM2.5 原始資料（測試用）
    def load_pm25(self):

        file_path = self.data_dir / "pm25_history.csv"

        df = pd.read_csv(
            file_path,
            encoding="utf-8-sig"
        )

        return df

    # 繪製 PM2.5 每日趨勢測試圖
    def plot_pm25_trend_test(self):

        # 1. 讀取資料
        df = self.load_pm25()

        # 2. 轉換日期與濃度格式
        df["monitordate"] = pd.to_datetime(
            df["monitordate"], errors="coerce"
        )

        df["concentration"] = pd.to_numeric(
            df["concentration"], errors="coerce"
        )

        # 3. 暫時排除無效濃度
        df = df[df["concentration"] >= 0]

        # 4. 計算每日平均濃度
        daily = df.groupby("monitordate")[
            "concentration"
        ].mean()

        # 5. 保留缺失日期
        dates = pd.date_range(
            "2022-01-01", "2026-12-07"
        )

        daily = daily.reindex(dates)

        # 6. 繪製折線圖
        plt.figure(figsize=(14, 6))

        plt.plot(
            daily.index,
            daily.values,
            color="steelblue",
            linewidth=0.8
        )

        # 7. 設定圖表格式
        plt.title("高雄市 PM2.5 每日平均濃度趨勢（測試）")
        plt.xlabel("日期")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.grid(alpha=0.3)
        plt.tight_layout()

        # 8. 儲存圖表
        output = self.charts_dir / "pm25_trend_test.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("PM2.5 趨勢測試圖已儲存：", output)

    # 繪製年度 PM2.5 平均濃度測試圖
    def plot_pm25_yearly_test(self):

        # 1. 讀取原始資料
        df = self.load_pm25()

        # 2. 轉換日期與濃度格式
        df["monitordate"] = pd.to_datetime(
            df["monitordate"], errors="coerce"
        )

        df["concentration"] = pd.to_numeric(
            df["concentration"], errors="coerce"
        )

        # 3. 暫時排除無效濃度
        df = df[df["concentration"] >= 0]

        # 4. 計算每日平均濃度
        daily = df.groupby("monitordate")[
            "concentration"
        ].mean()

        # 5. 計算各年度平均濃度
        yearly = daily.groupby(daily.index.year).mean()

        # 6. 建立長條圖
        plt.figure(figsize=(10, 6))

        plt.bar(
            yearly.index.astype(str),
            yearly.values,
            color="steelblue"
        )

        # 7. 顯示各年度平均數值
        for i, value in enumerate(yearly.values):
            plt.text(
                i, value,
                f"{value:.2f}",
                ha="center",
                va="bottom"
            )

        # 8. 設定圖表格式
        plt.title("高雄市各年度 PM2.5 平均濃度（測試）")
        plt.xlabel("年份（2026 年資料截至 12 月 7 日）")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()

        # 9. 儲存圖表
        output = self.charts_dir / "pm25_yearly_test.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("年度比較測試圖已儲存：", output)

    # 繪製各月份 PM2.5 平均濃度測試圖
    def plot_pm25_monthly_test(self):

        # 1. 讀取原始資料
        df = self.load_pm25()

        # 2. 轉換日期與濃度格式
        df["monitordate"] = pd.to_datetime(
            df["monitordate"], errors="coerce"
        )

        df["concentration"] = pd.to_numeric(
            df["concentration"], errors="coerce"
        )

        # 3. 暫時排除無效濃度
        df = df[df["concentration"] >= 0]

        # 4. 計算每日平均濃度
        daily = df.groupby("monitordate")[
            "concentration"
        ].mean()

        # 5. 計算各月份平均濃度
        monthly = daily.groupby(
            daily.index.month
        ).mean()

        # 6. 建立長條圖
        plt.figure(figsize=(12, 6))

        plt.bar(
            monthly.index,
            monthly.values,
            color="steelblue"
        )

        # 7. 顯示各月份平均數值
        for month, value in monthly.items():
            plt.text(
                month, value,
                f"{value:.2f}",
                ha="center",
                va="bottom"
            )

        # 8. 設定圖表格式
        plt.title("高雄市各月份 PM2.5 平均濃度（測試）")
        plt.xlabel("月份")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.xticks(range(1, 13))
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()

        # 9. 儲存圖表
        output = self.charts_dir / "pm25_monthly_test.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("月份比較測試圖已儲存：", output)

    # 繪製各測站 PM2.5 平均濃度測試圖
    def plot_pm25_station_test(self):

        # 1. 讀取原始資料
        df = self.load_pm25()

        # 2. 轉換日期與濃度格式
        df["monitordate"] = pd.to_datetime(
            df["monitordate"], errors="coerce"
        )

        df["concentration"] = pd.to_numeric(
            df["concentration"], errors="coerce"
        )

        # 3. 篩選研究期間及有效濃度
        df = df[
            (df["monitordate"] >= "2022-01-01") &
            (df["monitordate"] <= "2026-12-07") &
            (df["concentration"] >= 0)
        ]

        # 4. 計算各測站平均濃度
        station = df.groupby("sitename")[
            "concentration"
        ].mean()

        # 5. 依照平均濃度排序
        station = station.sort_values()

        # 6. 建立水平長條圖
        plt.figure(figsize=(10, 8))

        plt.barh(
            station.index,
            station.values,
            color="steelblue"
        )

        # 7. 顯示各測站平均數值
        for i, value in enumerate(station.values):
            plt.text(
                value, i,
                f" {value:.2f}",
                va="center"
            )

        # 8. 設定圖表格式
        plt.title("高雄市各測站 PM2.5 平均濃度（測試）")
        plt.xlabel("PM2.5 (μg/m³)")
        plt.ylabel("空氣品質測站")
        plt.xlim(0, station.max() * 1.15)
        plt.grid(axis="x", alpha=0.3)
        plt.tight_layout()

        # 9. 儲存圖表
        output = self.charts_dir / "pm25_station_test.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("測站數量：", len(station))
        print("測站比較測試圖已儲存：", output)

    # 繪製四季 PM2.5 濃度箱型測試圖
    def plot_pm25_season_test(self):

        # 1. 讀取原始資料
        df = self.load_pm25()

        # 2. 轉換日期與濃度格式
        df["monitordate"] = pd.to_datetime(
            df["monitordate"], errors="coerce"
        )

        df["concentration"] = pd.to_numeric(
            df["concentration"], errors="coerce"
        )

        # 3. 篩選研究期間及有效濃度
        df = df[
            (df["monitordate"] >= "2022-01-01") &
            (df["monitordate"] <= "2026-12-07") &
            (df["concentration"] >= 0)
        ]

        # 4. 計算每日平均濃度
        daily = df.groupby("monitordate")[
            "concentration"
        ].mean().reset_index()

        # 5. 取得月份
        daily["month"] = daily["monitordate"].dt.month

        # 6. 建立季節分類
        season_map = {
            1: "冬季", 2: "冬季",
            3: "春季", 4: "春季", 5: "春季",
            6: "夏季", 7: "夏季", 8: "夏季",
            9: "秋季", 10: "秋季", 11: "秋季",
            12: "冬季"
        }

        daily["season"] = daily["month"].map(season_map)

        # 7. 建立箱型圖
        plt.figure(figsize=(10, 6))

        sns.boxplot(
            data=daily,
            x="season",
            y="concentration",
            order=["春季", "夏季", "秋季", "冬季"],
            color="steelblue"
        )

        # 8. 設定圖表格式
        plt.title("高雄市四季 PM2.5 濃度分布（測試）")
        plt.xlabel("季節")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()

        # 9. 儲存圖表
        output = self.charts_dir / "pm25_season_test.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("各季節有效觀測天數：")
        print(daily["season"].value_counts())

        print("季節箱型測試圖已儲存：", output)

    # 正式 PM2.5 每日趨勢折線圖
    def plot_pm25_trend(self):

        file_path = self.data_dir / "pm25_daily.csv"

        df = pd.read_csv(
            file_path, encoding="utf-8-sig"
        )

        df["date"] = pd.to_datetime(df["date"])

        df = df.sort_values("date")

        # 保留完整研究日期，缺失日期不補值
        dates = pd.date_range(
            "2022-01-01", "2026-12-07"
        )

        daily = df.set_index("date")["pm25"]
        daily = daily.reindex(dates)

        plt.figure(figsize=(14, 6))

        plt.plot(
            daily.index,
            daily.values,
            color="steelblue",
            linewidth=0.8
        )

        plt.title("高雄市 PM2.5 每日平均濃度趨勢")
        plt.xlabel("日期")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.grid(alpha=0.3)
        plt.tight_layout()

        output = self.charts_dir / "pm25_trend.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("有效觀測天數：", daily.count())
        print("缺少觀測天數：", daily.isna().sum())
        print("正式趨勢圖已儲存：", output)

    # 正式 PM2.5 年度平均濃度比較圖
    def plot_pm25_yearly(self):

        file_path = self.data_dir / "pm25_daily.csv"

        df = pd.read_csv(
            file_path, encoding="utf-8-sig"
        )

        df["date"] = pd.to_datetime(df["date"])

        # 取得年份
        df["year"] = df["date"].dt.year

        # 計算各年度每日濃度的平均值
        yearly = df.groupby("year")["pm25"].mean()

        plt.figure(figsize=(10, 6))

        bars = plt.bar(
            yearly.index.astype(str),
            yearly.values,
            color="steelblue"
        )

        # 顯示每個長條的數值
        for bar in bars:
            height = bar.get_height()

            plt.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"{height:.2f}",
                ha="center",
                va="bottom"
            )

        plt.title("高雄市各年度 PM2.5 平均濃度")
        plt.xlabel("年度（2026 年統計至 12 月 7 日）")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.ylim(0, yearly.max() * 1.15)
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()

        output = self.charts_dir / "pm25_yearly.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("各年度 PM2.5 平均濃度：")
        print(yearly.round(2))
        print("正式年度比較圖已儲存：", output)

    # 正式 PM2.5 月份平均濃度比較圖
    def plot_pm25_monthly(self):

        file_path = self.data_dir / "pm25_daily.csv"

        df = pd.read_csv(
            file_path, encoding="utf-8-sig"
        )

        df["date"] = pd.to_datetime(df["date"])

        # 取得月份
        df["month"] = df["date"].dt.month

        # 計算各月份的平均濃度
        monthly = df.groupby("month")["pm25"].mean()

        plt.figure(figsize=(12, 6))

        bars = plt.bar(
            monthly.index,
            monthly.values,
            color="steelblue"
        )

        # 顯示長條數值
        for bar in bars:
            height = bar.get_height()

            plt.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"{height:.2f}",
                ha="center",
                va="bottom"
            )

        plt.title("高雄市各月份 PM2.5 平均濃度")
        plt.xlabel("月份")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.xticks(range(1, 13))
        plt.ylim(0, monthly.max() * 1.15)
        plt.grid(axis="y", alpha=0.3)

        plt.figtext(
            0.5, 0.01,
            "研究期間：2022-01-01 至 2026-12-07",
            ha="center"
        )

        plt.tight_layout(rect=[0, 0.04, 1, 1])

        output = self.charts_dir / "pm25_monthly.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("各月份 PM2.5 平均濃度：")
        print(monthly.round(2))
        print("各月份有效觀測天數：")
        print(df.groupby("month")["pm25"].count())
        print("正式月份比較圖已儲存：", output)

    # 正式 PM2.5 各測站平均濃度比較圖
    def plot_pm25_station(self):

        file_path = self.data_dir / "station_statistics.csv"

        df = pd.read_csv(
            file_path, encoding="utf-8-sig"
        )

        # 依平均濃度由低到高排序
        df = df.sort_values("pm25")

        plt.figure(figsize=(10, 8))

        bars = plt.barh(
            df["sitename"],
            df["pm25"],
            color="steelblue"
        )

        # 顯示各測站平均濃度
        for bar in bars:
            width = bar.get_width()

            plt.text(
                width,
                bar.get_y() + bar.get_height() / 2,
                f" {width:.2f}",
                va="center"
            )

        plt.title("高雄市各測站 PM2.5 平均濃度比較")
        plt.xlabel("PM2.5 (μg/m³)")
        plt.ylabel("測站名稱")
        plt.xlim(0, df["pm25"].max() * 1.2)
        plt.grid(axis="x", alpha=0.3)

        plt.figtext(
            0.5, 0.01,
            "研究期間：2022-01-01 至 2026-12-07",
            ha="center"
        )

        plt.tight_layout(rect=[0, 0.04, 1, 1])

        output = self.charts_dir / "pm25_station.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("測站數量：", df["siteid"].nunique())
        print("各測站 PM2.5 平均濃度：")
        print(df[["sitename", "pm25"]])
        print("正式測站比較圖已儲存：", output)

    # 正式 PM2.5 四季濃度箱型圖
    def plot_pm25_season(self):

        file_path = self.data_dir / "pm25_daily.csv"

        df = pd.read_csv(
            file_path, encoding="utf-8-sig"
        )

        df["date"] = pd.to_datetime(df["date"])
        df["month"] = df["date"].dt.month

        # 定義季節
        season_map = {
            1: "冬季", 2: "冬季",
            3: "春季", 4: "春季", 5: "春季",
            6: "夏季", 7: "夏季", 8: "夏季",
            9: "秋季", 10: "秋季", 11: "秋季",
            12: "冬季"
        }

        df["season"] = df["month"].map(season_map)

        plt.figure(figsize=(10, 6))

        sns.boxplot(
            data=df,
            x="season",
            y="pm25",
            order=["春季", "夏季", "秋季", "冬季"],
            color="steelblue"
        )

        plt.title("高雄市四季 PM2.5 濃度分布")
        plt.xlabel("季節")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.grid(axis="y", alpha=0.3)

        plt.figtext(
            0.5, 0.01,
            "研究期間：2022-01-01 至 2026-12-07",
            ha="center"
        )

        plt.tight_layout(rect=[0, 0.04, 1, 1])

        output = self.charts_dir / "pm25_season.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("各季節有效觀測天數：")
        print(df.groupby("season")["pm25"].count())

        print("各季節濃度描述統計：")
        print(df.groupby("season")["pm25"].describe().round(2))

        print("正式季節箱型圖已儲存：", output)

    # 氣象因素與 PM2.5 散布圖
    def plot_weather_scatter(self):

        file_path = self.data_dir / "merged_data.csv"

        df = pd.read_csv(
            file_path, encoding="utf-8-sig"
        )

        # 設定氣象欄位及中文名稱
        factors = [
            ("temperature", "氣溫 (°C)"),
            ("humidity", "相對濕度 (%)"),
            ("wind_speed", "風速 (m/s)"),
            ("rainfall", "降雨量 (mm)")
        ]

        # 建立 2×2 圖表
        fig, axes = plt.subplots(
            2, 2, figsize=(14, 10)
        )

        for ax, (column, label) in zip(
            axes.flatten(), factors
        ):

            # 僅排除本張圖需要的缺失值
            valid = df[[column, "pm25"]].dropna()

            ax.scatter(
                valid[column],
                valid["pm25"],
                color="steelblue",
                alpha=0.5,
                s=15
            )

            ax.set_title(
                f"{label} 與 PM2.5（n={len(valid)}）"
            )

            ax.set_xlabel(label)
            ax.set_ylabel("PM2.5 (μg/m³)")
            ax.grid(alpha=0.3)

            print(label, "有效資料筆數：", len(valid))

        fig.suptitle(
            "高雄市氣象因素與 PM2.5 濃度關聯",
            fontsize=18
        )

        fig.text(
            0.5, 0.01,
            "研究期間：2022-01-01 至 2026-12-07",
            ha="center"
        )

        plt.tight_layout(rect=[0, 0.04, 1, 0.95])

        output = self.charts_dir / "weather_scatter.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("氣象因素散布圖已儲存：", output)

    # 正式氣象因素與 PM2.5 相關性熱力圖
    def plot_correlation_heatmap(self):

        file_path = self.data_dir / "correlation_matrix.csv"

        # 讀取組員 A 的相關係數矩陣
        df = pd.read_csv(
            file_path,
            encoding="utf-8-sig",
            index_col=0
        )

        # 將欄位名稱轉為中文顯示
        labels = {
            "pm25": "PM2.5",
            "temperature": "氣溫",
            "humidity": "相對濕度",
            "wind_speed": "風速",
            "rainfall": "降雨量"
        }

        df = df.rename(
            index=labels,
            columns=labels
        )

        plt.figure(figsize=(10, 8))

        sns.heatmap(
            df,
            annot=True,
            fmt=".2f",
            cmap="RdBu_r",
            vmin=-1,
            vmax=1,
            center=0,
            square=True,
            linewidths=0.5,
            cbar_kws={"label": "相關係數"}
        )

        plt.title("高雄市氣象因素與 PM2.5 相關性熱力圖")
        plt.xticks(rotation=0)
        plt.yticks(rotation=0)

        plt.tight_layout()

        output = self.charts_dir / "correlation_heatmap.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("相關係數矩陣：")
        print(df.round(4))

        print("矩陣大小：", df.shape)
        print("相關性熱力圖已儲存：", output)

    # 正式降雨日與非降雨日 PM2.5 比較圖
    def plot_rainfall_comparison(self):

        file_path = self.data_dir / "rainfall_statistics.csv"

        df = pd.read_csv(
            file_path, encoding="utf-8-sig"
        )

        plt.figure(figsize=(10, 6))

        bars = plt.bar(
            df["rain_type"],
            df["mean_pm25"],
            color=["steelblue", "sandybrown"],
            width=0.5
        )

        # 顯示平均濃度及有效觀測天數
        for bar, days in zip(bars, df["valid_days"]):

            height = bar.get_height()

            plt.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"{height:.2f}\n(n={int(days)})",
                ha="center",
                va="bottom"
            )

        plt.title("高雄市降雨日與非降雨日 PM2.5 平均濃度比較")
        plt.xlabel("降雨分類")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.ylim(0, df["mean_pm25"].max() * 1.25)
        plt.grid(axis="y", alpha=0.3)

        plt.figtext(
            0.5, 0.01,
            "微量降雨歸入非降雨日，降雨量缺失日期不參與比較",
            ha="center",
            fontsize=10
        )

        plt.tight_layout(rect=[0, 0.05, 1, 1])

        output = self.charts_dir / "rainfall_comparison.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("降雨日與非降雨日統計：")
        print(df[["rain_type", "mean_pm25", "valid_days"]])

        print("有效比較天數：", df["valid_days"].sum())
        print("降雨比較圖已儲存：", output)

    # 正式 PM2.5 趨勢預測圖
    def plot_pm25_prediction(self):

        file_path = self.data_dir / "pm25_prediction.csv"

        df = pd.read_csv(
            file_path, encoding="utf-8-sig"
        )

        # 轉換日期並依日期排序
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")

        # 取得最近 90 個日曆天
        end_date = df["date"].max()
        start_date = end_date - pd.Timedelta(days=89)

        recent = df[
            df["date"] >= start_date
        ].copy()

        # 保留缺失日期，不補值
        dates = pd.date_range(start_date, end_date)
        recent = recent.set_index("date").reindex(dates)

        plt.figure(figsize=(14, 6))

        # 實際濃度：藍色實線
        plt.plot(
            recent.index,
            recent["pm25"],
            color="steelblue",
            linestyle="-",
            linewidth=1.5,
            label="實際濃度"
        )

        # 預測濃度：橘色虛線
        plt.plot(
            recent.index,
            recent["predicted_pm25"],
            color="darkorange",
            linestyle="--",
            linewidth=1.5,
            label="預測濃度"
        )

        plt.title("高雄市 PM2.5 實際與預測濃度趨勢")
        plt.xlabel("日期")
        plt.ylabel("PM2.5 (μg/m³)")
        plt.legend()
        plt.grid(alpha=0.3)
        plt.xticks(rotation=30)

        plt.figtext(
            0.5, 0.01,
            f"顯示期間：{start_date:%Y-%m-%d} 至 {end_date:%Y-%m-%d}",
            ha="center"
        )

        plt.tight_layout(rect=[0, 0.04, 1, 1])

        output = self.charts_dir / "pm25_prediction.png"

        plt.savefig(output, dpi=300)
        plt.close()

        print("圖表起始日期：", start_date.date())
        print("圖表結束日期：", end_date.date())
        print("實際濃度有效筆數：", recent["pm25"].count())
        print("預測濃度有效筆數：",
              recent["predicted_pm25"].count())

        print("PM2.5 趨勢預測圖已儲存：", output)

# 獨立測試程式
if __name__ == "__main__":

    visualizer = DataVisualizer()

    pm25 = visualizer.load_pm25()

    print("========================")
    print("資料視覺化模組測試")
    print("========================")

    print("資料筆數：", len(pm25))
    print("資料欄位：", pm25.columns.tolist())
    print("圖表輸出位置：", visualizer.charts_dir)

    print("資料前五筆：")
    print(pm25.head())

    print("視覺化基礎架構測試完成！")

    visualizer.plot_pm25_trend_test()
    visualizer.plot_pm25_yearly_test()
    visualizer.plot_pm25_monthly_test()
    visualizer.plot_pm25_station_test()
    visualizer.plot_pm25_season_test()
    visualizer.plot_pm25_trend()
    visualizer.plot_pm25_yearly()
    visualizer.plot_pm25_monthly()
    visualizer.plot_pm25_station()
    visualizer.plot_pm25_season()
    visualizer.plot_weather_scatter()
    visualizer.plot_correlation_heatmap()
    visualizer.plot_rainfall_comparison()
    visualizer.plot_pm25_prediction()