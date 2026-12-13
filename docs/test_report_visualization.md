# 資料視覺化模組測試報告

## 1. 基本資訊

- 專題名稱：高雄市空氣品質與氣象因素分析及趨勢預測
- 負責組員：蔡昀橙（組員 B）
- 測試模組：visualization.py
- 開發分支：feature/visualization
- 開發環境：Windows、VS Code、PowerShell、Python
- 使用套件：Pandas、Matplotlib、Seaborn
- 研究期間：2022-01-01 至 2026-12-07

## 2. 測試目的

確認資料視覺化模組能正確讀取資料分析模組輸出的 CSV 檔案，產生九類正式圖表，並提供主程式統一呼叫的介面。

## 3. 功能測試結果

| 編號 | 測試項目 | 測試結果 |
|---|---|---|
| T01 | 正式 CSV 資料讀取 | 通過 |
| T02 | 每日 PM2.5 趨勢圖 | 通過 |
| T03 | 年度平均濃度比較圖 | 通過 |
| T04 | 月份平均濃度比較圖 | 通過 |
| T05 | 各測站平均濃度比較圖 | 通過 |
| T06 | 四季濃度箱型圖 | 通過 |
| T07 | 氣象因素散布圖 | 通過 |
| T08 | 相關性熱力圖 | 通過 |
| T09 | 降雨日與非降雨日比較圖 | 通過 |
| T10 | PM2.5 趨勢預測圖 | 通過 |
| T11 | DataVisualizer 模組匯入 | 通過 |
| T12 | run() 統一呼叫介面 | 通過 |
| T13 | 九張正式圖表重新產生 | 通過 |
| T14 | PNG 300 DPI 解析度檢查 | 通過 |
| T15 | 移除測試方法後重新執行 | 通過 |
| T16 | main.py 主程式整合測試 | 尚未執行 |

測試結果依組員本機執行回報及已提供的圖表畫面記錄，完整終端機測試紀錄另行保留。

## 4. 正式圖表輸出清單

| 圖表名稱 | 輸出檔案 |
|---|---|
| 每日濃度趨勢圖 | pm25_trend.png |
| 年度平均濃度圖 | pm25_yearly.png |
| 月份平均濃度圖 | pm25_monthly.png |
| 測站濃度比較圖 | pm25_station.png |
| 四季濃度箱型圖 | pm25_season.png |
| 氣象因素散布圖 | weather_scatter.png |
| 相關性熱力圖 | correlation_heatmap.png |
| 降雨日比較圖 | rainfall_comparison.png |
| 趨勢預測圖 | pm25_prediction.png |

輸出位置：charts/

輸出格式：PNG，300 DPI。

## 5. 統計結果核對

### 年度平均濃度

| 年度 | PM2.5（μg/m³） |
|---|---:|
| 2022 | 18.61 |
| 2023 | 18.25 |
| 2024 | 18.22 |
| 2025 | 17.42 |
| 2026 | 15.83 |

2026 年資料統計至 12 月 7 日，並非完整年度。

### 月份及測站統計

- 平均濃度最高月份：1 月，29.09 μg/m³。
- 平均濃度最低月份：6 月，7.21 μg/m³。
- 平均濃度最高測站：大寮，19.61 μg/m³。
- 平均濃度最低測站：美濃，13.87 μg/m³。
- 測站數量：12 站。

### 降雨日比較

| 分類 | 平均濃度（μg/m³） | 有效天數 |
|---|---:|---:|
| 降雨日 | 10.95 | 367 |
| 非降雨日 | 19.24 | 1389 |

有效比較天數共 1756 天。

### 氣象因素相關係數

| 氣象因素 | 與 PM2.5 的相關係數 |
|---|---:|
| 氣溫 | -0.66 |
| 相對濕度 | -0.29 |
| 風速 | -0.42 |
| 降雨量 | -0.23 |

相關係數不代表因果關係。

## 6. 問題修正紀錄

| 問題 | 修正方式 |
|---|---|
| 年度及月份圖表重複計算統計資料 | 改為直接讀取正式統計 CSV |
| 每日趨勢圖出現研究期間以外的年份刻度 | 限制 X 軸日期範圍 |
| 熱力圖出現多餘的 variable 字樣 | 移除不必要的座標軸名稱 |
| 初期測試方法仍保留於正式程式 | 移除六個初期測試方法 |
| 多個繪圖方法需要分別呼叫 | 建立 run() 統一呼叫介面 |

## 7. 測試指令

```powershell
py visualization.py
```

```powershell
py -c "from visualization import DataVisualizer; print('模組匯入成功')"
```

```powershell
py -c "from visualization import DataVisualizer; DataVisualizer().run()"
```

```powershell
Get-ChildItem .\charts\*.png | Where-Object { $_.Name -notlike "*_test.png" } | Select-Object Name, Length, LastWriteTime
```

```powershell
py -c "from PIL import Image; from pathlib import Path; [print(p.name, Image.open(p).info.get('dpi')) for p in sorted(Path('charts').glob('*.png')) if not p.stem.endswith('_test')]"
```

## 8. 測試結論

資料視覺化模組已完成九類正式圖表開發、格式調整、程式精簡及獨立功能測試。

正式模組透過 DataVisualizer.run() 提供統一呼叫介面，可供組員 1 進行主程式整合。

預測圖僅呈現資料分析模組提供的預測結果，不代表已驗證預測模型的準確度。

目前尚待建立 Pull Request，以及執行完整專案整合測試。