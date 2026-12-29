# 5ive的考公计时器

Windows 本地桌面版（纯本地 JSON 存储）与 PWA 网页版（支持离线缓存，可选云端空间码同步）双端考公刷题计时工具。
采用统一的 Apple 系统浅色风格界面，内置 **行测**、**申论**、**公安** 三套模板（公安卷不分模块、整卷一条计时）。

## 网页版（PWA / iPhone / 桌面浏览器）

在线地址：[boyboyboyv.github.io/gongkao-timer](https://boyboyboyv.github.io/gongkao-timer/)

用 iPhone Safari 打开，点「分享 → 添加到主屏幕」即可作为应用使用；首次联网加载完成并缓存后，断网也能打开并继续计时。

![网页版计时页 · iPhone](docs/screenshots/web-timer-mobile.png)

![网页版记录页 · iPhone](docs/screenshots/web-records-mobile.png)

- 支持行测、申论、公安三套模板、分模块计时、考场配速预警、套题记录、用时与得分趋势、模块设置。
- 计时前可点模块行选择起始段；计时中也可随时点行切换。
- **默认本地存储，可选云端同步**：不填写空间码时，所有数据仅保存在本机浏览器 `localStorage`；在「模块设置 → 云端同步」填写自定义空间码并连接后，可通过云端同步多台网页版设备的数据（支持软删除墓碑同步与刷新自动重连）。
- 数据与电脑版互通：设置页导出 JSON 可导入电脑版；电脑版 `%APPDATA%\GongkaoTimer\data.json` 可导入网页版。
- 网页版源码位于 `webapp/`，通过 `python tools/build_web.py` 构建并同步至根目录；静态发布分支为 `gh-pages`（主开发分支为 `main`）。

## Windows 桌面版（纯本地）

四页布局：**计时**、**专注**、**记录**、**模块设置**；桌面版仅使用本地 `%APPDATA%\GongkaoTimer\data.json` 存储，不包含云端同步。

![桌面版计时页](docs/screenshots/desktop-timer.png)

![桌面版记录页](docs/screenshots/desktop-records.png)

- **考场配速预警**：实时显示各模块领先/滞后预算，达到 80% 预警、超时触发提示音（重置/新一轮会重新启用）。
- **系统托盘后台计时**：点右上角 X 收进系统托盘继续计时；左键唤回，右键可「显示主界面 / 退出程序」；重复启动自动唤回已有实例。
- **学霸模式（专注）**：计时运行期间将白名单外的前台窗口最小化并拉回计时器（仅最小化、不结束进程）；支持暂停解除与跨暂停/继续精确累计挡回次数。
- **模块性价比与得分记录**：记录页支持录入各模块得分、做题数（`q_count`）与答对数（`q_correct`），支持用时/得分折线切换与 CSV 导出。

## 下载与运行（Windows 10/11）

可到 [Releases](../../releases) 下载打包产物（或使用源码直接运行）：

- `5ive的考公计时器.exe`：单文件版（onefile），双击即用。
- `5ive的考公计时器` 文件夹压缩包（onedir 便携版）：解压后运行 `5ive的考公计时器\5ive的考公计时器.exe`，启动更快；请保留整个文件夹（含 `_internal`）。

程序不写注册表，数据仅保存在 `%APPDATA%\GongkaoTimer\data.json`；删除该文件即可恢复初始状态。

### 源码运行

环境：Windows 10/11，Python 3.12 / 3.13（自带 `tkinter`）。

```powershell
python source\gk_timer.py
```

## 构建与测试

### 构建网页版并同步根目录

```powershell
python tools\build_web.py
```

脚本会将 `webapp/src/` 内联生成 `webapp/index.html` 与根目录 `index.html`，并同步 `manifest.webmanifest`、`sw.js`、`icons/` 到根目录。

### 运行自动化测试与语法检查

```powershell
python -m unittest discover -s tests -v
node --check webapp\src\app.js
node --check sw.js
```

无窗口桌面核心自测：

```powershell
python tools\selftest.py
```

### 打包桌面版（PyInstaller）

```powershell
.\build_exe.ps1 -Python <python.exe 路径>
```

脚本会生成单文件版 `dist_v20\5ive的考公计时器.exe` 和便携版 `dist_fast_v20\5ive的考公计时器\`。

## 仓库结构

```text
source\
  gk_timer.py       桌面版入口、窗口、页头、页面切换、单实例唤回
  timer_page.py     计时页：模块切换、配速预警、公安整卷模式、目标编辑
  focus_page.py     专注页：学霸模式开关、白名单、挡回统计
  focus_guard.py    学霸模式 Win32 前台窗口检测与最小化
  tray.py           系统托盘图标：关闭隐藏、左键唤回、右键退出
  records_page.py   记录页：趋势折线图、明细编辑、得分与 CSV 导出
  settings_page.py  设置页：模板与模块编辑、数据工具
  widgets.py        自绘控件与图表
  theme.py          Apple 系统浅色风格主题与字体/缩放
  store.py          本地 JSON（version 3）读写与数据清洗
webapp\
  src\              网页版源码（shell.html / tokens.css / styles.css / app.js）
  index.html        构建产物（单文件内联入口）
  manifest.webmanifest  PWA manifest
  sw.js             Service Worker（联网优先导航 + 离线回退）
  icons\            应用图标
tools\
  build_web.py      构建网页版并同步 manifest / sw.js / icons 到根目录
  make_icons_apple.py  生成 Apple 风格应用图标
  selftest.py       桌面版无窗口自测
tests\
  test_gongkao_timer.py  单元测试
.github\workflows\
  ci.yml            CI：unittest、网页构建、JS 语法检查
```

## 分支说明

- `main`：源码与开发主分支（包含桌面版、网页版源码、构建产物与测试）。
- `gh-pages`：GitHub Pages 静态发布分支，仅包含 `.nojekyll`、`index.html`、`sw.js`、`manifest.webmanifest`、`icons/` 与 `README.md`。

## 数据字段（version 3）

`data.json` 顶层包含 `version`（3）、`preset`、`total_target_min`、`modules`、`runs`、`ui`、`focus`。
每条 `runs` 记录包含 `id`、`name`、`preset`、`date`、`created`、`total`、`modules`（每段含 `name`、`seconds`、`target`、`score`，以及可选的 `q_count`、`q_correct`）。
`focus` 为 `{enabled, whitelist, blocked}`，`blocked` 为累计挡回次数。

## 许可证

本项目采用 [MIT License](LICENSE) 开源。
