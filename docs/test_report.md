# 程式功能測試與資料完整性紀錄

## 1. 測試基本資訊

- 專題名稱：高雄市空氣品質與氣象因素分析及趨勢預測
- 測試紀錄整理日期：2026-12-15
- 作業系統：Windows
- 開發工具：Visual Studio Code
- 程式語言：Python（最終測試環境 3.12.9）
- 終端機：PowerShell
- 版本控制：Git、GitHub
- 測試範圍：資料擷取、清理、統計、預測、SQLite、視覺化、主程式整合及版本控制保護。
- 正式研究期間：2022-01-01 至 2026-12-07
- TC-01 至 TC-10 保留原 2026-12-09 測試紀錄；後續補測以 TC-11 起記錄。

## 2. 功能測試紀錄

### TC-01：API 金鑰設定檢查

| 項目 | 內容 |
|---|---|
| 測試目的 | 確認程式能讀取 API 金鑰設定 |
| 測試輸入 | config.py |
| 測試指令 | python crawler.py |
| 預期結果 | 兩個 API 金鑰設定狀態皆為 True |
| 實際結果 | 環境部：True；氣象署：True |
| 測試結果 | 通過 |
| 備註 | 僅確認金鑰已設定，不代表 API 授權驗證成功 |

### TC-02：PM2.5 歷史資料讀取

| 項目 | 內容 |
|---|---|
| 測試目的 | 確認程式能讀取本機 PM2.5 歷史資料 |
| 測試輸入 | data/pm25_history.csv |
| 預期結果 | 成功讀取研究期間內的資料 |
| 實際資料筆數 | 21,347 |
| 實際測站數量 | 12 |
| 最早日期 | 2022-01-01 |
| 最新日期 | 2026-12-07 |
| 測試結果 | 通過 |

### TC-03：氣象 XML 檔案讀取

| 項目 | 內容 |
|---|---|
| 測試目的 | 確認程式能取得本機 XML 檔案 |
| 測試輸入 | data/weather.xml |
| 預期結果 | 成功取得 XML 檔案位置 |
| 實際檔案大小 | 214,182,690 Bytes |
| 測試結果 | 通過 |
| 備註 | 本次使用既有 XML，未重新驗證 API 下載 |

### TC-04：XPath 氣象資料解析

| 項目 | 內容 |
|---|---|
| 測試目的 | 確認能從 XML 擷取指定氣象站資料 |
| 測試輸入 | data/weather.xml |
| 指定測站 | 467441 |
| 測試方法 | parse_weather_xml(refresh=True) |
| 預期結果 | 成功解析逐時氣象資料並儲存 CSV |
| 實際資料筆數 | 8,784 |
| 實際欄位數量 | 6 |
| 最早時間 | 2025-12-07T01:00:00+08:00 |
| 最新時間 | 2026-12-08T00:00:00+08:00 |
| 輸出檔案 | data/weather_hourly.csv |
| 測試結果 | 通過 |

### TC-05：歷史氣象 ZIP 與年度 CSV 處理

| 項目 | 內容 |
|---|---|
| 測試目的 | 確認程式能取得四個年度氣象 CSV |
| 測試輸入 | data/weather_zip/ |
| 預期結果 | 取得 2022～2025 年共四個年度 CSV |
| 實際結果 | 成功取得四個年度 CSV 路徑 |
| 測試結果 | 本機既有 CSV 讀取通過 |
| 備註 | 本項為既有 CSV 讀取測試；強制解壓縮已另於 TC-23 補測 |

### TC-06：PM2.5 資料完整性檢查

| 項目 | 預期結果 | 實際結果 |
|---|---:|---:|
| 測站數量 | 12 | 12 |
| 重複資料筆數 | 0 | 0 |
| 理論資料筆數 | 21,624 | 21,624 |
| 實際資料筆數 | 依來源資料而定 | 21,347 |
| 理論日期數量 | 1,802 | 1,802 |
| 實際日期數量 | 依來源資料而定 | 1,780 |
| 缺少日期數量 | 如實統計 | 22 |
| 資料筆數差額 | 如實統計 | 277 |
| 資料覆蓋率 | 正確計算 | 98.72% |

測試結果：通過，成功辨識資料缺少情形。

