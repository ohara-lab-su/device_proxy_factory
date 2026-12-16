"""共通の DeviceProxy で COBOTTA の現在位置を基準にオフセット移動し、WI-5000 で測定する。

Python 3.9 以上で wi5000[grpc]、cobotta2、device-proxy-factory を使用する。
device_proxy_factory と同じ親ディレクトリに wi5000 と cobotta2 を置く。
WI-5000 の run_server.py と COBOTTA の cobotta2_server1_ctrl.py が読む
既存の YAML を共用する。WI-5000 の待受がループバックの場合は同じ PC で実行する。

現在位置からベース座標系の Z 方向に +5 mm 移動する。補間方式はサーバーの設定に従う。
実行前に移動経路と速度を確認し、COBOTTA のモーターをオンにしておく。
元の位置には戻らず、再実行するたびにさらに +5 mm 移動する。
WI-5000 は通常撮像・外部 Ethernet トリガーに設定しておく。
移動完了を待ち、1回測定して画像と記録を results 以下に保存する。
測定番号と総合判定を記録し、制御権は終了後もサーバーが保持する。
"""

import logging
from pathlib import Path

# 機器パッケージの公開入口がそれぞれのフレームへ登録する。
import cobotta2.server_fastapi
import wi5000.server_grpc
from device_proxy_factory import DeviceProxy
from cobotta2.config import Config as CobottaConfig
from wi5000.config import Config as WI5000Config
from x_logger import XLogger

if __name__ == "__main__":
    logging.getLogger("httpx").setLevel(logging.WARNING)

    projects = Path(__file__).resolve().parents[2]
    save_dir = Path(__file__).parent / "results"

    logger = XLogger(
        log_level="info",
        logger_name="device_client",
    )

    wi_config = WI5000Config(
        projects / "wi5000/example/config_wi5000.yml",
    )
    cobotta_config = CobottaConfig(
        projects / "cobotta2/examples/config_cobotta2_server1.yaml",
    )

    wi = DeviceProxy(
        "WI5000Ctrl",
        config=wi_config,
        logger=logger,
        async_mode=False,
    )

    cobotta = DeviceProxy(
        "CobottaCtrl",
        config=cobotta_config,
        logger=logger,
        async_mode=False,
    )

    if not cobotta.take_arm():
        raise RuntimeError("COBOTTA take_arm failed")

    start = cobotta.get_current_position()
    if not start:
        raise RuntimeError("COBOTTA get_current_position failed")

    if not cobotta.move(
        target=start,
        offset=(0, 0, 5),
        path_blend="@E",
        is_async=False,
    ):
        raise RuntimeError("COBOTTA move failed")

    result = wi.meas(save_dir)
    logger.info(
        f"Measurement #{result['measurement_number']} passed={result['result']}"
    )
