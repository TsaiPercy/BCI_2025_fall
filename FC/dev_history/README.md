# 開發歷程與過去嘗試

這個資料夾保留比賽程式的**中間版本**，以及在決定使用「α 波＋模式輪替」之前**嘗試過的其他方法**。比賽最終使用的程式在 [`../src/`](../src/)，完整說明見 [`../README.md`](../README.md)。

> 這裡的程式是開發過程的原始紀錄，只調整了檔名、沒有修改內容，部分程式可能需要對應的硬體設定才能執行。

## 整體脈絡

```mermaid
flowchart LR
    A["01 LAB2<br/>α 波控制前進"] --> B["02 SSVEP<br/>閃爍箭頭控制左右"]
    A --> C["03 運動想像 ERD<br/>左右腦 μ 波"]
    B -->|分辨不穩定| D["α 波＋模式輪替<br/>v00 → v0 → v1 → 最終版"]
    C -->|分辨不穩定| D
```

期中 LAB2 已經能用閉眼時的 α 波讓車子前進，期末的難題是**如何做出左轉和右轉**。我們先試了兩種常見的 BCI 方法（SSVEP、運動想像），但都沒有得到穩定的結果，最後回到最可靠的 α 波，改用「模式輪替」讓一個二元訊號做出三種指令。

---

## 一、過去嘗試（`explorations/`）

### 01｜LAB2：α 波控制前進

| 檔案 | 說明 |
|---|---|
| [`01_lab2_alpha_forward/lsl_mind_controll_car.py`](explorations/01_lab2_alpha_forward/lsl_mind_controll_car.py) | 以課程助教的範例為基礎修改：調整 α 能量門檻（300 → 100）並啟用序列埠，閉眼時車子前進。只能控制「前進／停止」 |

### 02｜SSVEP：看閃爍箭頭控制左右轉

**想法**：螢幕左右各放一個以不同頻率閃爍的箭頭（左：紅色 12 Hz；右：15 Hz）。注視某個箭頭時，視覺皮質會出現同頻率的反應（SSVEP），藉此判斷要左轉還是右轉；閉眼的 α 波仍用來前進。

| 檔案 | 說明 |
|---|---|
| [`flashing_arrows.py`](explorations/02_ssvep/flashing_arrows.py) | 刺激畫面（Tkinter）：每 16 ms 更新一次，依經過時間的相位切換箭頭顯示，產生 12 Hz 和 15 Hz 閃爍；可切換兩種箭頭形狀 |
| [`flashing_arrows_alt.py`](explorations/02_ssvep/flashing_arrows_alt.py) | 刺激畫面（pyglet）：以半週期為單位計算亮暗切換的時間，改用 pyglet 繪製以取得較穩定的畫面更新 |
| [`ssvep_bandpass_a.py`](explorations/02_ssvep/ssvep_bandpass_a.py)、[`ssvep_bandpass_b.py`](explorations/02_ssvep/ssvep_bandpass_b.py) | 用 Butterworth 帶通濾波分別取出 α（8–13 Hz）、β（13–30 Hz）、12 Hz、15 Hz 的能量，依 α/β 比值和 12／15 Hz 能量判斷方向。a、b 兩版的門檻與判斷條件不同（b 版放寬為只看 α/β 比值） |
| [`ssvep_fft_a.py`](explorations/02_ssvep/ssvep_fft_a.py)、[`ssvep_fft_b.py`](explorations/02_ssvep/ssvep_fft_b.py) | 改用 FFT 計算功率譜：1 秒資料正好得到 1 Hz 的頻率解析度，直接加總 11–13 Hz、14–16 Hz 的能量。**這套「去 DC offset → Hanning window → rFFT → PSD」的流程後來直接沿用到最終版** |
| [`ssvep_stft.py`](explorations/02_ssvep/ssvep_stft.py) | 改用 2 秒資料做 STFT（短時傅立葉轉換），希望得到比較平滑的頻譜（原檔名 `color_sftp.py` 為 STFT 的筆誤） |

