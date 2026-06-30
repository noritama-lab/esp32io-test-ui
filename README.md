# ESP32IO Test UI

![ESP32IO Test UI](docs/screenshot.png)

ESP32IO デバイスの I/O 動作を GUI 上で確認するためのテストツールです。  
USB シリアル接続（ESP32S3IO Serial）と Wi‑Fi 接続（ESP32S3IO Net）に対応しています。

A GUI application for testing ESP32IO devices.

---

## Features

- USB / Wi‑Fi の接続方式を選択可能
- USB: COM ポート選択、接続 / 切断
- Wi‑Fi: IP アドレス指定で接続 / 切断
- DIO 入力の監視（PIN 0–5）
- DIO 出力のトグル操作（PIN 0–5）
- ADC 値の表示（PIN 0–1、数値 + プログレスバー）
- PWM 出力のスライダー操作（PIN 0–1）
- PWM 設定（周波数・解像度）の読み込み / 変更  
  - 周波数: 1–20000 Hz  
  - 解像度: 1–16 bit
- 自動更新間隔の設定
- イベントログ

---

## Requirements

### Python
- Python 3.10+

### Hardware
- ESP32IO デバイス（USB または Wi‑Fi 接続）

### Libraries
- pyside6stylekit  
  （PySide6 は pyside6stylekit の依存として自動インストールされます）
- esp32io

---

## Run

### Windows 実行ファイル
`./dist/esp32io_test_ui.exe` を起動

### Python から起動
```bash
python esp32io_test_ui.py
```

---

## How To Use

### 1. 接続方式の選択
UI の「接続方式」コンボボックスで以下を選択：

- **USB (Serial)**  
  → COM ポート一覧から選択して接続

- **Wi‑Fi (HTTP)**  
  → ESP32IO デバイスの IP アドレスを入力して接続

### 2. 自動更新
必要に応じて自動更新を ON にします。  
DI / ADC の状態が指定間隔で自動更新されます。

### 3. DIO / ADC / PWM の確認
各パネルで I/O の状態を確認できます。

### 4. PWM 設定（周波数・解像度）
- 「読込」で現在の設定値を取得  
- 「適用」で新しい設定値を反映  
  （USB / Wi‑Fi ともに `set_pwm_config` は `"status": "ok"` のみ返すため、  
   UI 側で `get_pwm_config()` を呼び直して反映しています）

### 5. PWM デューティ比
スライダーで設定します。  
範囲は解像度に応じて **0〜(2^resolution − 1)** です。

### 6. 終了
必要に応じて切断してからウィンドウを閉じます。

---

## Files

- `esp32io_test_ui.py` — テスト UI 本体（USB / Wi‑Fi 両対応）
- `esp32_worker.py` — ESP32IO 通信を UI スレッド外で実行する Worker

---

## Notes

- 本ツールは動作確認・デバッグ用途を目的としています。
- ESP32IO デバイスのファームウェア仕様により、利用可能な機能が変わる場合があります。
- `esp32io` パッケージの API が変更された場合、UI 側の更新が必要です。
- Wi‑Fi 接続では HTTP 通信の特性上、短時間に連続して操作すると応答が遅れることがあります。  
  操作が反映されない場合は、少し待ってから再度操作してください。

---

## License

This project is licensed under the MIT License. See `LICENSE` for details.