### TC-07：逐時氣象資料完整性檢查

| 項目 | 實際結果 |
|---|---:|
| 資料筆數 | 8,784 |
| 測站數量 | 1 |
| 重複資料筆數 | 0 |
| 原始欄位空值數量 | 0 |

測試結果：通過基礎完整性檢查。

備註：原始資料中的特殊數值及文字標記，仍須於資料清理階段進行有效性檢查。

### TC-08：歷史氣象資料完整性檢查

| 年份 | 實際筆數 | 無法辨識日期 |
|---|---:|---:|
| 2022 | 342 | 0 |
| 2023 | 365 | 0 |
| 2024 | 366 | 0 |
| 2025 | 365 | 0 |
| 合計 | 1,438 | 0 |

2022 年歷史氣象資料自 1 月 24 日開始，因此相較於完整研究期間，缺少 1 月 1 日至 1 月 23 日，共 23 天。

測試結果：通過，成功辨識實際資料範圍。

### TC-09：GitHub 敏感資料保護測試

| 項目 | 內容 |
|---|---|
| 測試目的 | 避免 API 金鑰及大型原始資料被提交 |
| 測試方式 | git check-ignore -v |
| config.py | 已忽略 |
| data/weather.xml | 已忽略 |
| data/pm25_history.csv | 已忽略 |
| data/weather_zip/ | 已忽略 |
| data/weather_yearly/ | 已忽略 |
| data/weather.xml.tmp | 已忽略 |
| 測試結果 | 通過 |

### TC-10：main.py 資料擷取模組整合測試

| 項目 | 內容 |
|---|---|
| 測試目的 | 確認主程式能正常呼叫 DataCrawler |
| 測試指令 | python main.py |
| 預期結果 | 成功取得三類研究資料 |
| PM2.5 資料筆數 | 21,347 |
| 逐時氣象資料筆數 | 8,784 |
| 歷史氣象 CSV 數量 | 4 |
| 程式執行錯誤 | 無 |
| 測試結果 | 通過 |

## 3. 資料缺少情形

### 3.1 PM2.5 缺少日期

共 22 天：

- 2022：08-29
- 2023：07-09、08-31、10-25、11-30、12-01 至 12-09
- 2024：06-06、06-23、08-31、09-01
- 2025：02-02
- 2026：04-30、05-09、06-30

缺少紀錄共 277 筆，其中 264 筆為 22 天所有測站皆無紀錄，另有 13 筆為個別測站紀錄缺少。

缺少資料的原因尚未確認，不直接將缺少的 PM2.5 濃度填入 0。

### 3.2 歷史氣象缺少日期

2022-01-01 至 2022-01-23，共 23 天。

正式分析採日期 inner join，合併後共 1,757 筆。

## 4. GitHub 開發紀錄

| Commit | 開發內容 |
|---|---|
| fcea903 | 建立專案共同開發環境與 API 設定 |
| b4b5cbf | 建立 DataCrawler 類別與 PM2.5 歷史資料擷取方法 |
| feb030f | 完成氣象資料擷取、XML 解析及資料完整性檢查 |
| 187d4ff | 建立 main 主程式與資料擷取模組整合 |
| 558197f | 完善專案 README 與安裝操作說明 |

| ce06b00 | 主程式資料分析與 SQLite 整合 |
| 1eb8cc6 | 主程式視覺化整合 |
| 80dac9b | 更新 README |
| 4ae1e59 | 更新資料欄位字典 |

## 5. 完整系統與補充測試（2026-12-14 至 2026-12-15）

下表整理實際終端機紀錄；通過代表所列檢查項目符合預期，不代表所有可能輸入或統計公式均已獨立驗證。測試資料與正式研究資料分開保存。

