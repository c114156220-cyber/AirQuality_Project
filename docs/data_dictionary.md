# 資料欄位字典與共同開發規格

## 1. 文件目的

本文件用於統一高雄市空氣品質與氣象分析專題的資料欄位名稱、資料型態、單位、處理規則及模組間的資料傳遞方式。

所有組員應依照本文件進行程式開發，以降低資料清理、統計分析、視覺化及主程式整合時發生錯誤的機率。

更新日期：2026-12-15

版本依據：analysis.py（1284da1）、visualization.py（dc77e55）、main.py（1eb8cc6），以及 2026-12-14～15 本機測試紀錄。本文記錄現行實作，仍待全組確認。

## 2. 研究基本設定

| 項目 | 設定 |
|---|---|
| 研究地區 | 高雄市 |
| 研究開始日期 | 2022-01-01 |
| 研究結束日期 | 2026-12-07 |
| 氣象資料開始日期 | 2022-01-24 |
| 空氣品質測站數量 | 12 |
| 氣象測站代碼 | 467441 |
| 日期格式 | YYYY-MM-DD |
| 時區 | UTC+8 |
| 主要分析時間單位 | 日 |
| 預測方法 | 7 日移動平均 |

## 3. 原始 PM2.5 資料

檔案位置：data/pm25_history.csv

資料來源：環境部環境資料開放平臺。

原始資料筆數：21,347。

### 主要使用欄位

| 欄位名稱 | 建議處理型態 | 單位 | 說明 |
|---|---|---|---|
| siteid | int | 無 | 空氣品質測站代碼 |
| sitename | str | 無 | 空氣品質測站名稱 |
| county | str | 無 | 縣市名稱 |
| itemunit | str | 無 | 原始資料的觀測單位 |
| monitordate | datetime | 無 | 觀測日期 |
| concentration | float | μg/m³ | PM2.5 濃度 |

其他原始欄位：itemid（指標代碼，int）、itemname（指標名稱，str）、itemengname（英文指標名稱，str）。共 9 欄，清理後仍保留原欄位名稱，儲存至 SQLite 的 pm25_station。

本機實測：移除 107 筆缺失濃度，保留 21,240 筆有效紀錄（含 7 筆零濃度）；12 個測站，無重複測站日期紀錄。原始覆蓋率 98.72% 不等於有效濃度覆蓋率。

### 資料處理規則

- 僅保留高雄市資料。
- 僅保留研究期間內的資料。
- 將 monitordate 轉換為日期型態。
- 將 concentration 轉換為數值型態。
- 無法轉換的濃度資料視為缺失值。
- 負數濃度視為無效值。
- 濃度為 0 不應直接視為缺失值。
- 依照 siteid 及 monitordate 檢查重複紀錄。
- 不將缺少的濃度直接填入 0。
- 保留各測站資料，供測站比較分析使用。

### 測站代碼對照

| siteid | sitename |
|---:|---|
| 47 | 美濃 |
| 48 | 橋頭 |
| 49 | 仁武 |
| 50 | 鳳山 |
| 51 | 大寮 |
| 52 | 林園 |
| 53 | 楠梓 |
| 54 | 左營 |
| 56 | 前金 |
| 57 | 前鎮 |
| 58 | 小港 |
| 71 | 復興 |

## 4. 原始逐時氣象資料

檔案位置：data/weather_hourly.csv

資料來源：中央氣象署 XML 資料，經 XPath 解析取得。

原始資料筆數：8,784。

### 欄位說明

| 欄位名稱 | 建議處理型態 | 單位 | 說明 |
|---|---|---|---|
| station_id | str | 無 | 氣象測站代碼 |
| time | datetime | UTC+8 | 逐時觀測時間 |
| temperature | float | °C | 氣溫 |
| humidity | float | % | 相對濕度 |
| wind_speed | float | m/s | 風速 |
| rainfall | float | mm | 降水量 |

### 資料處理規則

- 僅使用氣象測站 467441。
- 將 time 轉換成 datetime。
- 保留正確的 UTC+8 時區。
- 依照 station_id 及 time 檢查重複資料。
- 將氣象觀測欄位轉換為數值。
- 無法轉換的數值視為缺失值。
- 相對濕度有效範圍為 0 至 100。
- 負數風速視為無效值。
- 負數降水量須先確認是否為官方特殊標記。
- 微量降水標記 T 依本專題現行規則轉換為 0 mm。
- 不將所有缺失氣象值直接填入 0。

