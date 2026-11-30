**| :us: [English](./en.md) | :jp: [日本語](./jp.md) | :cn: 中文 |**
# twintail 命令列表
本指南可能没有覆盖每个命令的所有用法细节。

要查看 twintail 支持的全部命令，请带 ``help`` 参数运行：
```
twintail --help
```

## ``fetch ab``
下载游戏资源（assetbundle）。

> **注意：** 从 7.1.1 开始，游戏给“注册新账号”加上了 AWS WAF 人机验证。
> ``fetch ab``、``fetch ab-info`` 和 ``fetch suite`` 都要注册一个临时账号；第一次运行时 twintail 会自动打开验证页
> （调用 ``tools/get_waf_token.py``，需要 ``pip install websocket-client``），验证通过后自动重试，不需要手动复制 token。
> 如果浏览器需要代理才能访问游戏，请加 ``--proxy``，脚本和请求会使用同一个代理：
> ```
> twintail fetch suite --version <app_version> --hash <app_hash> --proxy http://127.0.0.1:7890 suite
> ```
> 注册成功后账号会缓存在 ``%APPDATA%\twintail``（Linux/macOS 为 ``$XDG_CONFIG_HOME/twintail``，未设置时为 ``~/twintail``），
> 之后的运行会直接登录，**不再需要 token 和代理**。
> 也可以用 ``--waf-token`` 手动传入 token，或用环境变量 ``TWINTAIL_NO_CAPTCHA_HELPER=1`` 关闭自动流程。

下面的每个示例都需要用 ``--version`` 和 ``--hash`` 传入游戏的 app 版本和 app hash。
这两个值不再自动获取，可以用 [``app-info``](#app-info) 从 ``.apk``/``.xapk`` 文件中提取：
```
twintail app-info game.xapk
```

### 示例
- 从日服下载全部资源，保存到名为 ``bundles`` 的文件夹。
  ```
  twintail fetch ab --version <app_version> --hash <app_hash> bundles
  ```
- 只从国际服下载文件名包含 ``scenario`` 的资源。
  ```
  twintail fetch ab --version <app_version> --hash <app_hash> --filter "scenario" --server global assets
  ```
- 使用 [assetbundle 信息文件](#fetch-ab-info) 从日服下载资源。
  ```
  twintail fetch ab --version <app_version> --hash <app_hash> --info 4.0.5.10.json --no-update bundles
  ```
- 只下载“最新资源版本”与 [assetbundle 信息文件](#fetch-ab-info) 之间的差异。
  ```
  twintail fetch ab --version <app_version> --hash <app_hash> --info 4.0.5.10.json bundles
  ```

## ``fetch ab-info``
把游戏当前可下载的全部资源列表保存成一个 ``json`` 文件，方便后续使用。

### 示例
- 下载并保存资源列表到 ``asset_version.json``，其中 ``asset_version`` 是最新的资源版本号。
  ```
  twintail fetch ab-info --version <app_version> --hash <app_hash>
  ```

## ``fetch suite``
下载 suitemaster 文件（游戏的活动、卡牌数值等配置表）。

### 示例
- 从日服下载 suitemaster 文件，保存到名为 ``suite`` 的文件夹。
  ```
  twintail fetch suite --version <app_version> --hash <app_hash> suite
  ```
- 从日服下载**未解密**的 suitemaster 文件，保存到名为 ``suite_encrypted`` 的文件夹。
  ```
  twintail fetch suite --version <app_version> --hash <app_hash> --encrypt suite_encrypted
  ```
- 日服连不上、但你有可用代理时（例如本地 Clash），可以加上 ``--proxy``：
  ```
  twintail fetch suite --version <app_version> --hash <app_hash> --proxy http://127.0.0.1:7890 suite
  ```

## ``fetch save``
从官方服务器下载玩家的存档数据。

### 示例
- 从日服下载玩家存档
  ```
  twintail fetch save --version <app_version> --hash <app_hash> --id <transfer_id> --password <transfer_password>
  ```
  - 其中 ``<transfer_id>`` 和 ``<transfer_password>`` 是你在游戏里发起“账号继承”时获得的值。
- 从国际服下载玩家存档，保存到名为 ``saves`` 的文件夹。
  ```
  twintail fetch save --version <app_version> --hash <app_hash> --id <transfer_id> --password <transfer_password> --server global
  ```

## ``app-info``
从游戏的 ``.apk``/``.xapk`` 文件中提取 app 版本和 app hash。

这两个值就是 ``--version`` 和 ``--hash`` 需要的值。

### 示例
- 打印 ``game.xapk`` 中游戏文件的 app 版本和 hash。
  ```
  twintail app-info game.xapk
  ```

## ``encrypt ab``
把 Unity assetbundle 文件加密成 Project SEKAI 使用的格式。

### 示例
- 原地加密单个文件
  ```
  twintail encrypt ab files/assetbundle0
  ```
- 加密整个目录，并把结果输出到新目录
  ```
  twintail encrypt ab ./decrypted_files ./encrypted_files
  ```

## ``encrypt suite``
加密 suitemaster 文件。

### 示例
- 原地加密单个文件
  ```
  twintail encrypt suite suite/cards.json
  ```
- 加密整个目录，并把结果输出到新目录
  ```
  twintail encrypt suite ./suite ./encrypted_suite
  ```

## ``decrypt ab``
把游戏格式的 assetbundle 解密，供其他工具使用。

### 示例
- 解密单个文件，并把结果写到新文件
  ```
  twintail decrypt ab encrypted_files/assetbundle0 decrypted_files/assetbundle0
  ```
- 递归地原地解密整个目录
  ```
  twintail decrypt ab --recursive ./encrypted_files
  ```

## ``decrypt suite``
解密 suitemaster 文件。

### 示例
- 解密单个文件，并把结果输出到新目录
  ```
  twintail decrypt suite suite/00_0m12kmj3k21mvnmx12 decrypted_suite
  ```
- 解密整个目录到新目录
  ```
  twintail decrypt suite ./encrypted ./decrypted
  ```