| 編號 | 測試輸入／操作 | 預期結果 | 實際結果 | 判定 |
|---|---|---|---|---|
| TC-11 | `python -m py_compile crawler.py analysis.py visualization.py main.py`；匯入分析、視覺化類別 | 語法及匯入正常 | 成功 | 通過 |
| TC-12 | `clean_pm25()`；21,347 筆原始紀錄 | 排除無效濃度及日期，保留有效零值 | 移除 107 筆缺失濃度，保留 21,240 筆，其中零值 7 筆；無負值、無效日期或重複紀錄 | 通過 |
| TC-13 | `calculate_daily_pm25()`、`calculate_station_pm25()` | 每日與各測站統計正常 | 1,780 日、12 測站；每日有效測站數 7～12 | 通過 |
| TC-14 | `clean_weather_yearly()`；1,438 筆 | 微量降雨轉零，排除不合規資料 | -9.8 共 206 筆轉零；保留 1,438 筆，無缺失或重複日期 | 通過 |
| TC-15 | `clean_weather_hourly()`；8,784 筆 | 特殊標記依規格處理 | T 共 395 筆轉零；6 筆風速 X 及 1 筆負降雨 -999.5 轉缺失；保留 8,784 筆 | 通過 |
| TC-16 | `calculate_daily_weather()`、`compare_weather_overlap()`、`combine_weather_data()` | 依日曆日期統計、比較重疊並按年度分界整合 | 初步 367 日；重疊 25 日；正式整合 1,779 日，無重複日期，降雨缺失 1 日 | 通過 |
| TC-17 | `merge_data()` | 按日期一對一內連接 | 1,757 筆；降雨缺失 1 筆，其餘欄位無缺失 | 通過 |
| TC-18 | 年、月、季、相關性、降雨比較方法 | 產出統計 CSV 並排除不適用缺失值 | 年 5、月 12、季 4、相關矩陣 5×5、降雨比較 2 類；見下節 | 通過（輸出與筆數） |
| TC-19 | `predict_pm25()` | 前七日完整資料預測當日，計算 MAE、RMSE | 有效比較 1,689 日，MAE 4.71、RMSE 6.31；12/08 預測 17.64 | 通過（執行及邏輯審查） |
| TC-20 | `save_to_database()`、`save_statistics_to_database()`、`verify_database()` | 建立 10 表，完整性 ok | 10 表筆數符合預期，重複或無效日期檢查為 0，PRAGMA integrity_check 為 ok | 通過 |
| TC-21 | `DataVisualizer.run()`、`python main.py` | 三階段完成、輸出九類圖表 | 全部階段成功，9 張 PNG | 通過（輸出） |
| TC-22 | 獨立資料夾強制 API 下載及新 XML 解析 | 真實連線、產出測試檔案 | 環境部 21,347 筆；氣象 XML 214,161,427 Bytes，解析 8,784 筆 | 通過 |
| TC-23 | 複製四年度 ZIP 與 CSV 至測試資料夾，`extract_weather_zip(refresh=True)` | 強制解壓縮四檔，與原始 CSV 雜湊一致 | 2022～2025 四檔均 PASS | 通過 |
| TC-24 | 主程式重複執行、前後 SHA256 比對 | 11 個 CSV 一致；資料庫筆數不累加；九圖重新輸出 | Compare-Object 無輸出；10 表筆數相同、完整性 ok；九圖更新時間 | 通過 |
| TC-25 | API 測試後正式資料保護檢查 | 11 個正式 CSV 與先前雜湊一致 | 11/11 PASS；正式 XML 大小仍為 214,182,690 Bytes | 通過（CSV）；XML 僅大小檢查 |
| TC-26 | 匯入清單比對、`python --version`、`python -m pip check` | 直接使用的第三方套件均列入需求，無相依衝突 | Python 3.12.9；No broken requirements found. | 通過（現有環境） |
| TC-27 | `git check-ignore -v`、`git ls-files`、`git status` | 指定敏感檔案及輸出未被目前版本追蹤 | 9 項忽略規則生效；17 個追蹤檔案；工作區乾淨 | 通過（目前版本） |

## 6. 統計與資料庫驗證明細

### 6.1 氣象整合

- 2022-01-24～2025-12-31：歷史每日資料 1,438 筆；2026-01-01～12-07：逐時轉每日 341 筆。
- 每日氣溫、濕度及風速各至少 18 筆有效觀測；降雨至少 24 筆。以 UTC+8 日曆日期分組。2026-04-27 降雨只有 23 筆有效值，保留缺失；2026-11-23 風速 18 筆有效值，保留平均值。
- 重疊期間 2025-12-07～12-31 共 25 日；氣溫、濕度、風速平均絕對差異分別約 0.05714 °C、0.34768 百分點、0.02558 m/s；降雨 24 日有效比較，平均絕對差異 0 mm。此結果僅代表重疊樣本。

