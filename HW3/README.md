# HW3：深度學習運動想像分類

在 BCI Competition IV-2a 上，比較兩種 CNN 架構、兩種訓練方式與三種課程學習順序。

- 程式：[`BCIHW3.ipynb`](BCIHW3.ipynb)（含訓練過程與結果圖）
- 報告：[`report.pdf`](report.pdf)

## 設定

| 項目 | 內容 |
|---|---|
| 資料集 | BCI Competition IV-2a：9 位受試者、22 通道、4 類運動想像（左手、右手、雙腳、舌頭），每人 2 個 session |
| 模型 | **EEGNet**、**SCCNet**；加分題另外設計 SCCNet_v2 |
| 訓練方式 | **SI**（Subject Independent）：用其他 8 位受試者訓練，測試目標受試者<br>**SI+FT**：SI 訓練後，用目標受試者的第 1 個 session 微調，在第 2 個 session 測試 |
| 課程學習 | Curriculum 1：先簡單再全部；Curriculum 2：全部；Curriculum 3：先全部再簡單 |

資料集不在 repo 中，notebook 會從 Kaggle 下載。

## 結果與觀察

- **最佳準確率 79.9%**：SCCNet、SI+FT、Curriculum 3、subject 3
- **微調的效果**：SI+FT 在多數情況優於 SI，例如 SCCNet、Curriculum 1、subject 4 從 40.97% 提升到 57.29%
- **集成**：多模型投票把準確率從 60.86% 提升到 65.06%
- **模型比較**：EEGNet 參數少、不易過擬合，在簡單資料上表現較好；SCCNet 依據運動想像的生理知識設計、可解釋性高，在困難資料上表現較好，但容易過擬合，需要較高的 dropout
- **個體差異**：不同受試者組合訓練出的模型表現差異很大，最主要的原因是受試者之間的腦波差異
