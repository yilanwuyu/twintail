**| :us: [English](../../README.md) | :jp: [日本語](./jp.md) | :cn: 中文 |**
# twintail
一个用于《世界计划 多彩舞台！feat. 初音未来》（プロジェクトセカイ カラフルステージ！）的快速命令行工具，可以下载游戏资源，也可以对资源进行加密/解密。

twintail 目前支持游戏的日服和国际服。

你可以从 [releases 页面](https://github.com/Duosion/twintail/releases/latest) 下载最新版本，或者[自行构建](#构建)。

## 使用方法
- 基本用法见[使用指南](../usage/zh.md)。
- 带示例的命令列表见[命令参考](../commands/zh.md)。

> **注意：** twintail 不再从网络上获取 app 版本和 hash。所有需要和游戏服务器通信的命令，都必须用 ``--version`` 和 ``--hash`` 自己传入。
>
> 这两个值都可以用 ``twintail app-info <apk 路径>`` 从官方 ``.apk``/``.xapk`` 文件中提取。

> **注意：** 7.1.1 给新账号注册加上了 AWS WAF 人机验证。第一次需要注册账号时，命令会自动打开验证页
> （``tools/get_waf_token.py``，需要 ``pip install websocket-client``），验证通过后自动重试。账号会被缓存，
> 所以每个服只需要验证一次。详见[命令参考](../commands/zh.md#fetch-ab)。

## 构建
### 依赖
- 安装对应平台的 [Rust](https://www.rust-lang.org/tools/install)，并确保是最新版本：
  ```
  rustup update
  ```

调试构建：
```
cargo run
```

发布构建：
```
cargo run --release
```

运行测试：
```
cargo test --workspace
```

## 致谢
- [mos9527](https://github.com/mos9527)：创建了 [sekai-apphash](https://github.com/mos9527/sekai-apphash) 仓库，twintail 曾经从这里获取 app 版本和 hash。