### 6.2 統計輸出核對

| 年度 | 平均 PM2.5（μg/m³） | 有效日數 |
|---|---:|---:|
| 2022 | 18.61 | 364 |
| 2023 | 18.25 | 352 |
| 2024 | 18.22 | 362 |
| 2025 | 17.42 | 364 |
| 2026（至 12/07） | 15.83 | 338 |

月份平均值（1～12 月，μg/m³）：29.09、26.75、23.80、19.51、14.38、7.21、7.57、8.67、12.26、17.49、22.99、24.03。

季節平均值（春、夏、秋、冬）：19.24、7.82、17.58、26.82 μg/m³。

| 氣象因素 | Pearson r | 有效比較日數 |
|---|---:|---:|
| 氣溫 | -0.6558 | 1,757 |
| 相對濕度 | -0.2927 | 1,757 |
| 風速 | -0.4228 | 1,757 |
| 降雨 | -0.2291 | 1,756 |

降雨日 367 日平均 10.95 μg/m³；非降雨日 1,389 日平均 19.24 μg/m³；排除 1 日降雨缺失。相關性與群組差異不等同因果關係。

### 6.3 預測驗證

經程式碼審查，`asfreq("D")` 補齊日曆日期但不補零；`rolling(window=7, min_periods=7).mean().shift(1)` 使用前七日預測當日。MAE 為平均絕對誤差，RMSE 為均方根誤差，單位均為 μg/m³。歷史比較 1,689 日；MAE 4.71，RMSE 6.31。2026-12-08 預測 17.64，僅終端機輸出，未新增至歷史預測 CSV，且未與當日實測比較。無獨立測試期間及其他方法比較；未使用氣象變數預測。

### 6.4 SQLite 驗證

| 資料表 | 預期與實際筆數（相同） |
|---|---:|
| pm25_station | 21,240 |
| pm25_daily | 1,780 |
| weather_daily | 1,779 |
| merged_daily | 1,757 |
| yearly_statistics | 5 |
| monthly_statistics | 12 |
| seasonal_statistics | 4 |
| rainfall_statistics | 2 |
| correlation_matrix | 5 |
| pm25_prediction | 1,802 |

兩次執行均為 10 張表；程式採 `if_exists="replace"`，無筆數累加。完整性檢查 ok，但未逐列比對資料庫內容或獨立驗證全部 SQL 查詢。

### 6.5 圖表輸出驗證

2026-12-14 兩次完整執行皆產生下列檔案；兩次檔案大小相同，第二次修改時間為 15:51:39～15:51:41。

| PNG | 大小（Bytes） |
|---|---:|
| pm25_trend.png | 716599 |
| pm25_yearly.png | 97852 |
| pm25_monthly.png | 119268 |
| pm25_station.png | 143332 |
| pm25_season.png | 105476 |
| weather_scatter.png | 1390837 |
| correlation_heatmap.png | 188302 |
| rainfall_comparison.png | 105270 |
| pm25_prediction.png | 373344 |

檔案大小一致不代表像素或 SHA256 一致；圖表文字、排版及顯示品質仍需人工驗收。組員視覺化測試另見 [test_report_visualization.md](test_report_visualization.md)。

## 7. 可重現測試操作

### 7.1 API 與 ZIP 隔離測試（TC-22、TC-23）

於專案根目錄執行 PowerShell，先建立測試資料夾。使用有效 API Key，但不得輸出或提交金鑰。以下為已執行操作的整理版本，非新增測試紀錄。

```powershell
New-Item -ItemType Directory -Path "../AirQuality_API_Test" -Force
@'
from pathlib import Path
from crawler import DataCrawler
crawler = DataCrawler()
crawler.data_folder = Path("../AirQuality_API_Test").resolve()
print(len(crawler.collect_pm25(refresh=True)))
xml = crawler.download_weather(refresh=True)
print(xml.stat().st_size)
df = crawler.parse_weather_xml(refresh=True)
print(len(df), df["time"].min(), df["time"].max())
'@ | python -
```

