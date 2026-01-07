from pylsl import StreamInlet, resolve_streams
import numpy as np
import time
import threading
from scipy import signal
# import serial

# ======== 設定參數 ========
SAMPLE_RATE = 1000
CHANNEL_COUNT = 2
BUFFER_SIZE = 2000   # 2秒資料 (用於 STFT)
eeg_buffer = np.zeros((CHANNEL_COUNT, BUFFER_SIZE))

# serial 設定
# ser = serial.Serial("COM3", 9600, timeout=10, write_timeout=10)

action_window = []
WINDOW_SIZE = 5

# ======== STFT 參數 ========
STFT_WINDOW_SIZE = 1000  # 1秒窗口
STFT_OVERLAP = 500       # 50% overlap (500 samples)
STFT_NFFT = 1024         # FFT points (可以大於窗口長度提高頻率解析度)

# ======== 閾值 ========
THRESHOLD_FORWARD = 100.0   # 閉眼 / 前進 α power
THRESHOLD_LEFT_RATIO = 0.5  # 紅色 α/β ratio
THRESHOLD_RIGHT_RATIO = 1.5 # 藍色 α/β ratio

THRESHOLD_RED = 50.0     # 12 Hz band power threshold
THRESHOLD_BLUE = 50.0    # 15 Hz band power threshold

# ======== EEG Reading Thread ============
def read_eeg(inlet):
    global eeg_buffer

    while True:
        sample, timestamp = inlet.pull_sample()
        if sample:
            # O1=Channel 4, O2=Channel 5
            selected_data = sample[4:6]
            sample_np = np.array(selected_data).reshape(-1, 1)

            # 更新 Buffer (FIFO)
            eeg_buffer[:, :-1] = eeg_buffer[:, 1:]
            eeg_buffer[:, -1] = sample_np.flatten()

# ======== STFT 計算 Band Power ========
def compute_band_power_stft(data, fs, nperseg, noverlap, nfft):
    """
    使用 STFT 計算頻帶能量
    
    參數:
        data: (channels, samples) EEG 資料
        fs: 取樣率
        nperseg: STFT 窗口長度
        noverlap: STFT 重疊長度
        nfft: FFT points
    
    返回:
        各頻帶的平均能量
    """
    # 對每個通道做 STFT
    all_channel_powers = []
    
    for ch in range(data.shape[0]):
        # scipy.signal.stft 返回: frequencies, time_segments, Zxx(複數)
        f, t, Zxx = signal.stft(
            data[ch, :],
            fs=fs,
            window='hann',
            nperseg=nperseg,
            noverlap=noverlap,
            nfft=nfft,
            return_onesided=True
        )
        
        # 計算功率譜 (取絕對值平方)
        power = np.abs(Zxx) ** 2
        
        # 對時間維度取平均 (得到該時段的平均功率譜)
        avg_power = np.mean(power, axis=1)
        
        all_channel_powers.append(avg_power)
    
    # 平均所有通道
    avg_psd = np.mean(all_channel_powers, axis=0)
    
    return f, avg_psd

# ======== 輔助函式：計算特定頻帶能量 ========
def get_band_power(psd, freq_axis, low, high):
    """
    從功率譜中提取特定頻帶的能量
    """
    idx = np.logical_and(freq_axis >= low, freq_axis <= high)
    return np.sum(psd[idx])

# ======== MAIN 控制邏輯 (使用 STFT) ============
def main():
    global action_window

    print("Realtime Control Started! (STFT Mode)")
    print(f"STFT Window: {STFT_WINDOW_SIZE}ms, Overlap: {STFT_OVERLAP}ms")
    print("Alpha (8-13Hz) → Forward")
    print("Red (11-13Hz) → Left")
    print("Blue (14-16Hz) → Right")
    print("-" * 50)

    while True:
        if np.abs(eeg_buffer[0, 0]) < 1e-6:
            time.sleep(0.1)
            continue

        # ====== 1. 使用 STFT 計算功率譜 ======
        # 使用最近的 BUFFER_SIZE 資料
        freqs, avg_psd = compute_band_power_stft(
            eeg_buffer,
            fs=SAMPLE_RATE,
            nperseg=STFT_WINDOW_SIZE,
            noverlap=STFT_OVERLAP,
            nfft=STFT_NFFT
        )

        # ====== 2. 提取頻帶能量 ======
        alpha_power = get_band_power(avg_psd, freqs, 8, 13)
        beta_power  = get_band_power(avg_psd, freqs, 13, 30)
        
        red_power   = get_band_power(avg_psd, freqs, 11, 13)  # 12Hz ± 1
        blue_power  = get_band_power(avg_psd, freqs, 14, 16)  # 15Hz ± 1

        ratio = alpha_power / (beta_power + 1e-6)

        # ====== 3. 動作判斷 ======
        action = "Stop"

        if ratio < THRESHOLD_LEFT_RATIO and red_power > THRESHOLD_RED:
            action = "Left"

        elif ratio > THRESHOLD_RIGHT_RATIO and blue_power > THRESHOLD_BLUE:
            action = "Right"

        elif alpha_power > THRESHOLD_FORWARD:
            action = "Forward"

        else:
            action = "Stop"

        # ====== 4. Sliding window 平滑 ======
        action_window.append(action)
        if len(action_window) > WINDOW_SIZE:
            action_window.pop(0)

        smooth_action = max(set(action_window), key=action_window.count)

        counts = {action: action_window.count(action) for action in set(action_window)}
        max_count = counts[smooth_action]

        if max_count < len(action_window) / 2:
            smooth_action = "Stop"

        # ====== 5. Serial 輸出 ======
        """
        if smooth_action == "Forward": ser.write(b'1')
        elif smooth_action == "Left": ser.write(b'4')
        elif smooth_action == "Right": ser.write(b'3')
        elif smooth_action == "Stop": ser.write(b'0')
        """

        print(f"Act: {smooth_action:8s} | α={alpha_power:.1f} β={beta_power:.1f} Ratio={ratio:.2f} | Red={red_power:.1f} Blue={blue_power:.1f}")

        time.sleep(0.1)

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
    time.sleep(2.5)  # 等待足夠的資料

    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
        exit(0)