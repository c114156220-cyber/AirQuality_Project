from crawler import DataCrawler
from analysis import DataAnalyzer
from visualization import DataVisualizer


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
    print("\n========== 第二階段：資料清理與統計分析 ==========")

    # 建立資料分析物件
    analyzer = DataAnalyzer()

    # 讀取及清理 PM2.5 資料
    pm25 = analyzer.load_pm25()

    if pm25 is None:
        raise ValueError("無法讀取 PM2.5 資料")

    clean_data = analyzer.clean_pm25(pm25)

    # 每日及各測站統計
    daily_data = analyzer.calculate_daily_pm25(clean_data)
    station_data = analyzer.calculate_station_pm25(clean_data)

    # 年度、月份及季節統計
    yearly_data = analyzer.analyze_yearly(daily_data)
    monthly_data = analyzer.analyze_monthly(daily_data)
    seasonal_data = analyzer.analyze_seasonal(daily_data)

    # 趨勢預測功能測試
    prediction_data = analyzer.predict_pm25(daily_data)

    # 讀取及清理歷史氣象資料
    weather_yearly = analyzer.load_weather_yearly()
    clean_weather = analyzer.clean_weather_yearly(weather_yearly)

    # 讀取及清理逐時氣象資料
    weather_hourly = analyzer.load_weather_hourly()

    if weather_hourly is None:
        raise ValueError("無法讀取逐時氣象資料")

    clean_hourly = analyzer.clean_weather_hourly(weather_hourly)

    # 逐時氣象轉換為每日氣象
    daily_weather = analyzer.calculate_daily_weather(clean_hourly)

    # 比對歷史與近期氣象的重疊資料
    overlap_weather = analyzer.compare_weather_overlap(
        clean_weather,
        daily_weather
    )

    # 整合歷史與近期氣象資料
    combined_weather = analyzer.combine_weather_data(
        clean_weather,
        daily_weather
    )

    # 合併 PM2.5 與氣象資料
    merged_data = analyzer.merge_data(
        daily_data,
        combined_weather
    )

    # 儲存主要資料至 SQLite
    analyzer.save_to_database(
        clean_data,
        daily_data,
        combined_weather,
        merged_data
    )

    # 相關性及降雨分析
    correlation_data = analyzer.analyze_correlation(merged_data)
    rainfall_data = analyzer.analyze_rainfall(merged_data)

    # 儲存統計結果至 SQLite
    analyzer.save_statistics_to_database()

    # 驗證資料庫
    if not analyzer.verify_database():
        raise RuntimeError("SQLite 資料庫驗證未通過")

    # 顯示分析結果
    print("\n========== 資料分析結果 ==========")
    print("有效 PM2.5 資料筆數：", len(clean_data))
    print("每日 PM2.5 資料筆數：", len(daily_data))
    print("每日氣象資料筆數：", len(combined_weather))
    print("整合後資料筆數：", len(merged_data))

    print("\n第二階段：資料清理與統計分析完成！")


    # 第三階段：資料視覺化
    print("\n========== 第三階段：資料視覺化 ==========")

    # 建立視覺化物件
    visualizer = DataVisualizer()

    # 執行九類正式圖表
    visualizer.run()

    print("\n第三階段：資料視覺化完成！")

    print("\n" + "=" * 50)
    print("高雄市空氣品質與氣象因素分析系統")
    print("所有階段執行完成！")
    print("=" * 50)

    print("資料分析結果：data/")
    print("SQLite 資料庫：database/air_quality.db")
    print("視覺化圖表：charts/")


# 程式執行入口
if __name__ == "__main__":

    main()
