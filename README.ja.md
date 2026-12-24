# device-proxy-factory

[![en](https://img.shields.io/badge/lang-en-red.svg)](README.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.html)

デバイスクラス名から、登録済みのクライアント生成処理（ファクトリ）を呼び出す小さな Python パッケージです。HTTP
(`ese774_frame`)、gRPC (`grpc_frame`)、Tango (`tango_frame`) の **通信を抽象化しません**。それぞれのデバイスパッケージが提供するクライアントを、単一の
`DeviceProxy` から生成することが目的です。

## インストール

```bash
pip install device-proxy-factory
```

[導入と使用例](https://ohara-lab-su.github.io/device_proxy_factory/ja/howto.html) · [変更履歴](CHANGELOG.ja.md)

## 基本仕様

- レジストリのキーは一意のデバイスクラス名（文字列）。同名の再登録は `ValueError`。
- 値は callable (`creator`)。クライアントクラス自体も登録可能。
- `DeviceProxy(device_class, *args, **kwargs)` は `creator(*args, **kwargs)` を呼ぶだけ。通信方式、`async_mode`、`config`、
  `api_spec` を解釈しません。
- `make_async_sync_factory` は HTTP/gRPC などの同期・非同期クライアント対を扱う **任意の補助関数**。`async_mode`
  はこの補助ファクトリが処理します。
- 実行時には機器の自動探索、エントリーポイントの読み込み、DB 接続を行いません。
- 単独でも機器の登録モジュールを読み込み、共通の `DeviceProxy` から生成します。

## WI-5000 と COBOTTA を一緒に使う

機器の公開入口を import すると、WI-5000 は gRPC、COBOTTA は ese774 に登録されます。
共通の `DeviceProxy` はその登録を直接利用します。専用クライアントの再登録は不要です。
以下では各機器の既存 YAML を読み込んだ `wi_config`、`cobotta_config` と
起動側で生成した `logger` を使います。

```python
import cobotta2.server_fastapi
import wi5000.server_grpc
from device_proxy_factory import DeviceProxy

wi = DeviceProxy("WI5000Ctrl", config=wi_config, logger=logger)
cobotta = DeviceProxy("CobottaCtrl", config=cobotta_config, logger=logger, async_mode=False)
```

WI-5000 は同期が既定です。COBOTTA の既定は非同期なので、ここでは
`async_mode=False` で同期クライアントを選びます。
登録 API を持たない機器は従来どおり `register_device_proxy(name, creator)` で
共通側へ直接登録できます。

既存 YAML の読み込みと現在位置からのオフセット移動・測定は [実行例](examples/wi5000_cobotta.py) を参照してください。

## 公開 API

`DeviceProxy`、`DeviceProxyEntry`、`register_device_proxy`、`unregister_device_proxy`、`get_device_proxy_entry`、
`list_device_proxies`、`create_device_proxy`、`make_async_sync_factory`。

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

## 利用ガイド

- [WI-5000 と COBOTTA の利用手順](docs/ja/howto.md)
- [機器パッケージを共通 DeviceProxy に対応させる](docs/ja/integration-contract.md)
- [登録とクライアント生成の仕様](docs/ja/specification.md)

登録名と別名は登録元をまたいで一意にしてください。競合時は `ValueError` になります。
実行時の登録だけでは型補完は更新されません。詳細は [制約](docs/ja/limitations.md) を参照してください。

[Apache License 2.0](LICENSE)

## 作者

K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

K.OHARA (ohara@mat.shimane-u.ac.jp)
