# How-to

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/device_proxy_factory/en/howto.html) [![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/device_proxy_factory/ja/howto.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.html)

## ソースからのインストール

リポジトリのルートで次を実行します。利用する機器パッケージと通信フレームは別途必要です。

```bash
python -m pip install .
```

## 共通 DeviceProxy の型補完

Factory 0.0.2 で、機器ごとの型補完を導入しました。補完を使う場合は、
`install-pyi.py` を含む機器パッケージを導入し、IDE と同じ Python で
パッケージごとに一度実行します。CapInspector の場合は次の一行です。

```bash
python -m cap_inspector.install-pyi
```

対象機器の登録から同期・非同期の戻り型を更新します。他機器は読み込まず、
既存の型情報は保持します。出力先の `device_proxy_factory-stubs` は自動で決まります。
各操作の引数と戻り値は機器側の型宣言を参照します。

pip による導入時には実行されません。登録内容を変更したときは同じコマンドを実行します。アプリケーションでは
従来どおり機器の登録モジュールを import します。起動のたびに型を生成する必要はありません。

### 更新結果の確認

0.0.1 の配布スタブにあった機器別の宣言は、0.0.2 では更新を実行した環境の
`device_proxy_factory-stubs/core.pyi` に入ります。次の式に対する IDE の補完を
確認します。式を実行するとクライアントを生成するため、補完の確認だけなら実行は不要です。

```python
import cap_inspector.server_grpc
from device_proxy_factory import DeviceProxy

camera = DeviceProxy("CapInspector")  # AsyncCapInspectorClient
```

`async_mode=True` でも同じ型です。`async_mode=False` を指定すると
`SyncCapInspectorClient` になります。これらの既定値は機器の登録で決まります。

`cap_inspector.install-pyi` が見つからない場合は、選択した Python が読み込む
機器パッケージにこのモジュールが含まれるか確認します。
`update_device_stub` が見つからない場合は Factory の版と読込元を確認します。
この関数は Factory 0.0.2 から利用できます。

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