2026-12-14 實際下載：環境部 12 測站各兩頁，每頁 1,000 筆，共取得 24,000 筆，篩選整理後 21,347 筆，測試 CSV 1,449,499 Bytes。氣象 XML 214,161,427 Bytes，CSV 438,562 Bytes，8,784 筆，期間 2025-12-13T01:00:00+08:00～2026-12-14T00:00:00+08:00。新資料期間較正式快照晚六天；不得替換正式資料。API 成功僅代表當次可用。

```powershell
New-Item -ItemType Directory -Path "../AirQuality_API_Test/weather_zip" -Force
New-Item -ItemType Directory -Path "../AirQuality_API_Test/weather_yearly" -Force
Copy-Item "data/weather_zip/*.zip" "../AirQuality_API_Test/weather_zip"
Copy-Item "data/weather_yearly/*.csv" "../AirQuality_API_Test/weather_yearly"
@'
from pathlib import Path
from crawler import DataCrawler
crawler = DataCrawler()
crawler.data_folder = Path("../AirQuality_API_Test").resolve()
for file in crawler.extract_weather_zip(refresh=True):
    print(file.name, file.stat().st_size)
'@ | python -
foreach ($year in 2022..2025) {
    $a = (Get-FileHash "data/weather_yearly/$year.csv").Hash
    $b = (Get-FileHash "../AirQuality_API_Test/weather_yearly/$year.csv").Hash
    Write-Output "$year : $($a -eq $b)"
}
```

2026-12-15 實際四個年度皆顯示解壓縮完成，大小依序 27,028、28,592、28,660、28,592 Bytes；四個 SHA256 比對皆 PASS。

### 7.2 重複執行與正式資料保護（TC-24、TC-25）

```powershell
$files = @(
    "data/pm25_history.csv", "data/weather_hourly.csv",
    "data/pm25_daily.csv", "data/merged_data.csv",
    "data/station_statistics.csv", "data/yearly_statistics.csv",
    "data/monthly_statistics.csv", "data/seasonal_statistics.csv",
    "data/correlation_matrix.csv", "data/rainfall_statistics.csv",
    "data/pm25_prediction.csv"
)
$before = Get-FileHash -Path $files -Algorithm SHA256
python main.py
$after = Get-FileHash -Path $files -Algorithm SHA256
Compare-Object -ReferenceObject $before -DifferenceObject $after -Property Path,Hash
```

實際比對無輸出。API 測試後曾因 PowerShell 暫存變數為 Null 而無法比對，之後使用先前紀錄的 11 個 SHA256 重新核對，全部 PASS。XML 僅確認大小一致，無下載前雜湊基準。

### 7.3 套件與 Git（TC-26、TC-27）

```powershell
python --version
python -m pip check
Select-String -Path crawler.py,analysis.py,visualization.py,main.py,check_data.py -Pattern '^\s*(import|from)\s+'
git check-ignore -v config.py .env data/pm25_history.csv data/weather.xml data/weather_hourly.csv data/weather_zip/ data/weather_yearly/ database/air_quality.db charts/pm25_trend.png
git ls-files
git status
```

實際直接使用的第三方套件 requests、pandas、lxml、matplotlib、seaborn 均已列入 requirements.txt。尚未在乾淨環境重新安裝驗證；目前版本未追蹤上述敏感檔案，但未查核全部歷史 Commit 或原始碼中是否存在硬編碼金鑰。

## 8. 尚待驗收與測試限制

- [ ] 全組確認最終研究規格及文件。
- [ ] 九類圖表人工顯示品質驗收。
- [ ] 其他組員以固定研究資料在不同電腦執行完整系統（含乾淨套件安裝及無金鑰本機模式）。
- [ ] Git 歷史敏感資料檢查。
- [ ] 最終 Pull Request 合併後驗收。

未完成項目不列為通過。尚未執行 API 失敗、網路中斷、損壞 ZIP 等異常情境測試；本報告不宣稱已完成全部邊界情況測試。統計結果以實際執行紀錄及程式邏輯核對為基礎，未獨立重新計算全部指標。預測功能依組員 1 決定保留為基礎短期預測，其研究限制須於書面報告揭露。