### 每日資料統計方式（現行實作）

| 欄位 | 每日統計方式 |
|---|---|
| temperature | 有效觀測值平均 |
| humidity | 有效觀測值平均 |
| wind_speed | 有效觀測值平均 |
| rainfall | 每日有效逐時降水量加總 |

各平均值分別要求至少 18 筆有效逐時觀測，否則該欄設為缺失值。

降水量要求至少 24 筆有效逐時觀測才加總，否則設為缺失值。

以上門檻為本專題採用的資料品質規則，並非中央氣象署官方標準。

現行程式依 UTC+8 日曆日期分組，00:00 歸入當天。此為專題採用方式，並非已證實的官方統計定義。

逐時資料中間結果另有 hour_count（當日觀測筆數）、temperature_count、humidity_count、wind_speed_count、rainfall_count（各欄有效筆數），均為整數。原始 8,784 筆聚合成 367 個日期（含兩端不完整日期）；其中 2026 年研究期間保留 341 天。

本機實測：395 筆 T 轉為 0 mm；6 筆風速 X 與 1 筆降雨 -999.5 轉為缺失值。

## 5. 歷史每日氣象資料

檔案位置：

- data/weather_yearly/2022.csv
- data/weather_yearly/2023.csv
- data/weather_yearly/2024.csv
- data/weather_yearly/2025.csv

資料來源：中央氣象署 CODiS。

原始資料總筆數：1,438。

### 原始欄位對照

| 原始欄位 | 統一欄位名稱 | 單位 | 說明 |
|---|---|---|---|
| # stno | station_id | 無 | 氣象測站代碼 |
| yyyymmdd | date | 無 | 觀測日期 |
| TX01 | temperature | °C | 氣溫 |
| RH01 | humidity | % | 相對濕度 |
| WD01 | wind_speed | m/s | 風速 |
| WD02 | wind_direction | ° | 風向 |
| PP01 | rainfall | mm | 降水量 |

風向保留在歷史氣象清理中間結果，但不進入最終每日氣象資料。歷史資料的 -9.8 降雨標記依專題規則轉為 0 mm（本機實測 206 筆）；清理後共 1,438 筆。

### CSV 讀取方式

    df = pd.read_csv(
        csv_file,
        encoding="utf-8-sig",
        comment="*",
        skipinitialspace=True
    )

### 資料處理規則

- 將 yyyymmdd 轉換為日期型態。
- 統一歷史氣象資料與逐時氣象資料的欄位名稱。
- 檢查官方資料特殊數值標記。
- 依照原始資料說明處理微量降雨及缺失值。
- 不將所有負數直接視為無效氣象值，例如氣溫可能為負數。
- 合併 2022 至 2025 年氣象資料。
- 依照日期排序。
- 檢查重複日期及缺失日期。

## 6. 清理後的完整每日氣象資料

實際儲存位置：SQLite 的 weather_daily 資料表。combine_weather_data() 回傳 DataFrame，現行程式未輸出 weather_all_daily.csv。舊有 weather_daily.csv 不屬於目前正式主程式輸出。

負責人：資料分析組員。

### 統一欄位

| 欄位名稱 | 資料型態 | 單位 | 說明 |
|---|---|---|---|
| date | datetime | 無 | 日期 |
| temperature | float | °C | 每日平均氣溫 |
| humidity | float | % | 每日平均相對濕度 |
| wind_speed | float | m/s | 每日平均風速 |
| rainfall | float | mm | 每日累積降水量 |

### 資料合併規則

- 合併歷史每日氣象資料與近期逐時轉換後的每日資料。
- 同一日期僅保留一筆每日氣象紀錄。
- 2022-01-24 至 2025-12-31 採歷史資料（1,438 筆），2026-01-01 至 2026-12-07 採逐時轉每日資料（341 筆）。
- 2025-12-07 至 2025-12-31 共 25 天重疊資料供比對，不重複納入整合。氣溫、濕度、風速平均絕對差異分別約 0.0571 °C、0.3477 個百分點、0.0256 m/s；24 天有效降雨比較差異為 0 mm。此比對不代表已確認所有日期的官方統計定義。
- 保留實際缺失值，不自行產生不存在的觀測資料。
- 依照 date 由早至晚排序。
- 理論日期範圍為 2022-01-24 至 2026-12-07，共 1,779 天。

實測 1,779 筆，無重複日期；研究起始 23 天無氣象資料，2026-04-27 降雨量缺失，其餘整合氣象欄位無缺失。

