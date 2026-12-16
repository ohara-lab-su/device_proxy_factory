# 実装・再設計担当 AI 向け仕様（必読）

このプロジェクトの開発規約の正本は、リポジトリ直下の `AGENTS.md` とする。
AI への指示、設計変更の承認条件、内部の確認手順はこのファイルに集約する。
README と Pages には利用者と機器パッケージ開発者に必要な仕様、使い方、制約を記載する。

## 目的と変更禁止条件

- **単一の共通 `DeviceProxy` は、デバイスクラス名から登録済み `creator` を呼び出すファクトリ**。通信方式の抽象化、デバイスの共通インターフェイス、RPC の統一、サーバー探索ではない。
- デバイスクラス名はプロセス内で一意。重複登録はエラー。同名クラスを transport 名で区別しない。
- HTTP (`ese774_frame`)、gRPC (`grpc_frame`)、Tango (`tango_frame`) は独立。共通モジュールはそれらを import しない。
- **各デバイスパッケージの専用クライアントクラスが型情報の正本**。汎用ベースクライアントの `.pyi` で代用しない。継承・追加・オーバーライドされたメソッドの署名は専用クライアント `.pyi` に従う。
- HTTP/gRPC の同期・非同期選択は登録された `creator` の責務。共通 `DeviceProxy` は `async_mode` を解釈せず `**kwargs` を転送する。Tango に async/sync ペアを強制しない。
- `config`、`api_spec`、接続引数はデバイス・フレームワーク固有。共通側は解析しない。
- 自動探索、entry_points、ネットワーク探索、デバイス DB を導入しない。登録は明示的な Python 実行による。
- 直接クライアント利用、デバイスパッケージ固有の `DeviceProxy`、共通 `DeviceProxy` のいずれも妨げない。
- 将来 DDS/MQTT を想定して RPC 型 API や `async_mode` を共通仕様にしない。現時点で実装されていると主張しない。
- デバイスパッケージ名、実在クラス名、コンストラクタは必ず実際のソースで確認する。`CobottaClient` のような架空クラスを作らない。

## デバイスパッケージの最小契約

1. 実際に生成される**専用クライアントクラス**を提供する。HTTP/gRPC では例えば `AsyncCobottaClient` と `SyncCobottaClient` のような実在のクラス。専用クラスは基本クラスを継承するだけでもよい。
2. 機器パッケージの公開入口で制御フレームに一度だけ登録する。
   利用者はその入口を import し、共通の `from device_proxy_factory import DeviceProxy` を使う。
   専用クライアントの再登録や Proxy 専用 YAML を要求しない。
   複数機器の例では、異なるフレームのクライアントを同じ `DeviceProxy` から生成し、
   一つのプログラムで順に操作できることを示す。機器の併用だけを理由に並列処理や
   繰り返しを追加しない。各操作の引数は意図した動作に必要なものに絞る。
   サンプルや文書のコード例では `try` を使わず、生成したクライアントの公開メソッドを
   操作順に直接呼ぶ。同じクライアントを使い回し、終了時にも明示的に閉じない。
   既存の機器別 YAML を各 Config で読み、`config=` と同じ logger を渡す。
3. 共通側は読み込み済みの `grpc_frame.device_proxy` と
   `ese774_frame.clients.device_proxy` の公開 API に照会する。
   登録名・別名で `create_device_proxy` に委譲し、同期・非同期の既定値やログ購読を保つ。
   対応するフレーム登録がない機器には直接登録と `make_async_sync_factory` を利用できる。
4. クライアント固有の `.pyi` をデバイスパッケージ側で管理する。サーバー API の自動公開分だけでなく、クライアント側で追加・オーバーライドしたメソッドの署名を含める。
5. 共通スタブは登録入口を指定して生成する。利用者に型対応 JSON を書かせない。
   名前・別名とモードごとの戻り型を宣言し、メソッドは既存の専用スタブを参照する。
6. 登録の正本は登録元に置き、複製やキャッシュを作らない。解除は登録元で行う。
   登録元をまたぐ同名・別名の競合は共通側の名前解決・一覧取得で ValueError とする。
   機器追加時は単独利用と `examples/wi5000_cobotta.py` のような共通利用を照合する。

## 型生成の厳密な制約

- **エージェントによる `.pyi` の直接作成・直接編集は禁止する。**
  エージェントも生成スクリプトを実行して生成・再生成できる。
  修正は生成元に反映し、再生成後に出力先と差分を確認する。
