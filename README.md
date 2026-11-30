**| :us: English | :jp: [日本語](docs/readme/jp.md) | :cn: [中文](docs/readme/zh.md) |**
# twintail
A fast command-line tool for Project SEKAI (プロジェクトセカイ カラフルステージ！) that allows you to download the game's assets and encrypt or decrypt them.

twintail currently supports the game's English and Japanese servers.

You can download the most recent version from the [releases page](https://github.com/Duosion/twintail/releases/latest) or [build it](#building).

## Usage
- Follow the [usage guide](/docs/usage/en.md) for a general explanation of how to use twintail.
- Follow the [command reference](/docs/commands/en.md) for a list of commands with examples.

> **Note:** twintail no longer pulls app versions and hashes from the internet. Every command that talks to the game servers requires you to pass them yourself with ``--version`` and ``--hash``.
>
> You can get both values from an official ``.apk``/``.xapk`` file with ``twintail app-info <path_to_apk>``.

> **Note:** app version 7.1.1 added an AWS WAF captcha to new account registration. The first time a command has to
> create an account it opens the captcha page automatically (``tools/get_waf_token.py``, needs ``pip install websocket-client``)
> and retries once it is solved. The account is cached afterwards, so this only has to be done once per server.
> See the [command reference](/docs/commands/en.md#fetch-ab).

## Building
### Dependencies
- Install [Rust](https://www.rust-lang.org/tools/install) for your platform and ensure that it's up-to-date.
  ```
  rustup update
  ```

To build for debugging:
```
cargo run
```

To build for release:
```
cargo run --release
```

To run tests:
```
cargo test --workspace
```

## Acknowledgements
- [mos9527](https://github.com/mos9527): Created the [sekai-apphash](https://github.com/mos9527/sekai-apphash) repository, which twintail used to pull app versions and hashes from.