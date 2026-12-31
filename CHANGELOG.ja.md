# 変更履歴 — device-proxy-factory

[![en](https://img.shields.io/badge/lang-en-red.svg)](CHANGELOG.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](CHANGELOG.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.html)

## v0.0.7 (2026-12-31)

- 直前の24時間に行った一連の修正に致命的な不具合が多数見つかったため、
  v0.0.6 の変更を取り消し、同期・非同期のクライアント選択と型宣言の生成を
  v0.0.5 の実装に戻した。
  [v0.0.6 の変更](https://github.com/ohara-lab-su/device_proxy_factory/pull/15)を取り込む直前の `main` と、
  [復元版 v0.0.7](https://github.com/ohara-lab-su/device_proxy_factory/pull/16) の差は、
  `pyproject.toml` の版番号と変更履歴に限られる。v0.0.6 のタグも残した。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.0.6 (2026-12-31)

- 同期・非同期のクライアント選択と型宣言の生成で、分岐と反復を明示した。
  選択の結果、引数、エラーと生成される宣言は従来どおり。
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.0.5 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.0.4 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.0.3 (2026-12-22)

- パッケージの `__version__` と `version.py` の `version()` で、
  インストールした配布物の版を取得できる。版番号は pyproject.toml で管理する。
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## 0.0.2

### 機器パッケージごとに型補完を更新

- 0.0.1 で配布した `core.pyi` から機器固有の型参照を外しました。使っていない機器の
  クライアントを参照せず、導入した機器の登録内容に合わせて補完できます。
- 機器パッケージ向けに `device_proxy_factory.make_pyi.update_device_stub` を追加しました。
  登録名ごとに同期・非同期と引数省略時の戻り型を更新し、他の登録名の宣言を保持します。
  従来の `typing_generator` の JSON 入力と `--modules` も引き続き使えます。

### 0.0.1 からの移行

従来の機器別の補完を使うには、対応する機器パッケージを導入し、IDE と同じ Python で
パッケージごとに型を更新してください。CapInspector では
`python -m cap_inspector.install-pyi` を実行します。
実行時の登録、引数の転送、クライアントの選択に変更はありません。

## 0.0.1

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
フレーム登録を利用する場合、共通側に同名の登録を残すと競合します。

## 0.0.0

共通レジストリに直接登録した生成関数を名前で呼び出せます。
共通の型定義は JSON の対応表から生成します。
