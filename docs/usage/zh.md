**| :us: [English](./en.md) | :jp: [日本語](./jp.md) | :cn: 中文 |**
# twintail 使用指南
下面是一份 twintail 的快速上手指南。

## 服务器选择
部分命令需要指定游戏服务器，包括**所有**下载命令，以及一部分加密/解密命令。

不指定时默认为日服。如果想从国际服下载，请在命令里加上 ``--server global``。

## App 版本与 Hash
twintail 不再从网络上自动获取游戏的 app 版本和 app hash。

所有需要和游戏服务器通信的命令，都必须自己传入这两个值：
```
twintail fetch ab --version <app_version> --hash <app_hash> assetbundles
```
- ``<app_version>`` 换成游戏的 app 版本（例如 ``7.1.1``）
- ``<app_hash>`` 换成游戏的 app hash（例如 ``6db704c5-ef80-4920-b7a4-bbddb7478093``）

两个值都可以从官方的 ``.apk``/``.xapk`` 文件中提取：
```
twintail app-info <path_to_apk>
```
- twintail 会打印文件里的 app 版本和找到的每一个 app hash。
- 游戏更新后这两个值会变，重新运行上面的命令、换成新值即可。

## 7.1.1 的人机验证（AWS WAF Captcha）
从 7.1.1 开始，游戏给**注册新账号**（``POST /api/user``）加上了 AWS WAF 人机验证。
``fetch ab``、``fetch ab-info``、``fetch suite`` 都需要注册一个临时账号，所以第一次运行会卡在这一步。

**twintail 会自动处理，不需要手动复制链接和 token：**

1. 命令发现需要验证后，会自动启动 ``get_waf_token.py``（优先用仓库里的 ``tools/get_waf_token.py``，发布版找不到文件时会用内置副本），用 Edge 打开验证页；
2. 页面通常会自动通过（显示「正解です / 成功しました」）；如果出现拼图，在窗口里点一下即可；
3. 脚本拿到 token 后，twintail 会自动带上它重试，并接着下载。

你会看到类似输出：
```
the game requires a captcha to register an account (http 426), opening the captcha page...
opening the captcha page, solve it in the browser window...
captcha solved, retrying...
[2/2] Downloading files...
```

### 运行条件
自动流程只依赖设备上已有的 Python 和浏览器，**不需要** ``tools/`` 目录（发布版内置了脚本副本，运行时会释放到 ``%TEMP%\twintail\get_waf_token.py``）：

- Python 3，且 ``python`` / ``python3`` / ``py -3`` 中任意一个在 PATH 里；
- ``websocket-client``：
  ```
  python -m pip install websocket-client
  ```
- Edge 或 Chrome；
- 首次运行能弹出浏览器窗口（纯命令行/服务环境不行）。

缺少 Python 时不会静默失败：会提示 ``no python interpreter found``，然后回到原来的行为——打印验证页链接，手动解完用 ``--waf-token`` 传入。

### 代理与 IP 绑定
WAF token 与“解出验证码时的出口 IP”绑定。如果你的浏览器需要代理（例如 ``127.0.0.1:7890``）才能访问游戏，
给 twintail 加上 ``--proxy`` 即可，它会把这个代理同时用于启动脚本和后续请求：

```
twintail fetch suite --version <app_version> --hash <app_hash> --proxy http://127.0.0.1:7890 suite
```

### 手动方式与关闭自动
- 已经有 token 时，用 ``--waf-token <token>`` 会跳过自动流程。
- 设置环境变量 ``TWINTAIL_NO_CAPTCHA_HELPER=1`` 可关闭自动启动，此时命令会像以前一样打印验证页链接。
- 想手动跑脚本也可以：
  ```
  python tools/get_waf_token.py --proxy http://127.0.0.1:7890 "<验证页链接>"
  ```

### 只需要验证一次
注册成功后，twintail 会把账号缓存在 ``%APPDATA%\twintail\account-<server>.json``
（Linux/macOS 为 ``$XDG_CONFIG_HOME/twintail/``，未设置时为 ``~/twintail/``）。之后运行同样的命令会直接用这个账号登录，
既不需要 ``--waf-token``，也不需要 ``--proxy``：

```
twintail fetch suite --version <app_version> --hash <app_hash> suite
```

删掉那个文件就会强制重新注册（也就是再走一次上面的自动验证）。

## 下载资源

### Assetbundle
Assetbundle 是游戏的主要资源类型，音乐、3D 模型等都在里面。

用 ``fetch ab`` 下载：
```
twintail fetch ab --version <app_version> --hash <app_hash> assetbundles
```
- 会下载最新资源版本的全部资源，保存到 ``assetbundles`` 文件夹。
- 想换位置就把 ``assetbundles`` 换成你想要的路径。

