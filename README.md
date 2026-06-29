## Overview

このリポジトリは、ESP32IO デバイスの I/O 動作確認を GUI で行うためのテストツールです。  
**USB シリアル接続（ESP32S3IOSerial）と Wi‑Fi 接続（ESP32S3IONet）の両方に対応しています。**

This repository provides a GUI test tool for validating ESP32IO device I/O behavior.  
It supports both **USB serial** and **Wi‑Fi (HTTP)** connections.

## Features

- **USB / Wi‑Fi の接続方式を選択可能**
- COM ポートの選択と接続/切断（USB）
- IP アドレス指定での接続/切断（Wi‑Fi）
- DIO 入力の監視 (PIN 0-5)
- DIO 出力のトグル操作 (PIN 0-5)
- ADC 値の表示とプログレスバー表示 (PIN 0-1)
- PWM 出力のスライダー操作 (PIN 0-1)
- PWM 設定（周波数・解像度）の読み込みと変更  
  (周波数: 1-20000 Hz, 解像度: 1-16 bit)
- 自動更新間隔の設定とイベントログ表示

## Requirements

- Python 3.10+
- ESP32IO デバイス（USB または Wi‑Fi 接続）
- 依存ライブラリ:
  - PySide6
  - pyserial
  - pyside6stylekit
  - esp32io

## Run

`./dist/esp32io_test_ui.exe` を起動

## How To Use

### 1. 接続方式の選択
UI の「接続方式」コンボボックスで以下を選択できます：

- **USB (Serial)**  
  → COM ポート一覧から選択して **接続**

- **Wi‑Fi (HTTP)**  
  → ESP32IO デバイスの IP アドレスを入力して **接続**

### 2. 自動更新
必要に応じて **自動更新** を ON にします。  
DI/ADC の状態が指定間隔で更新されます。

### 3. DIO / ADC / PWM の確認
各パネルで I/O の状態を確認できます。

### 4. PWM 設定（周波数・解像度）
- **読込** ボタンで現在の設定値を取得  
- **適用** ボタンで新しい設定値を反映  
  （USB / Wi‑Fi ともに `set_pwm_config` は `"status": "ok"` のみ返すため、  
   UI 側で `get_pwm_config()` を呼び直して反映しています）

### 5. PWM デューティ比
スライダーで設定（範囲は解像度に応じて 0〜$2^{res}-1$）

### 6. 終了
**切断** を押してからウィンドウを閉じます。

## Files

- `esp32io_test_ui.py`: テストUI本体（USB/Wi‑Fi 両対応）
- `esp32_worker.py`: ESP32IO 通信を担当する Worker（UIスレッド外で実行）

## Notes

- ESP32IO デバイスのファームウェア仕様により、利用可能な機能が変わる場合があります。
- `esp32io` パッケージの API 変更がある場合は、UI 側の更新が必要です。
- **通信が混み合うと応答が遅くなる場合があります。特に Wi‑Fi 接続時は、  
  ボタン連打や短い間隔での連続操作により、HTTP リクエストが詰まりやすくなります。  
  操作が反映されない・遅延する場合は、少し間隔を空けて操作してください。**

## License

This project is licensed under the MIT License. See `LICENSE` for details.
