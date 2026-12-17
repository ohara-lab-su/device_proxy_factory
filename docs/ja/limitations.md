# 利用上の制約

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/device_proxy_factory/en/limitations.html) [![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/device_proxy_factory/ja/limitations.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/ja/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.html)

1. **登録元**　読み込み済みの ese774 と gRPC の登録を利用します。
   Tango など対応する登録 API がない場合は共通側への直接登録が必要です。
2. **自動登録なし:** `pip install` のみでは登録されません。インポート時登録または明示初期化が必要です。これは意図した仕様です。
3. **名前の競合**　登録元をまたぐ同名や別名の競合は、該当名の解決時と一覧取得時に
   `ValueError` になります。同じフレーム内での上書きはそのフレームの仕様に従います。
4. **静的な型補完**　登録名やモードを静的に特定できない場合、戻り型は `Any` です。
   実行時の登録だけでは、配布済みのスタブは更新されません。
5. **実機未検証:** HTTP/gRPC/Tango の接続、Tango の同期・非同期実装、実デバイスのライフサイクルは統合テストしていません。
6. **コンストラクタ引数:** コアは一切変換しません。`async_mode` は対応するファクトリでのみ有効です。Tango の単一クライアントに渡せば、クライアントの引数として処理されます（通常は不要）。
7. **スレッド・プロセス:** レジストリはプロセス内の辞書です。複数プロセス間では共有されません。登録・解除と生成の同時実行に対する厳密な同期は提供しません。
8. **Python の対応範囲**　共通パッケージは Python 3.7 以上を対象とします。
   Python 3.7 での実行は未確認です。機器パッケージの対応版は個別に確認してください。

## 型更新の制約

更新は指定した名前だけを追加または置換します。機器の削除や改名で使わなくなった
名前は自動では消えません。同じ出力先を使う機器の更新は一つずつ実行してください。
仮想環境外でユーザー用 site-packages が無効な場合は更新できません。
出力先がシンボリックリンクの場合や、別のスタブパッケージが存在する場合は
上書きを避けるために処理を停止します。