**結果**：即使直接在 Cygnus 上觀察頻譜，也看不出穩定的 12 Hz／15 Hz 差異，無法可靠地分辨左右。可能的原因是 12 Hz 落在 α 波頻段（8–13 Hz）內，容易和放鬆時的 α 波混淆，而且 4 通道 EEG 帽在枕葉只有 O1、O2 兩個電極。

### 03｜運動想像 ERD：想像左右手

**想法**：想像右手運動時，左腦（T7 附近）的 μ 波（8–13 Hz）能量會下降（ERD, event-related desynchronization），想像左手時則是右腦（T8）。比較兩側的下降幅度就能判斷方向。

| 檔案 | 說明 |
|---|---|
| [`03_mi_erd/mi_erd.py`](explorations/03_mi_erd/mi_erd.py) | 開始時先讓受試者放鬆 10 秒建立基準值，之後即時計算 T7、T8 的 μ／β 波相對基準的變化百分比（ERD %）；用兩側差異（laterality）判斷左右，兩側都明顯下降時判斷為前進 |

**結果**：最後沒有採用。可能的原因是運動想像造成的能量變化比閉眼的 α 波小得多，而且程式以 T7、T8 代替運動皮質正上方的 C3、C4，ERD 較不明顯。

---

## 二、α 波＋模式輪替的版本演進

| 版本 | 檔案 | 主要改動 |
|---|---|---|
| v00 雛形 | [`v00_prototype.py`](v00_prototype.py)、[`v00_mode_display.py`](v00_mode_display.py) | 第一個模式輪替版本：「前進 → 左轉 → 右轉」每 5 秒輪替，閉眼執行目前模式；滑動視窗多數決平滑。車子**連續移動**，模式計時器不會暫停 |
| v0 初版 | [`v0_initial.py`](v0_initial.py) | ① 閉眼執行動作時**暫停模式計時器**，避免動作做到一半被切換 ② 加入**離散移動**：移動 0.6 秒、停 1 秒 ③ 加入序列指令調整車速 ④ 修正左右轉的序列指令（v00 中左右對調） |
| v1 第 1 次上場 | [`v1_trial1.py`](v1_trial1.py) | ① 離散移動縮短為**移動 0.2 秒**、停 1 秒 ② 切換模式時重置移動計數 ③ 修正車速重置：結束時把速度恢復為預設值，避免下次執行時重複減速 |
| **最終版** 第 2 次上場 | [`../src/by_stupid_way_final.py`](../src/by_stupid_way_final.py) | 平滑視窗內**只要出現一次「停止」就立即停車**，解決第 1 次上場時停止延遲造成的出界 |

### 另一台裝置的設定版本

| 檔案 | 說明 |
|---|---|
| [`v0_initial_device083704.py`](v0_initial_device083704.py) | 與 v0 相同的程式，LSL 串流名稱改為另一台 Cygnus 裝置（`Cygnus-083704`）；比賽使用的是 `Cygnus-081015` |
| [`v1_trial1_device083704.py`](v1_trial1_device083704.py) | 與 v1 相同的程式，同樣改為 `Cygnus-083704`，並把離散移動設為 0.6 秒 |

## 從這些嘗試學到的事

- **先找最可靠的訊號，再用設計補足不足**：SSVEP 和運動想像理論上能直接提供方向資訊，但在實際硬體上不穩定；α 波只有一個維度，卻最穩定。最後用「時間」（模式輪替）補足缺少的維度
- **可控性比反應速度重要**：從連續移動改成離散移動、降低車速，都是在犧牲速度換取可控性
- **平滑是雙面刃**：多數決能過濾雜訊，但也會延遲停止，最終改成「移動需要持續 1 秒的閉眼，停止只需要一次睜眼」的不對稱設計
