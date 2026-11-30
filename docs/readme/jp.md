**| :us: [English](../../README.md) | :jp: 日本語 | :cn: [中文](./zh.md) |**
# twintail
プロジェクトセカイ カラフルステージ！のゲームアセットをダウンロード、または暗号化・復号化できる高速なコマンドラインツールです。

twintailは現在、グローバル版と日本版のサーバーに対応しています。

最新バージョンは[リリースページ](https://github.com/Duosion/twintail/releases/latest)からダウンロードするか、[ビルド](#ビルド)することができます。

## 使用方法
- twintailの基本的な使い方については[使用ガイド](../usage/jp.md)をご覧ください。
- コマンドの例付きリストについては[コマンドリファレンス](../commands/jp.md)をご覧ください。

> **注意:** twintailはアプリのバージョンとハッシュ値をインターネットから取得しなくなりました。ゲームサーバーと通信するコマンドでは、``--version`` と ``--hash`` でご自身で指定する必要があります。
>
> どちらの値も、公式の ``.apk``/``.xapk`` ファイルから ``twintail app-info <apkのパス>`` で取得できます。

> **注意:** 7.1.1 から新規アカウント登録に AWS WAF のキャプチャが追加されました。初回の登録時に
> ``tools/get_waf_token.py`` が自動でキャプチャページを開き（``pip install websocket-client`` が必要）、解けたら自動で再試行します。
> アカウントはキャッシュされるため、サーバーごとに一度だけで済みます。
> 詳細は[コマンドリファレンス](../commands/jp.md#fetch-ab)をご覧ください。

## ビルド
### 依存関係
- お使いのプラットフォーム向けの[Rust](https://www.rust-lang.org/tools/install)をインストールし、最新の状態であることを確認してください。
  ```
  rustup update
  ```

デバッグ用にビルドする場合：
```
cargo run
```

リリース用にビルドする場合：
```
cargo run --release
```

テストを実行する場合：
```
cargo test --workspace
```

## 謝辞
- [mos9527](https://github.com/mos9527)氏: アプリバージョンとハッシュ値の取得に使用していた[sekai-apphash](https://github.com/mos9527/sekai-apphash)リポジトリを作成されました。