**| :us: [English](./en.md) | :jp: 日本語 | :cn: [中文](./zh.md) |**
# twintail コマンド一覧
このガイドには、すべてのコマンドの使用方法の詳細が含まれていない場合があります。

twintailが持つすべてのコマンドを確認するには、``help``フラグを付けて実行してください。
```
twintail --help
```

## ``fetch ab``
ゲームのアセットをダウンロードします。

> **注意:** アプリバージョン 7.1.1 から、新規アカウント登録に AWS WAF のキャプチャが追加されました。
> ``fetch ab``、``fetch ab-info``、``fetch suite`` は一時アカウントを登録するため、初回は ``tools/get_waf_token.py`` が
> 自動でキャプチャページを開き（``pip install websocket-client`` が必要）、解けたら自動で再試行します。
> ブラウザがプロキシ経由でゲームに接続している場合は ``--proxy`` を指定してください（ヘルパーとリクエストで同じプロキシを使います）:
> ```
> twintail fetch suite --version <app_version> --hash <app_hash> --proxy http://127.0.0.1:7890 suite
> ```
> 登録したアカウントは ``%APPDATA%\twintail``（Linux/macOS は ``$XDG_CONFIG_HOME/twintail``、未設定なら ``~/twintail``）に保存され、
> 次回以降はトークンもプロキシも不要です。
> ``--waf-token`` で手動指定するか、``TWINTAIL_NO_CAPTCHA_HELPER=1`` で自動処理を無効にできます。

以下のすべての例では、ゲームのアプリバージョンとアプリハッシュを``--version``と``--hash``で指定する必要があります。
これらの値は自動取得されません。[``app-info``](#app-info)で``.apk``/``.xapk``ファイルから取得できます。
```
twintail app-info game.xapk
```

### 例
- 日本サーバーからすべてのアセットをダウンロードし、``bundles``というフォルダに保存します。
  ```
  twintail fetch ab --version <app_version> --hash <app_hash> bundles
  ```
- グローバルサーバーから、名前に``scenario``を含むアセットのみをダウンロードします。
  ```
  twintail fetch ab --version <app_version> --hash <app_hash> --filter "scenario" --server global assets
  ```
- [アセットバンドル情報ファイル](#fetch-ab-info)を使用して日本サーバーからアセットをダウンロードします。
  ```
  twintail fetch ab --version <app_version> --hash <app_hash> --info 4.0.5.10.json --no-update bundles
  ```
- 最新のアセットバージョンと[アセットバンドル情報ファイル](#fetch-ab-info)の差分のみをダウンロードします。
  ```
  twintail fetch ab --version <app_version> --hash <app_hash> --info 4.0.5.10.json bundles
  ```

## ``fetch ab-info``
ゲームの全アセットのリストを``json``ファイルとして保存します。

### 例
- ゲームの全アセットのリストをダウンロードし、``asset_version.json``として保存します（asset_versionは最新のアセットバージョン）。
  ```
  twintail fetch ab-info --version <app_version> --hash <app_hash>
  ```

## ``fetch suite``
Suitemasterファイルをダウンロードします。

### 例
- 日本サーバーからSuitemasterファイルをダウンロードし、``suite``というフォルダに保存します。
  ```
  twintail fetch suite --version <app_version> --hash <app_hash> suite
  ```
- 日本サーバーから暗号化されたSuitemasterファイルをダウンロードし、``suite_encrypted``というフォルダに保存します。
  ```
  twintail fetch suite --version <app_version> --hash <app_hash> --encrypt suite_encrypted
  ```

## ``fetch save``
公式サーバーからプレイヤーのセーブデータをダウンロードします。

### 例
- 日本サーバーからプレイヤーのセーブデータをダウンロードします。
  ```
  twintail fetch save --version <app_version> --hash <app_hash> --id <transfer_id> --password <transfer_password>
  ```
  - ``<transfer_id>``と``<transfer_password>``は、引継ぎ開始時にゲームから提供された値です。
- グローバルサーバーからプレイヤーのセーブデータをダウンロードし、``saves``というフォルダに保存します。
  ```
  twintail fetch save --version <app_version> --hash <app_hash> --id <transfer_id> --password <transfer_password> --server global
  ```

## ``app-info``
ゲームの``.apk``/``.xapk``ファイルからアプリバージョンとアプリハッシュを抽出します。

``--version``と``--hash``に指定する値はこれらです。

### 例
- ``game.xapk``内のゲームファイルのアプリバージョンとハッシュを表示します。
  ```
  twintail app-info game.xapk
  ```

## ``encrypt ab``
Project SEKAIで使用するUnityアセットバンドルファイルを暗号化します。

### 例
- 単一のファイルをその場で暗号化
  ```
  twintail encrypt ab files/assetbundle0
  ```
- ディレクトリ全体を暗号化し、結果を新しいディレクトリに出力
  ```
  twintail encrypt ab ./decrypted_files ./encrypted_files
  ```

## ``encrypt suite``
Suitemasterファイルを暗号化します。

### 例
- 単一のファイルをその場で暗号化
  ```
  twintail encrypt suite suite/cards.json
  ```
- ディレクトリ全体を暗号化し、結果を新しいディレクトリに出力
  ```
  twintail encrypt suite ./suite ./encrypted_suite
  ```

## ``decrypt ab``
他のツールで使用するためにゲーム形式のアセットバンドルを復号化します。

### 例
- 単一のファイルを復号化し、結果を新しいファイルに出力
  ```
  twintail decrypt ab encrypted_files/assetbundle0 decrypted_files/assetbundle0
  ```
- ディレクトリ全体をその場で再帰的に復号化
  ```
  twintail decrypt ab --recursive ./encrypted_files
  ```

## ``decrypt suite``
Suitemasterファイルを復号化します。

### 例
- 単一のファイルを復号化し、結果を新しいディレクトリに出力
  ```
  twintail decrypt suite suite/00_0m12kmj3k21mvnmx12 decrypted_suite
  ```
- ディレクトリ全体を新しいディレクトリに復号化
  ```
  twintail decrypt suite ./encrypted ./decrypted
  ```