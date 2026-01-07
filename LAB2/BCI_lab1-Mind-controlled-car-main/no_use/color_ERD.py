from pylsl import StreamInlet, resolve_streams
import numpy as np
import time
import threading
from collections import deque
# import serial

# ======== 設定參數 ========
SAMPLE_RATE = 1000
CHANNEL_COUNT = 2  # T7, T8
BUFFER_SIZE = 1000   # 1秒資料用於即時計算
eeg_buffer = np.zeros((CHANNEL_COUNT, BUFFER_SIZE))

# Baseline 儲存 (用於計算 ERD)
baseline_buffer = deque(maxlen=10)  # 儲存最近 10 次的 baseline
baseline_computed = False

# serial 設定
# ser = serial.Serial("COM3", 9600, timeout=10, write_timeout=10)

action_window = []
WINDOW_SIZE = 5

# ======== ERD 頻帶設定 ========
# Motor imagery 主要觀察 mu (8-13Hz) 和 beta (13-30Hz) 節律
MU_BAND = (8, 13)      # Mu rhythm (運動皮質)
BETA_BAND = (13, 30)   # Beta rhythm

# ======== ERD 閾值 ========
# ERD % = (Power_active - Power_baseline) / Power_baseline * 100
# ERD < 0: 功率降低 (desynchronization) → 運動想像
# ERD > 0: 功率增加 (synchronization, ERS) → 抑制/放鬆

ERD_THRESHOLD = -25.0  # ERD < -25% 才判斷為有效運動想像

# 使用左右腦相對差異 (Laterality Index)
USE_LATERALITY = True
LATERALITY_THRESHOLD = 30.0  # 左右 ERD 差異 > 50% 才判斷方向

# ======== FFT 預計算 ========
freqs = np.fft.rfftfreq(BUFFER_SIZE, d=1/SAMPLE_RATE)
window = np.hanning(BUFFER_SIZE).reshape(1, -1)

# ======== EEG Reading Thread ============
def read_eeg(inlet):
    global eeg_buffer

    while True:
        sample, timestamp = inlet.pull_sample()
        if sample:
            # T7=Channel 2, T8=Channel 3 (請根據你的設備調整)
            selected_data = sample[2:4]
            sample_np = np.array(selected_data).reshape(-1, 1)

            # 更新 Buffer (FIFO)
            eeg_buffer[:, :-1] = eeg_buffer[:, 1:]
            eeg_buffer[:, -1] = sample_np.flatten()

# ======== 輔助函式：計算特定頻帶能量 ========
def get_band_power(psd, freq_axis, low, high):
    """
    提取特定頻帶的能量
    """
    idx = np.logical_and(freq_axis >= low, freq_axis <= high)
    return np.sum(psd[idx])

def compute_band_powers(data):
    """
    計算各通道的 mu 和 beta 頻帶功率
    返回: (T7_mu, T7_beta, T8_mu, T8_beta)
    """
    # 去直流 + 加窗
    data_detrend = data - np.mean(data, axis=1, keepdims=True)
    data_windowed = data_detrend * window
    
    # FFT
    fft_vals = np.fft.rfft(data_windowed, axis=1)
    psd = (np.abs(fft_vals) ** 2) / BUFFER_SIZE
    
    # 分別計算 T7 (idx=0) 和 T8 (idx=1)
    t7_mu = get_band_power(psd[0], freqs, *MU_BAND)
    t7_beta = get_band_power(psd[0], freqs, *BETA_BAND)
    t8_mu = get_band_power(psd[1], freqs, *MU_BAND)
    t8_beta = get_band_power(psd[1], freqs, *BETA_BAND)
    
    return t7_mu, t7_beta, t8_mu, t8_beta

def compute_erd(active_power, baseline_power):
    """
    計算 ERD 百分比
    ERD% = (P_active - P_baseline) / P_baseline * 100
    """
    return ((active_power - baseline_power) / (baseline_power + 1e-6)) * 100

# ======== Baseline 校準 ========
def calibrate_baseline(duration=10):
    """
    校準 baseline (休息狀態)
    在程式開始時收集 duration 秒的資料
    """
    global baseline_computed
    
    print(f"\n請保持放鬆 {duration} 秒，建立 baseline...")
    
    baseline_powers = []
    start_time = time.time()
    
    while time.time() - start_time < duration:
        if np.abs(eeg_buffer[0, 0]) > 1e-6:
            powers = compute_band_powers(eeg_buffer)
            baseline_powers.append(powers)
        time.sleep(0.5)
    
    # 計算平均 baseline
    baseline_powers = np.array(baseline_powers)
    baseline_mean = np.mean(baseline_powers, axis=0)
    
    # 儲存到 baseline_buffer
    for _ in range(baseline_buffer.maxlen):
        baseline_buffer.append(baseline_mean)
    
    baseline_computed = True
    print("✓ Baseline 校準完成！")
    print(f"  T7 Mu: {baseline_mean[0]:.1f}, Beta: {baseline_mean[1]:.1f}")
    print(f"  T8 Mu: {baseline_mean[2]:.1f}, Beta: {baseline_mean[3]:.1f}")

