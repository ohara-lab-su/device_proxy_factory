# 機器パッケージを共通 DeviceProxy に対応させる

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
`device-proxy-factory>=0.0.1,!=0.2.0` を追加します。遠隔利用がオプションの場合は、
その追加依存に含めると直結利用の依存関係を維持できます。

動的に結合されるメソッドの型宣言は、機器パッケージの生成スクリプトから
フレームワークの `make_pyi` 系モジュールを呼び出して生成し、専用クライアントと
一緒に配布します。共通の `core.pyi` は登録名とモードに応じて専用クライアント型を
参照します。登録内容を変えた場合は[型補完の更新手順](howto.md)を参照してください。
