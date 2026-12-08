
import requests
import pandas as pd
import zipfile

from io import StringIO
from pathlib import Path
from lxml import etree

from config import MOENV_API_KEY, CWA_API_KEY


# 1. 建立資料擷取類別
class DataCrawler:

    # 2. 初始化設定
    def __init__(self):

        # 環境部 API 金鑰
        self.moenv_api_key = MOENV_API_KEY

        # 中央氣象署 API 金鑰
        self.cwa_api_key = CWA_API_KEY

        # API 資料來源
        self.pm25_url = "https://data.moenv.gov.tw/api/v2/aqx_p_322"
        self.weather_url = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi/C-B0024-002"

        # 設定研究日期
        self.start_date = "2022-01-01"
        self.end_date = "2026-12-07"

        # 高雄空氣品質測站
        self.stations = [
            47, 48, 49, 50, 51, 52,
            53, 54, 56, 57, 58, 71
        ]

        # 高雄氣象站代碼
        self.weather_station = "467441"

        # 建立資料夾
        self.data_folder = Path("data")
        self.data_folder.mkdir(exist_ok=True)

    # 3. 顯示研究設定
    def show_info(self):

        print("========================")
        print("高雄空氣品質與氣象分析")
        print("========================")
        print("研究開始日期：", self.start_date)
        print("研究結束日期：", self.end_date)
        print("空氣品質測站數量：", len(self.stations))
        print("氣象站代碼：", self.weather_station)
        print("環境部金鑰已設定：", bool(self.moenv_api_key))
        print("氣象署金鑰已設定：", bool(self.cwa_api_key))


    
    # 4. 下載 PM2.5 歷史資料
    def collect_pm25(self, refresh=False):

        # 設定 CSV 儲存位置
        output_file = self.data_folder / "pm25_history.csv"

        # 如果已有資料，直接讀取
        if output_file.exists() and not refresh:

            print("已存在 PM2.5 歷史資料，直接讀取。")

            df = pd.read_csv(
                output_file,
                encoding="utf-8-sig",
                parse_dates=["monitordate"]
            )

            return df

        # 建立 List 存放下載資料
        all_data = []

        # 逐一處理高雄測站
        for station in self.stations:

            offset = 0
            previous_date = None

            while True:

                # 設定 API 參數
                params = {
                    "api_key": self.moenv_api_key,
                    "format": "CSV",
                    "limit": 1000,
                    "offset": offset,
                    "sort": "monitordate desc",
                    "filters": f"SiteId,EQ,{station}"
                }

                # 下載資料
                response = requests.get(
                    self.pm25_url,
                    params=params,
                    timeout=60
                )

                # 檢查下載結果
                response.raise_for_status()
                response.encoding = "utf-8"

                df = pd.read_csv(
                    StringIO(response.text)
                )

                # 如果沒有資料，結束迴圈
                if df.empty:
                    break

                # 確認測站正確
                if not (df["siteid"] == station).all():
                    raise ValueError("測站資料不正確")

                # 轉換日期格式
                df["monitordate"] = pd.to_datetime(
                    df["monitordate"]
                )

                oldest_date = df["monitordate"].min()

                # 防止 API 重複回傳同一頁
                if previous_date is not None:
                    if oldest_date >= previous_date:
                        raise ValueError("API 分頁異常")

                previous_date = oldest_date

                print(
                    "測站：", station,
                    "offset：", offset,
                    "下載筆數：", len(df)
                )

                # 儲存本次下載資料
                all_data.append(df)

                # 判斷是否到達研究起始日期
                if oldest_date <= pd.Timestamp(self.start_date):
                    break

                if len(df) < 1000:
                    break

                # 下載下一頁
                offset += 1000

        # 確認有取得資料
        if not all_data:
            raise ValueError("沒有取得 PM2.5 資料")

        # 合併所有測站資料
        result = pd.concat(
            all_data,
            ignore_index=True
        )

        # 篩選高雄市及研究期間
        result = result[
            (result["county"] == "高雄市") &
            (result["monitordate"] >= pd.Timestamp(self.start_date)) &
            (result["monitordate"] <= pd.Timestamp(self.end_date))
        ]

        # 移除重複資料
        result = result.drop_duplicates(
            subset=["siteid", "monitordate"]
        )

        if result.empty:
            raise ValueError("研究期間內沒有符合條件的資料")

        # 儲存 CSV
        result.to_csv(
            output_file,
            index=False,
            encoding="utf-8-sig"
        )

        print("PM2.5 歷史資料下載完成！")

        # 回傳 DataFrame
        return result


# 測試程式
if __name__ == "__main__":

    crawler = DataCrawler()

    crawler.show_info()

    print("========================")

    # 測試 PM2.5 資料讀取
    pm25 = crawler.collect_pm25()

    print("資料前五筆：")
    print(pm25.head())

    print("總資料筆數：", len(pm25))
    print("測站數量：", pm25["siteid"].nunique())
    print("最早日期：", pm25["monitordate"].min())
    print("最新日期：", pm25["monitordate"].max())