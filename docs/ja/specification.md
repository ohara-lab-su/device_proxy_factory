# 仕様

## 目的と非目的

共通 `DeviceProxy` は、異なる通信フレームワークで実装された複数のデバイスクラスを、単一のクライアントプログラムで生成するためのファクトリです。通信の抽象化、デバイス探索、データベース、接続管理、動的メソッド生成は担当しません。既存のデバイス固有クライアントを置き換えません。

## 登録・生成

機器の登録モジュールを import すると、そのフレームへの登録が有効になります。
共通側は `sys.modules` 内の `grpc_frame.device_proxy` と
`ese774_frame.clients.device_proxy` に公開 API で照会します。
`get_device_proxy_entry(name)` は指定名と、そのフレームの
`create_device_proxy(name)` で得た生成処理を返します。登録情報を複製しません。

`DeviceProxy(name, *args, **kwargs)` は生成処理に引数をそのまま渡します。
共通の `create_device_proxy(name)` は名前を固定し、呼び出すたびに解決します。
未登録名は `KeyError`、登録元が複数ある名前は `ValueError` になります。
`list_device_proxies()` は別名を含む名前を辞書順で返し、競合があれば失敗します。

`register_device_proxy(name, creator)` は共通側への直接登録です。
空名、前後に空白がある名前、フレームの別名を含む既登録名は拒否します。
`unregister_device_proxy(name)` は直接登録のみ解除し、該当しなければ
`KeyError` を送出します。フレームの登録はそのフレームで解除します。

## 同期・非同期補助ファクトリ

`make_async_sync_factory(async_client_cls=..., sync_client_cls=..., default_async_mode=True)` は任意の補助関数です。生成された callable が `async_mode=True/False/None` を解釈します。未指定 (`None`) は登録時の既定値を使用します。指定されたモードのクライアントがない場合は `ValueError` です。別モードへ黙ってフォールバックしません。Tango にこの補助ファクトリの使用を強制しません。

## 依存関係・互換性

Python 3.7 以上と `typing_extensions` を使用します。共通パッケージは通信フレームを
直接 import しません。各機器の依存パッケージと対応 Python 版は個別に確認してください。
