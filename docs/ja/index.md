# device-proxy-factory

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/device_proxy_factory/en/index.html) [![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/device_proxy_factory/ja/index.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.html)

一意なデバイスクラス名から専用クライアントを生成する共通ファクトリ。HTTP・gRPC・Tango の通信処理は各デバイスパッケージが担当します。
利用する機器パッケージを読み込み、登録名を `DeviceProxy` に渡す。
機器に応じたクライアントが生成され、機器ごとの操作名で測定や制御を行える。

```{toctree}
:maxdepth: 2
:caption: 目次

specification
howto
limitations
integration-contract
api/modules
```
## 版別の変更点

0.0.2 から、利用する機器パッケージごとに [型補完を更新](howto.md) できます。

[0.0.2 · 変更履歴](https://github.com/ohara-lab-su/device_proxy_factory/blob/main/CHANGELOG.ja.md)
