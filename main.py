# 匯入資料擷取類別
from crawler import DataCrawler


# 主程式
def main():

    print("=" * 50)
    print("高雄市空氣品質與氣象因素之關聯分析")
    print("=" * 50)

    # 建立資料擷取物件
    crawler = DataCrawler()

    # 顯示研究設定
    crawler.show_info()

    # 第一階段：資料擷取
    print("\n========== 第一階段：資料擷取 ==========")

    # 取得 PM2.5 歷史資料
    pm25 = crawler.collect_pm25()

    # 取得逐時氣象資料
    weather_hourly = crawler.parse_weather_xml()

    # 取得歷史氣象 CSV 檔案位置
    weather_csv_files = crawler.extract_weather_zip()

    # 顯示資料擷取結果
    print("\n========== 資料擷取結果 ==========")

    print("PM2.5 資料筆數：", len(pm25))
    print("逐時氣象資料筆數：", len(weather_hourly))
    print("歷史氣象 CSV 數量：", len(weather_csv_files))

    print("\n第一階段：資料擷取完成！")

    # 第二階段：資料清理與統計分析
    # 待 analysis.py 完成後整合

    # 第三階段：資料視覺化
    # 待 visualization.py 完成後整合

    print("\n目前已完成資料擷取階段。")


# 程式執行入口
if __name__ == "__main__":

    main()
