
import requests
import pandas as pd
import zipfile

from io import StringIO
from pathlib import Path
from lxml import etree

# 讀取個人 API 金鑰
try:
    from config import MOENV_API_KEY, CWA_API_KEY

except ModuleNotFoundError as error:

    if error.name != "config":
        raise

    MOENV_API_KEY = ""
    CWA_API_KEY = ""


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

        # 確認環境部 API 金鑰已設定
        if not self.moenv_api_key:
            raise ValueError("尚未設定環境部 API 金鑰")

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


    # 5. 下載中央氣象署 XML 資料
    def download_weather(self, refresh=False):

        # 設定 XML 儲存位置
        output_file = self.data_folder / "weather.xml"

        # 如果已有資料，直接使用
        if output_file.exists() and not refresh:

            print("已存在氣象 XML 資料，直接使用。")

            return output_file

        # 確認 API 金鑰已設定
        if not self.cwa_api_key:
            raise ValueError("尚未設定氣象署 API 金鑰")

        # 設定 API 參數
        params = {
            "Authorization": self.cwa_api_key,
            "format": "XML"
        }

        print("開始下載氣象資料...")

        # 下載氣象資料
        with requests.get(
            self.weather_url,
            params=params,
            stream=True,
            timeout=120
        ) as response:

            # 檢查下載結果
            response.raise_for_status()

            # 先儲存為暫存檔案
            temp_file = self.data_folder / "weather.xml.tmp"

            # 分批寫入 XML 檔案
            with open(temp_file, "wb") as file:

                for chunk in response.iter_content(
                    chunk_size=1024 * 1024
                ):

                    if chunk:
                        file.write(chunk)

        # 確認下載完成後再更換正式檔案
        temp_file.replace(output_file)

        print("氣象 XML 下載完成！")

        # 回傳 XML 檔案位置
        return output_file


    # 6. 解析高雄氣象站 XML 資料
    def parse_weather_xml(self, refresh=False):

        # 設定 CSV 儲存位置
        output_file = self.data_folder / "weather_hourly.csv"

        # 取得 XML 檔案
                # 設定 XML 檔案位置
        xml_file = self.data_folder / "weather.xml"

        # 如果已有可使用的 CSV，直接讀取
        if output_file.exists() and not refresh:

            if not xml_file.exists() or (
                output_file.stat().st_mtime >= xml_file.stat().st_mtime
            ):

                print("已存在逐時氣象資料，直接讀取。")

                return pd.read_csv(
                    output_file,
                    encoding="utf-8-sig",
                    dtype={"station_id": str}
                )

        # 需要解析時才取得 XML 檔案
        xml_file = self.download_weather()

        # 建立 List 存放氣象資料
        weather_data = []

        print("開始解析氣象 XML 資料...")

        # 逐一解析 XML 中的測站
        for event, location in etree.iterparse(
            str(xml_file),
            events=("end",),
            tag="{*}location"
        ):

            # 使用 XPath 取得測站代碼
            station_id = location.xpath(
                "./*[local-name()='station']"
                "/*[local-name()='StationID']/text()"
            )

            # 只處理高雄氣象站
            if station_id == [self.weather_station]:

                # 取得測站的所有觀測資料
                observations = location.xpath(
                    "./*[local-name()='stationObsTimes']"
                    "/*[local-name()='stationObsTime']"
                )

                # 逐筆取得氣象觀測資料
                for obs in observations:

                    date = obs.xpath(
                        "string(./*[local-name()='DataTime'])"
                    )

                    temperature = obs.xpath(
                        "string(.//*[local-name()='AirTemperature'])"
                    )

                    humidity = obs.xpath(
                        "string(.//*[local-name()='RelativeHumidity'])"
                    )

                    wind_speed = obs.xpath(
                        "string(.//*[local-name()='WindSpeed'])"
                    )

                    rainfall = obs.xpath(
                        "string(.//*[local-name()='Precipitation'])"
                    )

                    # 使用 Dictionary 儲存每筆資料
                    row = {
                        "station_id": self.weather_station,
                        "time": date,
                        "temperature": temperature,
                        "humidity": humidity,
                        "wind_speed": wind_speed,
                        "rainfall": rainfall
                    }

                    # 將資料加入 List
                    weather_data.append(row)

            # 釋放已處理的 XML 資料
            location.clear()

            while location.getprevious() is not None:
                del location.getparent()[0]

        # 確認是否成功取得資料
        if not weather_data:
            raise ValueError("找不到高雄氣象站資料")

        # 將 List 轉換成 DataFrame
        weather_df = pd.DataFrame(weather_data)

        # 儲存成 CSV
        weather_df.to_csv(
            output_file,
            index=False,
            encoding="utf-8-sig"
        )

        print("高雄氣象資料解析完成！")

        # 回傳 DataFrame
        return weather_df

    
    # 7. 解壓縮歷史氣象資料
    def extract_weather_zip(self, refresh=False):

        # 設定 ZIP 資料夾位置
        zip_folder = self.data_folder / "weather_zip"

        # 設定 CSV 儲存資料夾位置
        output_folder = self.data_folder / "weather_yearly"

        # 建立資料夾
        zip_folder.mkdir(exist_ok=True)
        output_folder.mkdir(exist_ok=True)

        # 尋找所有歷史氣象 ZIP 檔案
        zip_files = sorted(zip_folder.glob("*.zip"))

        # 確認有 ZIP 檔案
        if not zip_files:
            raise FileNotFoundError(
                "找不到歷史氣象 ZIP 檔案"
            )

        # 建立 List 存放 CSV 檔案位置
        csv_files = []

        # 逐一處理 ZIP 檔案
        for zip_file in zip_files:

            print("正在處理：", zip_file.name)

            # 從檔案名稱取得年份
            year = zip_file.stem.split("_")[1][:4]

            # 設定 CSV 檔案名稱
            output_file = output_folder / f"{year}.csv"

            # 如果已有 CSV，直接使用
            if output_file.exists() and not refresh:

                print("已存在 CSV，直接使用。")

                csv_files.append(output_file)

                continue

            # 開啟 ZIP 檔案
            with zipfile.ZipFile(zip_file, "r") as zip_data:

                # 取得 ZIP 內的檔案名稱
                file_names = zip_data.namelist()

                # 尋找正式氣象資料
                if "LotsDataReports.csv" not in file_names:

                    raise FileNotFoundError(
                        "ZIP 內找不到 LotsDataReports.csv"
                    )

                # 讀取 CSV 檔案內容
                csv_content = zip_data.read(
                    "LotsDataReports.csv"
                )

                # 將 CSV 儲存至指定資料夾
                with open(output_file, "wb") as file:

                    file.write(csv_content)

            # 將 CSV 檔案位置加入 List
            csv_files.append(output_file)

            print("解壓縮完成：", output_file)

        print("========================")
        print("歷史氣象 ZIP 資料整理完成！")
        print("CSV 檔案數量：", len(csv_files))

        # 回傳所有 CSV 檔案位置
        return csv_files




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

    print("========================")

    # 測試氣象 XML 資料下載
    weather_file = crawler.download_weather()

    print("氣象 XML 檔案位置：", weather_file)
    print("檔案大小：", weather_file.stat().st_size, "Bytes")

    print("========================")

    # 測試氣象 XML 解析
    weather = crawler.parse_weather_xml()

    print("氣象資料前五筆：")
    print(weather.head())

    print("氣象資料筆數：", len(weather))
    print("最早時間：", weather["time"].min())
    print("最新時間：", weather["time"].max())

    print("氣象資料欄位：")
    print(weather.columns.tolist())


    print("========================")

    weather_csv_files = crawler.extract_weather_zip()

    print("歷史氣象 CSV 檔案：")

    for csv_file in weather_csv_files:

        print(
            csv_file,
            "檔案大小：",
            csv_file.stat().st_size,
            "Bytes"
        )
