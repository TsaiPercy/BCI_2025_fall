# HW2：EEG 訊號分析（MATLAB／EEGLAB）

- 報告：[`report.pdf`](report.pdf)（觀念題＋程式題的結果與解釋）
- 程式：`Problem1.m`、`Problem2.m`、`Problem3.m`；`all_step_record.m` 記錄對應的 EEGLAB GUI 操作步驟

## 內容

| 題目 | 做了什麼 |
|---|---|
| 觀念題 | ERP 訊雜比與平均次數、PCA／ICA／CSP／LDA 哪些屬於非監督式方法、ICA 成分數量等 |
| Problem 1 | 對多通道 EEG 做 ICA，依 ICLabel、頭皮分布圖和功率譜判斷並移除雜訊成分（眨眼、50 Hz 電源雜訊等）；比較 [LAB1](../LAB1/) **錄製的睜眼與閉眼腦波**，閉眼時 O1、O2 出現明顯的 α 波（8–13 Hz） |
| Problem 2 | 先做 1–48 Hz 帶通濾波再做 ICA，比較和 Problem 1 的差異；辨識肌電等雜訊成分 |
| Problem 3 | 比較四種前處理流程（不處理、帶通濾波、ICA 等組合）對 FCz 通道 ERP 的影響 |

## 執行

需要 MATLAB 與 EEGLAB。資料集（`S02_Sess05.set`）由課程提供，不在 repo 中；請放在 `HW2/data/` 後執行。