## 7. 清理後的每日 PM2.5 資料

實際輸出位置：data/pm25_daily.csv（1,780 筆）

負責人：資料分析組員。

| 欄位名稱 | 資料型態 | 單位 | 說明 |
|---|---|---|---|
| date | datetime | 無 | 觀測日期 |
| pm25 | float | μg/m³ | 當日各有效測站濃度的平均值 |
| station_count | int | 站 | 當日具有效濃度的測站數量 |

### 統計方式

先處理無效濃度，再依日期使用 groupby() 進行統計。

每日 PM2.5 使用各有效測站濃度的算術平均值。

station_count 統計具有有效濃度的不同測站數量，本機實測每日 7～12 站。

此平均值為本專題的多測站平均指標，不代表人口加權暴露濃度或官方全市平均指標。

## 8. 最終整合資料

實際輸出位置：data/merged_data.csv（1,757 筆）

負責人：資料分析組員。

用途：提供統計分析、相關性分析、資料庫儲存及視覺化使用。

### 統一欄位

| 欄位名稱 | 資料型態 | 單位 | 說明 |
|---|---|---|---|
| date | datetime | 無 | 觀測日期 |
| pm25 | float | μg/m³ | 每日 PM2.5 平均濃度 |
| station_count | int | 站 | 當日有效測站數量 |
| temperature | float | °C | 每日平均氣溫 |
| humidity | float | % | 每日平均相對濕度 |
| wind_speed | float | m/s | 每日平均風速 |
| rainfall | float | mm | 每日累積降水量 |
| year | int | 年 | 觀測年份 |
| month | int | 月 | 觀測月份 |
| season | str | 無 | 觀測季節 |

### 季節分類規則

| 季節 | 月份 |
|---|---|
| 春季 | 3、4、5 |
| 夏季 | 6、7、8 |
| 秋季 | 9、10、11 |
| 冬季 | 12、1、2 |

### 資料合併規則

- 以 date 作為合併欄位。
- 使用 Pandas merge() 的 inner join，並以 validate="one_to_one" 驗證日期一對一。
- 合併後每個日期僅能有一筆紀錄。
- 各項統計依分析目的排除必要欄位的缺失值。
- 不因單一氣象欄位缺失而直接刪除所有其他可用資料。
- 記錄合併前、合併後及各項分析的有效資料筆數。
- 相關性分析使用的數值欄位為 pm25、temperature、humidity、wind_speed、rainfall。
- 相關性不代表因果關係。

## 9. 統計及預測輸出規格

分析 CSV 統一存放於 data/，使用 UTF-8-SIG 編碼。以下筆數為固定研究資料的本機實測結果。

### 9.1 各測站統計（station_statistics.csv，12 筆）

| 欄位 | 型態 | 說明 |
|---|---|---|
| siteid | int | 測站代碼 |
| sitename | str | 測站名稱 |
| pm25 | float | 測站有效濃度平均 |
| min_pm25 | float | 測站最低濃度 |
| max_pm25 | float | 測站最高濃度 |
| record_count | int | 有效觀測筆數 |

濃度單位均為 μg/m³，按平均濃度由高到低排列。

### 9.2 年度、月份、季節與降雨比較統計

| CSV 檔名 | 第一欄 | 型態 | 筆數 |
|---|---|---|---:|
| yearly_statistics.csv | year | int | 5 |
| monthly_statistics.csv | month | int | 12 |
| seasonal_statistics.csv | season | str | 4 |
| rainfall_statistics.csv | rain_type | str | 2 |

其餘共同欄位依序如下：

| 欄位 | 型態 | 說明 |
|---|---|---|
| mean_pm25 | float | 平均濃度 |
| max_pm25 | float | 最大濃度 |
| min_pm25 | float | 最小濃度 |
| median_pm25 | float | 中位數 |
| std_pm25 | float | 樣本標準差（Pandas std） |
| valid_days | int | 有效日期筆數 |

濃度及標準差單位均為 μg/m³，統計數值四捨五入至小數第二位。年度、月份及季節統計以 1,780 筆每日 PM2.5 資料為基礎；月份按跨年相同月份分組，而非逐年月分組。2026 年只統計至 12 月 7 日。

降雨比較以合併資料為基礎，排除 rainfall 或 pm25 缺失的日期；rainfall > 0 為降雨日，rainfall == 0 為非降雨日（含微量降雨轉零）。實測降雨日 367 天、非降雨日 1,389 天，排除 1 天。

