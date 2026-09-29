# LAB2：即時 α 波腦控車（期中）

在期末競賽之前，先用課程助教提供的範例完成即時腦控車：

- 用 OpenViBE 即時計算 α 波能量（`alpha_wave_bandpower.xml`）
- 閉眼時 α 波上升，控制車子前進
- 車子為 Arduino 藍牙遙控車（`car_arduino.ino`），可用 `test_car.py` 以鍵盤測試

`BCI_lab1-Mind-controlled-car-main/` 內的程式**由課程助教提供**，原始說明見該資料夾的 README。期末競賽中改用 Python 直接透過 LSL 讀取腦波、自行計算頻譜，並加入模式輪替控制，見 [FC/](../FC/)。
