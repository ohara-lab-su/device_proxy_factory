# How-to

## ソースからのインストール

リポジトリのルートで次を実行します。利用する機器パッケージと通信フレームは別途必要です。

```bash
python -m pip install .
```

## WI-5000 と COBOTTA を一緒に使う

機器の公開入口を import すると、WI-5000 は gRPC、COBOTTA は ese774 に登録されます。
共通の `DeviceProxy` はその登録を直接利用します。専用クライアントの再登録は不要です。
以下では各機器の既存 YAML を読み込んだ `wi_config`、`cobotta_config` と
起動側で生成した `logger` を使います。

`examples/wi5000_cobotta.py` は Python 3.9 以上で、隣接する
`wi5000` と `cobotta2` の起動例と同じ設定を使います。
両サーバーの起動後、WI-5000 の待受がループバックなら同じ PC で実行します。

COBOTTA の現在位置からベース座標系の Z 方向に +5 mm 移動し、完了後に WI-5000 で
1回測定します。補間方式はサーバーの設定に従います。実行前に経路と速度を確認し、
モーターをオンにします。WI-5000 は通常撮像・外部 Ethernet トリガーに設定します。
終了後も制御権を保持します。元の位置には戻らず、再実行するとさらに +5 mm 移動します。

```python
import logging
from pathlib import Path

import cobotta2.server_fastapi
import wi5000.server_grpc
from cobotta2 import Config as CobottaConfig
from device_proxy_factory import DeviceProxy
from wi5000.config import Config as WI5000Config
from x_logger import XLogger

save_dir = Path(__file__).parent / "results"
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = XLogger(log_level="info", logger_name="device_client")
projects = Path(__file__).resolve().parents[2]
wi_config = WI5000Config(projects / "wi5000/example/config_wi5000.yml")
cobotta_config = CobottaConfig(
    projects / "cobotta2/examples/config_cobotta2_server1.yaml",
)

wi = DeviceProxy("WI5000Ctrl", config=wi_config, logger=logger)

cobotta = DeviceProxy("CobottaCtrl", config=cobotta_config, logger=logger, async_mode=False)

if not cobotta.take_arm():
    raise RuntimeError("COBOTTA take_arm failed")

start = cobotta.get_current_position()
if not start:
    raise RuntimeError("COBOTTA get_current_position failed")

if not cobotta.move(target=start, offset=(0, 0, 5), path_blend="@E", is_async=False):
    raise RuntimeError("COBOTTA move failed")

result = wi.meas(save_dir)
logger.info(f"Measurement #{result['measurement_number']} passed={result['result']}")
```

WI-5000 は同期が既定です。COBOTTA の既定は非同期なので、ここでは
`async_mode=False` で同期クライアントを選びます。
登録 API を持たない機器は従来どおり `register_device_proxy(name, creator)` で
共通側へ直接登録できます。

## 単独デバイス

1台の場合も対象機器の登録モジュールだけを読み込み、共通の `DeviceProxy` を使います。

## 共通 DeviceProxy の型補完

共通の `core.pyi` は 15パッケージの登録名と別名の計35件に対応しています。
`"WI5000Ctrl"` は同期の `WI5000GrpcClient`、`"CobottaCtrl"` は既定で
`AsyncCobottaClient`、`async_mode=False` で `SyncCobottaClient` を返します。
各クライアントの操作は機器パッケージの既存の `.pyi` から補完します。
利用者が JSON を書いたり、呼び出すたびに型を生成したりする必要はありません。

動的に結合される操作の型は、機器パッケージ内の生成スクリプトがフレームワークの
`make_pyi` 系モジュールを import して作成します。機器の API が変わったときは、
その生成スクリプトを実行します。

共通 Factory の配布用スタブを更新するときは、全対象の機器を import できる環境で
次を実行します。指定した入口の初期化処理が動くため、信頼できるモジュールだけを指定します。
生成先は毎回置き換わります。対象の登録入口をすべて含めてください。

```bash
PYTHONPATH=src python -m device_proxy_factory.typing_generator \
    src/device_proxy_factory/core.pyi \
    --modules \
        aandd_reader.server_fastapi cobotta2.server_fastapi \
        dobot.server log_ctrl.server_grpc \
        mini_pix.server_grpc pm2cd.server_fastapi \
        smartlab_studio_ctrl.server_grpc.client ur.server \
        wi5000.server_grpc xdm1000.server_fastapi \
        cap_inspector.server_grpc n10w02.grpc_server \
        powder_level_monitor.server_grpc image_server.server_grpc \
        glyph_motion.server_fastapi aandd_reader.server_grpc \
        cobotta2.server_grpc
```

更新したスタブを共通パッケージに同梱します。PyCharm では対応版の共通パッケージと
対象機器を参照できる環境を使用します。従来の JSON 入力も利用できます。