### 9.3 相關係數矩陣（correlation_matrix.csv，5 筆）

第一欄 variable 為變數名稱（str），後續依序為 pm25、temperature、humidity、wind_speed、rainfall（float，無單位）。矩陣本體為 5×5，採 Pearson 相關係數；各變數對使用共同有效觀測。CSV 保留計算精度，終端機顯示四位小數。與 PM2.5 的有效比較筆數：氣溫、濕度、風速各 1,757，降雨 1,756。

### 9.4 趨勢預測（pm25_prediction.csv，1,802 筆）

| 欄位 | 型態 | 說明 |
|---|---|---|
| date | datetime | 日曆日期（CSV YYYY-MM-DD） |
| pm25 | float | 實際每日平均濃度 |
| station_count | 數值，可缺失 | 有效測站數 |
| moving_average_7 | float | 含當日的近七日平均 |
| predicted_pm25 | float | 前七日平均，作為當日預測 |
| error | float | 實際濃度減去預測濃度 |

濃度及誤差單位為 μg/m³。先依日期排序並用 asfreq("D") 補齊研究日期，缺失值不補零；rolling(window=7, min_periods=7) 要求七天皆有有效濃度，shift(1) 將移動平均向後移一天。僅就實際與預測均有效的日期計算 MAE（絕對誤差平均）及 RMSE（平方誤差平均開根號）。

實測有效比較 1,689 天，MAE 4.71、RMSE 6.31。2026-12-08 預測值 17.64 μg/m³ 僅於終端機顯示，未新增到 CSV 或 SQLite；尚未與當日實測值比對。此為基礎短期單變量預測，未納入氣象因素，未設獨立測試期間或比較其他模型。

## 10. SQLite 資料庫規格

資料庫位置：database/air_quality.db。

| 資料表 | 欄位來源 | 實測筆數 |
|---|---|---:|
| pm25_station | 第 3 節清理後原始欄位 | 21,240 |
| pm25_daily | 第 7 節每日 PM2.5 | 1,780 |
| weather_daily | 第 6 節整合每日氣象 | 1,779 |
| merged_daily | 第 8 節合併資料 | 1,757 |
| yearly_statistics | 年度統計 CSV | 5 |
| monthly_statistics | 月份統計 CSV | 12 |
| seasonal_statistics | 季節統計 CSV | 4 |
| rainfall_statistics | 降雨比較 CSV | 2 |
| correlation_matrix | 相關矩陣 CSV（含 variable） | 5 |
| pm25_prediction | 預測 CSV | 1,802 |

主要四張表直接由 DataFrame 儲存；其餘六張表重新讀取 CSV 後儲存。皆使用 Pandas to_sql(if_exists="replace", index=False)，重複執行會重建同名資料表，而非累加資料。SQLite 欄位宣告型態由 Pandas 推定，缺失值以 NULL 儲存；日期欄位可能含時間或為日期文字，不宣稱所有欄位均為固定 YYYY-MM-DD TEXT。程式未明確宣告主鍵或外鍵，唯一性由清理及驗證程序檢查。

本機實測：10 張資料表，PRAGMA integrity_check 回傳 ok，程式日期驗證通過。實際 SQLite 欄位宣告型態可使用 PRAGMA table_info(資料表名稱) 查詢。

## 11. 視覺化資料來源

| 方法 | data/ 讀取檔案 | charts/ 輸出檔案 |
|---|---|---|
| plot_pm25_trend() | pm25_daily.csv | pm25_trend.png |
| plot_pm25_yearly() | yearly_statistics.csv | pm25_yearly.png |
| plot_pm25_monthly() | monthly_statistics.csv | pm25_monthly.png |
| plot_pm25_station() | station_statistics.csv | pm25_station.png |
| plot_pm25_season() | pm25_daily.csv | pm25_season.png |
| plot_weather_scatter() | merged_data.csv | weather_scatter.png |
| plot_correlation_heatmap() | correlation_matrix.csv | correlation_heatmap.png |
| plot_rainfall_comparison() | rainfall_statistics.csv | rainfall_comparison.png |
| plot_pm25_prediction() | pm25_prediction.csv | pm25_prediction.png |

圖表為 PNG、300 DPI，中文字型設定 Microsoft JhengHei。正式圖表使用本次分析輸出，而非原始資料；預測圖展示研究期間最後 90 天的實際與歷史預測濃度。2026 年年度比較須註明截止日期。九張圖已成功輸出，圖表顯示品質及其他電腦字型仍待驗收。