# ======== MAIN 控制邏輯 (ERD with FFT) ============
def main():
    global action_window, baseline_computed

    print("\n=== ERD-based Motor Imagery Control ===")
    print("Channels: T7 (左腦), T8 (右腦)")
    print("Bands: Mu (8-13Hz), Beta (13-30Hz)")
    print("-" * 50)

    # 校準 baseline
    while not baseline_computed:
        time.sleep(0.5)

    print("\n開始即時控制！")
    print("想像右手動作 → T7 ERD ↓ → 向右")
    print("想像左手動作 → T8 ERD ↓ → 向左")
    print("-" * 50)

    while True:
        if np.abs(eeg_buffer[0, 0]) < 1e-6:
            time.sleep(0.1)
            continue

        # ====== 1. 計算當前功率 ======
        t7_mu, t7_beta, t8_mu, t8_beta = compute_band_powers(eeg_buffer)
        
        # ====== 2. 取得 baseline ======
        baseline_mean = np.mean(list(baseline_buffer), axis=0)
        t7_mu_base, t7_beta_base, t8_mu_base, t8_beta_base = baseline_mean

        # ====== 3. 計算 ERD ======
        # 主要看 Mu band (運動想像最明顯)
        erd_t7_mu = compute_erd(t7_mu, t7_mu_base)
        erd_t8_mu = compute_erd(t8_mu, t8_mu_base)
        
        # Beta band 也可參考
        erd_t7_beta = compute_erd(t7_beta, t7_beta_base)
        erd_t8_beta = compute_erd(t8_beta, t8_beta_base)

        # ====== 4. 動作判斷 ======
        action = "Stop"
        
        if USE_LATERALITY:
            # 使用左右腦的相對差異 (Laterality Index)
            # 右手想像 → T7 (左腦) ERD 更負
            # 左手想像 → T8 (右腦) ERD 更負
            laterality = erd_t7_mu - erd_t8_mu

            laterality_beta = erd_t7_beta - erd_t8_beta
            
            if laterality < -LATERALITY_THRESHOLD:
                # T7 ERD 比 T8 更負 → 右手想像
                action = "Right"
            elif laterality > LATERALITY_THRESHOLD:
                # T8 ERD 比 T7 更負 → 左手想像
                action = "Left"
            
            # 如果兩邊都有明顯 ERD，可判斷為前進
            if erd_t7_mu < ERD_THRESHOLD and erd_t8_mu < ERD_THRESHOLD:
                action = "Forward"
                
        else:
            # 使用絕對閾值
            if erd_t7_mu < ERD_THRESHOLD:
                action = "Right"  # 右手想像
            elif erd_t8_mu < ERD_THRESHOLD:
                action = "Left"   # 左手想像

        # ====== 5. Sliding window 平滑 ======
        action_window.append(action)
        if len(action_window) > WINDOW_SIZE:
            action_window.pop(0)

        smooth_action = max(set(action_window), key=action_window.count)

        counts = {action: action_window.count(action) for action in set(action_window)}
        max_count = counts[smooth_action]

        if max_count < len(action_window) / 2:
            smooth_action = "Stop"

        # ====== 6. Serial 輸出 ======
        """
        if smooth_action == "Forward": ser.write(b'1')
        elif smooth_action == "Left": ser.write(b'4')
        elif smooth_action == "Right": ser.write(b'3')
        elif smooth_action == "Stop": ser.write(b'0')
        """

        # Debug 輸出
        laterality = erd_t7_mu - erd_t8_mu
        print(f"Action: {smooth_action:8s} | T7_ERD: {erd_t7_mu:6.1f}% | T8_ERD: {erd_t8_mu:6.1f}% | Laterality: {laterality:6.1f}% | Laterality_beta: {laterality_beta:6.1f}% | T7_beta: {erd_t7_beta:6.1f}% | T8_beta: {erd_t8_beta:6.1f}%")

        time.sleep(0.2)

# ======== LSL Setup ============
def setup_lsl_inlet(stream_name="Cygnus-083704-RawEEG"):
    print("Resolving streams...")
    streams = resolve_streams()
    if not streams:
        print("No streams found!")
        exit(1)
    for i, s in enumerate(streams):
        print(f"[{i}] {s.name()} - type: {s.type()}")

    target_stream = streams[0]
    for s in streams:
        if stream_name in s.name():
            target_stream = s
            break
            
    print(f"Connecting to {target_stream.name()}...")
    inlet = StreamInlet(target_stream)
    return inlet

# ======== Main entry ========
if __name__ == "__main__":
    inlet = setup_lsl_inlet()

    thread1 = threading.Thread(target=read_eeg, args=(inlet,), daemon=True)
    thread1.start()

    print("Buffering...")
    time.sleep(2)

    try:
        # 先校準 baseline
        calibrate_baseline(duration=10)
        
        # 開始主迴圈
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
        exit(0)