import tkinter as tk
from tkinter import messagebox
import threading
import pyautogui
import csv
import time
import matplotlib.pyplot as plt

class CursorRecorder:
    def __init__(self):
        self.recording = False
        self.positions = []
        self.thread = None

    def start_recording(self):
        if not self.recording:
            self.recording = True
            self.positions = []
            self.thread = threading.Thread(target=self.record)
            self.thread.start()

    def stop_recording(self):
        self.recording = False
        if self.thread:
            self.thread.join()
        self.save_to_csv()
        messagebox.showinfo('完了', '座標の取得を終了し、CSVに保存しました。')

    def record(self):
        while self.recording:
            x, y = pyautogui.position()
            self.positions.append((x, y, time.time()))
            time.sleep(0.05)  # 20Hz

    def save_to_csv(self):
        import datetime
        now = datetime.datetime.now().strftime('%Y%m%d%H%M')
        folder = 'csv'
        filename = f'cursor_positions_{now}.csv'
        path = f'{folder}/{filename}'
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['x', 'y', 'timestamp'])
            writer.writerows(self.positions)

    def plot_graph(self):
        import datetime
        screen_width, screen_height = pyautogui.size()
        if not self.positions:
            try:
                with open('cursor_positions.csv', 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    xs, ys = [], []
                    for row in reader:
                        xs.append(int(row['x']))
                        ys.append(int(row['y']))
            except Exception as e:
                messagebox.showerror('エラー', f'CSV読み込み失敗: {e}')
                return
        else:
            xs, ys = zip(*[(x, y) for x, y, _ in self.positions])
        import numpy as np
        from matplotlib.collections import LineCollection
        import datetime

        screen_width, screen_height = pyautogui.size()
        # xs, ysの定義を修正
        if not self.positions:
            try:
                with open('cursor_positions.csv', 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    xs, ys = [], []
                    for row in reader:
                        xs.append(int(row['x']))
                        ys.append(int(row['y']))
            except Exception as e:
                messagebox.showerror('エラー', f'CSV読み込み失敗: {e}')
                return
        else:
            xs, ys = zip(*[(x, y) for x, y, _ in self.positions])

        # xs, ysの定義を先に行う
        import numpy as np
        screen_width, screen_height = pyautogui.size()
        if not self.positions:
            try:
                with open('cursor_positions.csv', 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    xs, ys = [], []
                    for row in reader:
                        xs.append(int(row['x']))
                        ys.append(int(row['y']))
            except Exception as e:
                messagebox.showerror('エラー', f'CSV読み込み失敗: {e}')
                return
        else:
            xs, ys = zip(*[(x, y) for x, y, _ in self.positions])

        # 画面サイズに合わせてアスペクト比を調整
        aspect = screen_width / screen_height
        base_height = 6
        plt.figure(figsize=(base_height * aspect, base_height))
        plt.rcParams['font.family'] = 'Yu Gothic'
        plt.title('カーソル軌跡')
        plt.xlabel('X座標')
        plt.ylabel('Y座標')
        plt.xlim(0, screen_width)
        plt.ylim(screen_height, 0)  # y軸反転で左上が原点
        plt.grid(True)

        # 軌跡を線で描画し、色を時間で変化させる
        if len(xs) > 1:
            from matplotlib.collections import LineCollection
            t = np.linspace(0, 1, len(xs)-1)
            points = np.array([xs, ys]).T.reshape(-1, 1, 2)
            segments = np.concatenate([points[:-1], points[1:]], axis=1)
            lc = LineCollection(segments, cmap='coolwarm', linewidth=2)
            lc.set_array(t)
            plt.gca().add_collection(lc)
            # 実測時間（秒）を取得
            if not self.positions:
                # CSVから読み込んだ場合はタイムスタンプがないので表示しない
                time_label = '時間経過（割合）'
            else:
                elapsed = self.positions[-1][2] - self.positions[0][2]
                time_label = f'時間経過（割合）\n実測: {elapsed:.2f}秒'
            plt.colorbar(lc, label=time_label)

        # 開始点（青）
        if len(xs) > 0:
            plt.scatter(xs[0], ys[0], color='blue', s=80, label='開始', zorder=2)
        # 終了点（赤）
        if len(xs) > 1:
            plt.scatter(xs[-1], ys[-1], color='red', s=80, label='終了', zorder=2)

        plt.legend()

        # グラフ画像保存
        now = datetime.datetime.now().strftime('%Y%m%d%H%M')
        folder = 'graph'
        filename = f'cursor_graph_{now}.png'
        path = f'{folder}/{filename}'
        plt.savefig(path)

        plt.show()

def main():
    recorder = CursorRecorder()
    root = tk.Tk()
    root.title('カーソル座標取得')

    # キー操作の説明ラベルを追加
    info_text = (
        'キー操作一覧:\n'
        'スペースキー: 取得開始\n'
        'エンターキー: 取得終了・CSV保存\n'
        'gキー: グラフ表示'
    )
    info_label = tk.Label(root, text=info_text, font=('Yu Gothic', 12), justify='left')
    info_label.pack(padx=20, pady=30)

    # キー操作のバインド
    def on_key(event):
        if event.keysym == 'space':
            recorder.start_recording()
        elif event.keysym == 'Return':
            recorder.stop_recording()
        elif event.char == 'g':
            recorder.plot_graph()

    root.bind('<Key>', on_key)

    root.mainloop()

if __name__ == '__main__':
    main()