更详细的用法见[命令参考](../commands/zh.md#fetch-ab)。

### Suitemaster 文件
Suitemaster 文件是游戏用来判断当前有哪些活动、卡牌数值是多少等等的配置表。

用 ``fetch suite`` 下载：
```
twintail fetch suite --version <app_version> --hash <app_hash> suitemaster_files
```
- 会下载最新资源版本的全部 suitemaster 文件，保存到 ``suitemaster_files`` 文件夹。
- 想换位置就把 ``suitemaster_files`` 换成你想要的路径。

更详细的用法见[命令参考](../commands/zh.md#fetch-suite)。

### Assetbundle 信息文件
Assetbundle 信息文件告诉游戏当前有哪些资源可以下载。

用 ``fetch ab-info`` 下载：
```
twintail fetch ab-info --version <app_version> --hash <app_hash>
```
- 会在当前目录生成一个以最新资源版本命名的 ``.json`` 文件（例如 ``7.1.0.100.json``）。

更详细的用法见[命令参考](../commands/zh.md#fetch-ab-info)。

### 存档数据
存档里包含玩家拥有的角色、服装、歌曲等信息。

使用这个命令前，需要先在游戏里发起账号继承：
1. 登录游戏，点击右上角的三条横线图标。
2. 找到并点击带两台手机图标的按钮：“账号继承”。
3. 弹窗中点击右侧的大按钮：“转移到其他 OS”。
4. 在密码栏里输入一个安全密码。
   - 下文把这个密码称为 ``transfer_password``。
5. 密码长度在 8–16 位之间时，弹窗右下角的绿色按钮会变为可点击。
6. 点击这个绿色按钮：“设置密码”。
7. 新弹窗会显示继承 ID 和密码，记下来。
   - 下文把这个继承 ID 称为 ``transfer_id``。

然后运行：
```
twintail fetch save --version <app_version> --hash <app_hash> --id <transfer_id> --password <transfer_password>
```
- ``<transfer_id>`` 和 ``<transfer_password>`` 填上面游戏给你的值。

下载完成后，原本那台设备会暂时无法登录该账号。要恢复，需要用同样的 ``transfer_id`` 和 ``transfer_password`` 把账号继承回去：
1. 打开游戏，停在标题画面。
2. 点击右上角的三条横线图标。
3. 在打开的窗口里，点击左上角带两台手机图标的按钮。
4. 新窗口里点击右侧的大按钮：“转移到其他 OS”。
5. 第一个输入框填 ``transfer_id``。
6. 第二个输入框填 ``transfer_password``。
7. 点击右下角的绿色按钮。
8. 再点一次右下角的绿色按钮。
9. 现在应该可以正常登录了。

## 加密与解密资源
默认情况下，twintail 下载的文件都是已解密的。

如果需要重新加密，可以使用 twintail 的加密/解密命令。

### Assetbundle
游戏要求它下载的 assetbundle 用特定方式加密。

用 ``encrypt ab`` / ``decrypt ab`` 加解密：
```
twintail encrypt ab <directory_of_decrypted_assetbundles>
```
- ``<directory_of_decrypted_assetbundles>`` 换成你要加密的已解密 assetbundle 目录。
- 想递归加密（包括子目录里的文件）可以加 ``--recursive``。

```
twintail decrypt ab <directory_of_encrypted_assetbundles>
```
- ``<directory_of_encrypted_assetbundles>`` 换成你要解密的已加密 assetbundle 目录。

更详细的用法见命令参考里的 [encrypt](../commands/zh.md#encrypt-ab) 和 [decrypt](../commands/zh.md#decrypt-ab)。

### Suitemaster 文件
游戏从服务器下载的 suitemaster 文件是加密的。

**由于 suitemaster 加解密的实现方式，你必须[指定服务器](#服务器选择)，也就是这些文件是从哪个服下载的。**

用 ``encrypt suite`` / ``decrypt suite`` 加解密：
```
twintail encrypt suite <directory_of_suitemaster_files> encrypted_suite
```
- ``<directory_of_suitemaster_files>`` 换成要加密的 suitemaster 文件目录。
- 加密结果会输出到 ``encrypted_suite`` 目录。

```
twintail decrypt suite <directory_of_encrypted_suitemaster_files> decrypted_suite
```
- ``<directory_of_encrypted_suitemaster_files>`` 换成要解密的加密 suitemaster 文件目录。
- 解密结果会输出到 ``decrypted_suite`` 目录。

更详细的用法见命令参考里的 [encrypt](../commands/zh.md#encrypt-suite) 和 [decrypt](../commands/zh.md#decrypt-suite)。

## 常见问题

### 终端报错“不允许使用与号(&)”
命令行里的 ``&`` 是保留运算符，整个链接必须用双引号括起来：
```
python tools/get_waf_token.py --proxy http://127.0.0.1:7890 "https://production-game-api.sekai.colorfulpalette.org/...&Policy=...&Signature=...&Key-Pair-Id=..."
```
不加引号的写法只适用于 bash / zsh。

### 验证页打开是空白、一直转圈
说明 AWS 的验证脚本没加载出来，多半是网络问题。给 helper 加上 ``--proxy``，让它和浏览器走同一个代理。

### 报了 405 或 ``x-amzn-waf-action: captcha``
token 过期或被拒绝。重新解一次；同时确认浏览器和 twintail 的出口 IP 一致（用同一个代理）。

### 报了 426
说明请求里没带 token。正常情况下 twintail 会自动打开验证页；只有在你设置了 ``TWINTAIL_NO_CAPTCHA_HELPER=1``、
或者手动传了无效的 ``--waf-token`` 时才会看到这个错误。按上面的手动流程处理即可。

### 没有弹出浏览器
说明自动流程没跑起来。先在命令行确认 ``python --version`` 和 ``python -m pip install websocket-client`` 正常，
再确认 ``tools/get_waf_token.py`` 存在（发布版自带副本，一般不会缺；也可以用 ``TWINTAIL_WAF_HELPER`` 指定路径）。

### 报 ``InvalidKey``
链接被截断，或者末尾粘上了终端的颜色控制字符。重新复制，或者直接交给 ``tools/get_waf_token.py`` 打开。
