# 変更履歴 — device-proxy-factory

[![en](https://img.shields.io/badge/lang-en-red.svg)](CHANGELOG.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](CHANGELOG.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.html)

## 0.0.1（未公開）

- 機器の公開モジュールを import すると、共通の `DeviceProxy` から gRPC と
  ese774 の既存の登録名と別名を利用できます。機器ごとの再登録は不要です。
  `config`、同期・非同期の選択、その他の引数は登録元に渡します。
- 登録一覧と名前の解決に読み込み済みのフレームを含めます。
  複数の登録元で名前が重なると `ValueError` になります。
  `unregister_device_proxy` の対象は共通側の直接登録だけです。
- 型生成の `--modules` で登録元を指定すると、専用クライアント型と同期・非同期の
  既定値から `core.pyi` を生成できます。従来の JSON 入力も使えます。
- WI-5000 と COBOTTA をそれぞれの YAML 設定で順番に使う例を追加しました。
- 配布する `core.pyi` には15パッケージの17入口から取得した登録名と別名の計35件を収録し、
  29の専用クライアント型を参照します。機器パッケージは Factory の実行時依存に含めません。
- 配布メタデータにホームページ、文書、ソース、課題管理、変更履歴のリンクを追加しました。

### 旧版からの移行

機器の登録モジュールを読み込み、`from device_proxy_factory import DeviceProxy` を使います。
以前のタグで配布設定が `0.2.0` だった環境では、自動更新で `0.0.1` が選ばれないため、
版を明示してください。フレーム登録を利用する場合、共通側に同名の登録を残すと競合します。

## v0.0.0（比較元）

タグ内の `pyproject.toml` は `0.2.0` と記載されています。今回からタグに合わせて版を管理します。

共通レジストリに直接登録した生成関数を名前で呼び出せます。
共通の型定義は JSON の対応表から生成します。
