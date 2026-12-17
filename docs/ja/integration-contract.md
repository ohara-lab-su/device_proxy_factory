# 機器パッケージを共通 DeviceProxy に対応させる

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/device_proxy_factory/en/integration-contract.html) [![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/device_proxy_factory/ja/integration-contract.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.html)

機器パッケージが `grpc_frame` または `ese774_frame` に登録済みなら、
その登録を共通の `DeviceProxy` から利用できます。アプリケーションは機器の
登録モジュールを import し、登録名と機器別の設定を渡します。

## 機器パッケージで登録する

次は WI-5000 の `wi5000.server_grpc` にある登録処理の抜粋です。
この処理はモジュールを読み込むときに一度実行されます。

```python
from grpc_frame.device_proxy import register_device_proxy
from .client import WI5000GrpcClient

register_device_proxy(
    "WI5000Ctrl",
    sync_client_cls=WI5000GrpcClient,
    default_async_mode=False,
    aliases=["wi5000"],
)
```

`WI5000Ctrl` と `wi5000` は同じ同期クライアントを選びます。
COBOTTA の `cobotta2.server_fastapi` は同期版と非同期版を ese774 に登録し、
既定では非同期版を選びます。同期版を使うときは `async_mode=False` を指定します。
共通 Factory は生成を登録元に委譲するため、各フレームのログ購読設定も適用されます。

対応するフレーム登録がない場合は、機器パッケージの初期化時に共通側の
`register_device_proxy(name, creator)` に生成関数またはクライアントクラスを渡します。
同期版と非同期版を選択する生成関数には `make_async_sync_factory` が使えます。

## アプリケーションから登録を確認する

```python
import cobotta2.server_fastapi
import wi5000.server_grpc
from device_proxy_factory import list_device_proxies

names = list_device_proxies()
```

両機器だけを登録した場合、結果は
`['CobottaCtrl', 'WI5000Ctrl', 'cobotta', 'wi5000']` です。
一覧の取得ではクライアントを生成しません。名前が見つからないときは、
同じプロセスで登録モジュールを読み込んだか確認してください。
複数の登録元で名前が重なると、別名でも `ValueError` になります。

既存の YAML を機器別の `Config` で読み、`config=` に渡す例は
[WI-5000 と COBOTTA の利用手順](howto.md)を参照してください。

## 依存関係と型補完

機器側の `pyproject.toml` で、通信フレームと同じ依存区分に
`device-proxy-factory>=0.0.2` を追加します。遠隔利用がオプションの場合は、
その追加依存に含めると直結利用の依存関係を維持できます。
型更新に必要な `update_device_stub` は 0.0.2 で追加されました。

動的に結合されるメソッドの型宣言は、機器パッケージの生成スクリプトから
フレームワークの `make_pyi` 系モジュールを呼び出して生成し、専用クライアントと
一緒に配布します。実行環境に生成した `device_proxy_factory-stubs/core.pyi` は登録名とモードに応じて専用クライアント型を
参照します。登録内容を変えた場合は[型補完の更新手順](howto.md)を参照してください。

## 機器側の型更新モジュール

各機器パッケージの直下に `install-pyi.py` を同梱します。
CapInspector の例では
`cap_inspector.server_grpc` を読み込んで gRPC の登録を取得します。
この処理で機器への接続やサーバーの起動は行いません。

```python
import cap_inspector.server_grpc
from grpc_frame import get_device_proxy_entry

if __name__ == "__main__":
    from device_proxy_factory.make_pyi import update_device_stub

    name = "CapInspector"
    update_device_stub(name, get_device_proxy_entry(name))
```

別名がある機器は、その別名の登録も同じ関数に渡します。利用者による登録名や
ファイルパスの指定は不要です。

ここで使う `get_device_proxy_entry` は通信フレームの関数です。共通 Factory の
同名関数は登録名と生成関数だけを返すため、型生成に必要なクライアントクラスを取得できません。
配布前に wheel にモジュールが含まれることと、導入後にソースツリーの外から
`python -m cap_inspector.install-pyi` を実行できることを確認します。