## 12. 模組介面

### DataCrawler

| 方法 | 回傳值 |
|---|---|
| show_info() | 無 |
| collect_pm25(refresh=False) | PM2.5 DataFrame |
| download_weather(refresh=False) | XML Path |
| parse_weather_xml(refresh=False) | 逐時氣象 DataFrame |
| extract_weather_zip(refresh=False) | 年度 CSV Path 清單 |

refresh=True 分別控制重新下載 PM2.5、重新下載 XML、重新解析 XML、重新解壓 ZIP。重新解析 XML 不強制下載已有 XML；缺少 XML 時才下載。主程式呼叫 collect_pm25、parse_weather_xml、extract_weather_zip，優先使用固定資料。

### DataAnalyzer

所有方法以物件 analyzer 呼叫，下表省略 self；除另有說明外，回傳 DataFrame。

| 方法 | 輸入／功能 |
|---|---|
| load_pm25() | 讀取 pm25_history.csv，找不到時回傳 None |
| clean_pm25(df) | 原始 PM2.5 → 清理後各測站資料 |
| calculate_daily_pm25(df) | 清理後 PM2.5 → 每日資料及 CSV |
| calculate_station_pm25(df) | 清理後 PM2.5 → 測站統計及 CSV |
| analyze_yearly(daily_data) | 每日 PM2.5 → 年度統計及 CSV |
| analyze_monthly(daily_data) | 每日 PM2.5 → 月份統計及 CSV |
| analyze_seasonal(daily_data) | 每日 PM2.5 → 季節統計及 CSV |
| predict_pm25(daily_data) | 每日 PM2.5 → 預測資料及 CSV |
| load_weather_yearly() | 讀取四年度 CSV |
| clean_weather_yearly(df) | 清理歷史氣象 |
| load_weather_hourly() | 讀取 weather_hourly.csv，找不到時回傳 None |
| clean_weather_hourly(df) | 清理逐時氣象 |
| calculate_daily_weather(df) | 清理後逐時資料 → 每日資料 |
| compare_weather_overlap(yearly, daily) | 比對重疊日期，回傳比對資料 |
| combine_weather_data(yearly, daily) | 歷史及近期每日氣象 → 整合氣象 |
| merge_data(daily_data, combined_weather) | 每日 PM2.5、整合氣象 → 合併資料及 CSV |
| save_to_database(clean_data, daily_data, combined_weather, merged_data) | 儲存主要四表，無回傳值 |
| analyze_correlation(merged_data) | 相關矩陣及 CSV |
| analyze_rainfall(merged_data) | 降雨比較及 CSV |
| save_statistics_to_database() | 讀取六個統計／預測 CSV 儲存資料表，無回傳值 |
| verify_database() | 驗證資料庫，回傳 bool |
| query_by_date(start_date, end_date) | 指定日期範圍查詢 |
| query_seasonal_statistics() | 季節統計查詢 |
| query_high_pollution(threshold=35) | 依指定濃度門檻查詢 |

DataAnalyzer 無 run() 方法。主程式依上表至 verify_database 的順序執行，另三項查詢方法可獨立使用。分析模組自行讀取第一階段準備的 CSV，並非直接接收 crawler 的回傳值。若必要 CSV 讀取失敗或資料庫驗證失敗，主程式停止，不接續視覺化。

### DataVisualizer

    visualizer = DataVisualizer()
    visualizer.run()

run() 無需參數，依第 11 節順序呼叫九個繪圖方法，讀取 data/ 中的正式分析 CSV 並輸出 charts/；沒有明確回傳值。主程式不需將 merged_data 當作 run() 參數。

## 13. 共同開發規則

- Python 統一欄位使用英文小寫及底線；原始欄位如 monitordate、concentration、# stno 等依來源保留，清理及整合階段才轉換。
- 不任意修改其他組員負責的程式或更改共同欄位。
- 圖表、SQLite、CSV 分別儲存於 charts/、database/、data/。
- CSV 使用 UTF-8-SIG；保留原始資料及固定研究版本，不以重新下載資料覆蓋。
- 任何資料規則變更須同步通知組員並更新 README、測試報告及本文件。
- 不上傳 API Key、config.py、大型原始資料及產生的輸出檔案。
- 所有統計使用實際有效資料；相關性不代表因果關係。

本文件記錄現行程式及本機實測結果。全組最終規格、跨電腦測試及 SQLite 實際欄位宣告型態仍待確認。
