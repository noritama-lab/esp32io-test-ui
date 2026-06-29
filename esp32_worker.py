import time
from PySide6.QtCore import QObject, Signal, Slot

from esp32io import ESP32S3IOSerial, ESP32S3IONet


class ESP32Worker(QObject):
    """ESP32IO通信をUIスレッド外で実行するWorker（USBシリアル / Wi-Fi両対応）"""
    connected = Signal()
    connection_failed = Signal(str)
    disconnected = Signal()
    di_adc_updated = Signal(list, list, float)
    do_done = Signal(int, int)
    do_failed = Signal(int, str)
    command_failed = Signal(str)
    pwm_config_updated = Signal(int, int)
    pwm_config_failed = Signal(str)

    def __init__(self):
        super().__init__()
        self.esp = None
        self._refreshing = False

    @Slot(str)
    def do_connect(self, target: str):
        """
        target が COM3 や /dev/ttyUSB0 なら USB シリアル (ESP32S3IOSerial),
        192.168.x.x などなら Wi-Fi (ESP32S3IONet) として接続する。
        """
        try:
            t = target.strip()

            # --- 接続種別判定 ---
            is_serial = (
                t.upper().startswith("COM") or
                t.startswith("/dev/tty") or
                t.startswith("tty")
            )

            if is_serial:
                # USB シリアル接続
                self.esp = ESP32S3IOSerial(t, debug=False)
            else:
                # Wi-Fi (HTTP) 接続
                self.esp = ESP32S3IONet(t, debug=False)

            # --- ping で疎通確認 ---
            if not self.esp.ping():
                self.esp.close()
                self.esp = None
                self.connection_failed.emit("ping 応答がありません")
                return

            self.connected.emit()

        except Exception as e:
            self.esp = None
            self.connection_failed.emit(str(e))

    @Slot()
    def do_disconnect(self):
        try:
            if self.esp:
                self.esp.close()
        except Exception:
            pass
        finally:
            self.esp = None
            self.disconnected.emit()

    def _read_di_adc_snapshot(self):
        """DI/ADC をなるべく同一スナップショットとして取得する。"""
        if not self.esp:
            return [], []

        if hasattr(self.esp, "get_io_state"):
            state = self.esp.get_io_state()
            di_values = list(state.get("dio_in", []))
            adc_values = list(state.get("adc", []))
            if len(di_values) >= 6 and len(adc_values) >= 2:
                return di_values[:6], adc_values[:2]

        di_values = [self.esp.read_di(i) for i in range(6)]
        adc_values = []
        for i in range(2):
            self.esp.read_adc(i)
            adc_values.append(self.esp.read_adc(i))
        return di_values, adc_values

    @Slot()
    def do_refresh(self):
        """DI/ADCをまとめて読み取り、計測時間付きで通知する。"""
        if not self.esp or self._refreshing:
            return
        self._refreshing = True
        try:
            start = time.perf_counter()
            di_values, adc_values = self._read_di_adc_snapshot()
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            self.di_adc_updated.emit(di_values, adc_values, elapsed_ms)
        except Exception as e:
            self.command_failed.emit(f"更新失敗: {str(e)}")
        finally:
            self._refreshing = False

    @Slot(int, int)
    def do_set_do(self, pin_id: int, value: int):
        if not self.esp:
            return
        try:
            self.esp.set_do(pin_id, value)
            self.do_done.emit(pin_id, value)
        except Exception as e:
            self.do_failed.emit(pin_id, str(e))

    @Slot(int, int)
    def do_set_pwm(self, pin_id: int, value: int):
        if not self.esp:
            return
        try:
            self.esp.set_pwm(pin_id, value)
        except Exception as e:
            self.command_failed.emit(f"set_pwm 失敗 (PIN{pin_id}): {str(e)}")

    def _emit_pwm_config(self, config: dict):
        self.pwm_config_updated.emit(config.get("freq", 0), config.get("res", 0))

    @Slot()
    def do_get_pwm_config(self):
        """現在のPWM設定(周波数/解像度)を取得する。"""
        if not self.esp:
            return
        try:
            self._emit_pwm_config(self.esp.get_pwm_config())
        except Exception as e:
            self.pwm_config_failed.emit(f"PWM設定取得失敗: {str(e)}")

    @Slot(int, int)
    def do_set_pwm_config(self, freq: int, res: int):
        if not self.esp:
            return
        try:
            # 返り値は {"status": "ok"} だけなので使わない
            self.esp.set_pwm_config(freq, res)

            # 設定後に必ず get_pwm_config() を呼び直す
            cfg = self.esp.get_pwm_config()

            # cfg は {"status": "ok", "freq": X, "res": Y, "max_duty": Z}
            self.pwm_config_updated.emit(cfg.get("freq", 0), cfg.get("res", 0))

        except Exception as e:
            self.pwm_config_failed.emit(f"PWM設定変更失敗: {str(e)}")

