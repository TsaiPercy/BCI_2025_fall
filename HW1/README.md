# HW1：BCI 論文導讀

選讀一篇 BCI 期刊論文，並做 3 分鐘口頭報告。

- 簡報：[`112550183_hw1.pptx`](112550183_hw1.pptx)
- 報告錄影：[`video.mp4`](video.mp4)

## 導讀論文

X. Tang, C. Yang, X. Sun, M. Zou, and H. Wang, "Motor Imagery EEG Decoding Based on Multi-Scale Hybrid Networks and Feature Enhancement," *IEEE Transactions on Neural Systems and Rehabilitation Engineering*, vol. 31, pp. 1208–1218, 2023. [DOI: 10.1109/TNSRE.2023.3242280](https://doi.org/10.1109/TNSRE.2023.3242280)

## 重點

- 提出 **MSHCNN**：以多個不同大小的卷積核，同時擷取 EEG 的時頻與空間特徵
- 提出特徵增強的編碼方式：用 C3、C4 的差值與和值強化左右半腦的對比
- 在公開資料集上達到平均 85.25% 的準確率，並應用在即時義肢控制系統（即時準確率 81.67%）

多尺度卷積核的概念，後來也用在我專題中自行修改的 EEGNet 模型上。