- 動的ディスパッチの型補完では、まずフレームワーク側の `make_pyi` 系モジュールに
  生成の中核を用意する。次に、エージェントが利用側パッケージ内の生成スクリプトを
  作成・保守する。このスクリプトがフレームの公開関数を import し、対象クラス・
  登録情報・出力先を渡して `.pyi` を生成する。生成処理を機器ごとに複製しない。
- 共通 Factory の動的な戻り型は、`typing_generator` の
  `--modules` に全対象の登録入口を渡して生成する。
  明示したモジュールの import で実行される処理を事前に確認する。
  フレームの実登録から名前・既定モード・専用型を取得し、機器への接続は行わない。
  従来の JSON 入力は互換用に残す。
- 生成する型宣言は `Literal[device_class]` と専用クライアント型の import だけ。各専用クライアントの `.pyi` を型チェッカーが解決する。
- Python の静的型チェッカーは、別モジュールの同名 `DeviceProxy` の overload を自動合成しない。**共通の `DeviceProxy` の戻り型を自動補完するには共通 `core.pyi` に対応を列挙する必要がある**。単なるインポート時登録だけでは実現しない。
- 生成先は**このパッケージの `src/device_proxy_factory/core.pyi`**。更新後、共通パッケージを再ビルド・再インストールする。インストール済み site-packages を書き換えることを標準手順にしない。
- 型補完には対象の機器パッケージと専用スタブが必要。機器の pyproject.toml には
  通信フレームと同じ依存区分で `device-proxy-factory` を指定し、逆依存は追加しない。
- 機器追加時は生成スクリプトで再生成する。全デバイスの自動発見は行わない。

## 変更前チェック

- `/mnt/data` 等で提供された HTTP/gRPC/Tango の実コードと既存生成器を読む。
- `DeviceProxy` が引数をそのまま creator に渡すこと、重複登録エラー、複数デバイス共存をテストする。
- 専用クライアントの override が型スタブで保持されることを静的型チェッカーで検証する（ユニットテストだけでは静的型検査は確認できない）。
- 公開仕様を変更したときは日英の README と Pages を実装に合わせる。
  内部規約を公開文書に転載しない。機器パッケージの連携方法は
  `docs/ja/integration-contract.md` と `docs/en/integration-contract.md` に記載する。
- ユーザーの承認なしにパッケージ名、登録方式、同期・非同期仕様を変更しない。

## 配布名・インポート名・README リンク（変更禁止）

- 配布名は `device-proxy-factory`、リポジトリ名と import 名は `device_proxy_factory`。
- `src/device_proxy_factory/`、`[tool.setuptools.package-data].device_proxy_factory`、Sphinx の apidoc 対象、全テスト・使用例を一致させる。
- 英語 README: `README.md`、日本語 README: `README.ja.md`。README 間の切替は同じリポジトリ内の相対リンク `README.md` / `README.ja.md` を使用する。
- README と Pages の言語切替を混同しない。README 本文はリンク修正のために書き直さない。


## 固定された配布名・インポート名（変更禁止）
- PyPI 配布名: `device-proxy-factory`
- Python import 名: `device_proxy_factory`
- Python ソース: `src/device_proxy_factory/`
- `from device_proxy_factory import DeviceProxy`
- `device_proxy` への改名は禁止。利用者が明示しない限り README 本文を再作成しない。


## GitHub Pages の共通ビルド方式（必須）

- 文書生成には Sphinx、MyST Parser、sphinx-rtd-theme、linkify-it-py を使う。
  `bash docs/build.sh` は既存の `docs/_build` と各言語の `api` ディレクトリを
  削除して再生成する。公開対象は `docs/_build/html` で、設定は
  `.github/workflows/pages.yml` にある。
- 添付の `packmol_util/docs/build.sh` を基準とし、変更は `src/packmol_util` → `src/device_proxy_factory` のみ。
- `docs/en` を `/en/` と Pages ルート `/` の双方へビルドする。`docs/ja` は `/ja/` にビルドする。
- `docs/index.md` を独立したソースツリーとしてビルドしない。`_build/root` から HTML をコピーしない。
- 配布名 `device-proxy-factory`、import 名 `device_proxy_factory`、GitHub リポジトリ名 `device_proxy_factory` を混同しない。
- README の言語切替は `README.md` / `README.ja.md` へ、Pages は `/en/index.html` / `/ja/index.html` へ。
- ビルドスクリプトを修正したら必ず元の共通方式との差分、`src` パス、生成先、toctree を検査する。
