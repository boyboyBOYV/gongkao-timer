# 5ive的考公计时器 · Windows 本地版 v1.8 + 离线网页版

纯本地运行的考公刷题计时器：分模块计时、套题命名、历史用时/得分折线、日间/夜间主题，以及计时中挡回其他程序的「学霸模式」。
关闭窗口（点右上角 X）不会退出，而是收进系统托盘继续计时；右键托盘图标可显示或退出。
内置行测、申论、公安三种模板，其中公安卷不分模块、整卷一条计时。
不联网、不注册、不上传数据。

## 网页版（iPhone / 离线）

在线地址：[boyboyboyv.github.io/gongkao-timer](https://boyboyboyv.github.io/gongkao-timer/)

用 iPhone Safari 打开，点「分享 → 添加到主屏幕」。首次联网加载完成后，断网也能打开并继续计时；数据只保存在本机浏览器。

![网页版计时页 · iPhone](docs/screenshots/web-timer-mobile.png)

![网页版记录页 · iPhone](docs/screenshots/web-records-mobile.png)

- 网页版已复刻三套模板、分模块计时、套题记录 / 用时与得分趋势、模块设置。
- 计时前可以点模块行选择从哪一段开始；计时中仍可随时点行切换。网页版与电脑版行为一致。
- 网页版不能拦截其他 App，专注页改为记录离开次数和时长；真正限制请用 iOS「屏幕使用时间 / 专注模式」。
- 数据与电脑版互通：设置页导出 JSON 可导入电脑版；电脑版 `%APPDATA%\GongkaoTimer\data.json` 可导入网页版。
- 源码在 `webapp/`，构建 `python tools\build_web.py`，静态文件发布在 `gh-pages` 分支。

## Windows 桌面版

![计时页](docs/screenshots/timer-light.png)

![专注页 · 学霸模式](docs/screenshots/focus-light.png)

![公安整卷计时](docs/screenshots/police-timer.png)

## 下载即用（Windows 10/11）

到 [Releases](../../releases) 下载：

- `gongkao-timer-v1.8-onefile.exe`：单文件版（就是「5ive的考公计时器-单文件版」），双击就跑，适合直接放桌面。
- `gongkao-timer-v1.8-portable.zip`：快速版，解压后运行 `5ive的考公计时器\5ive的考公计时器.exe`，启动更快；整个文件夹要一起保留。

程序不写注册表，数据只存在 `%APPDATA%\GongkaoTimer\data.json`，删掉这个文件就恢复初始状态。

## 运行

环境：Windows 10/11，Python 3.13（自带 tkinter）。

```powershell
cd <项目根>
python source\gk_timer.py
```

数据保存在 `%APPDATA%\GongkaoTimer\data.json`；删除该文件即可恢复初始状态。

## v1.8 功能

- 应用名称统一为「5ive的考公计时器」，窗口、页头、托盘提示与设置页版本信息同步更新；数据目录仍为 `%APPDATA%\GongkaoTimer`，旧记录不会丢。
- 开始计时前，点任意模块行即可选择起始模块；点「开始计时」后从该模块开始累计，前面未做的模块保持 0。计时中点击模块行切换的行为保持不变。
- 网页版同步此功能，并更新为「5ive的考公计时器 · 离线网页版 v1.1」。

## v1.7 功能

- 点窗口右上角 X 不再退出，而是收进系统托盘（任务栏右下角的通知区域），计时照常继续，数据不会丢。
- 托盘图标左键单击（或双击）立即把窗口叫回来；右键弹出「显示主界面 / 退出程序」菜单。
- 真正退出走托盘右键「退出程序」；如果还有未保存的计时，会先弹确认框（会先把窗口叫回前台再问）。
- 学霸模式在收起状态下仍然生效：白名单外的窗口照样被最小化，但不会把计时器从托盘弹出来。
- 重复启动程序时，如果已有实例藏在托盘里，会自动把它唤回，而不是只弹一句“已经在运行”。
- 托盘图标不可用时（极端情况）X 退化为普通最小化，保证不会出现“关掉后找不回来”。

## v1.6 功能

- 新增「专注」页：学霸模式开关、白名单管理、本次/累计挡回次数，一处集中管理。
- 开启学霸模式后，计时运行期间白名单以外的前台窗口会被最小化，并立即把计时器拉回前台；只最小化窗口，不结束任何进程，不会丢未保存的内容。
- 白名单可点「+ 添加程序」选择任意 `.exe`，最多 50 个，默认只放行资源管理器；任务栏、开始菜单、输入法、UAC 弹窗属于系统外壳，始终放行。
- 暂停、结束、重置会立刻解除锁定；计时页「总用时」标题旁显示「学霸模式 锁定中 · 挡回 N 次」，暂停后变为「已暂停」。
- 全屏独占（DirectX）的游戏可能挡不住；控制台窗口按窗口所属的宿主进程判断，把 `cmd.exe` 加进白名单可能不生效。

## v1.5 功能（保留）

- 计时进行中点任意科目行即可直接跳过去（上一段的用时自动结清），也可以点「下一模块」顺序推进。
- 「公安」模板：单模块整卷计时（默认 120 分钟），计时页不出现「下一模块」，记录与趋势按整卷一条处理。
- 三种模板可在计时页一键切换；小时/分钟/秒目标都可逐块调整，记录页可修正实际用时。
- 记录页筛选与折线支持「全部 / 行测 / 申论 / 公安」；单模块记录只画总用时（或总分）一条曲线。
- 页面切换为新旧两页联动的横移动画（约 0.24 秒）；模块行、按钮、导航胶囊、进度条和 Toast 都有 eased 过渡。
- 页头不放自绘的「最小化」按钮；需要收进任务栏时使用 Windows 标题栏的最小化，计时继续在后台累计。
- 分模块模板每套固定从第 1 段开始；计时中点任意科目行可立即切换，但模块行不能拖动排序。
- 记录页每块可录入得分，列表和详情显示总分；折线图可在「用时 / 得分」之间切换，得分模式统计有分套数、平均分和最高分。
- 右上角「日间 / 夜间」即时切换，不重置正在跑的计时；选择写入 `ui.theme`。
- 套题命名、分模块/总用时、CSV 导出（含总分和每块得分）、重命名/删除、单实例运行。

## 截图

| 计时页（学霸模式锁定） | 专注页（夜间） |
| --- | --- |
| ![锁定](docs/screenshots/focus-lock.png) | ![专注夜间](docs/screenshots/focus-dark.png) |

| 记录页（日间） | 设置页（日间） |
| --- | --- |
| ![记录页](docs/screenshots/records-light.png) | ![设置页](docs/screenshots/settings-light.png) |

| 计时页（夜间） | 调整目标 |
| --- | --- |
| ![夜间](docs/screenshots/timer-dark.png) | ![调整目标](docs/screenshots/dialog-target.png) |

## 自测

```powershell
python tools\selftest.py
python tools\check_animations.py
python tools\check_drag_events.py
python tools\check_dialogs.py
python tools\check_focus_guard.py
python tools\check_tray.py
```

`selftest.py` 覆盖数据、计时、保存、记录、主题、点击切科目、禁止拖动、得分与得分图表、公安整卷模板，以及学霸模式的开关、白名单、暂停解除与持久化；`check_animations.py` 验证联动切页、导航动画、主题/页头 hover 和最小化/恢复；`check_drag_events.py` 验证计时页拖动不会改变顺序；`check_dialogs.py` 验证目标编辑（含公安整卷）和记录数据编辑弹窗的解析与保存；`check_focus_guard.py` 用真实 Win32 窗口验证白名单外窗口会被最小化、白名单内不会；`check_tray.py` 验证点 X 收进托盘后计时继续、托盘左键/菜单/重复启动都能唤回；`check_preview_police.py` 与 `check_preview_focus.py` 生成演示截图。

## 打包（PyInstaller）

需要 PyInstaller 6.x。下面以本机 Python 3.13 为例，`$py` 换成实际解释器路径：

```powershell
$proj = "<项目根>"
$py = "<Python 3.13 路径>\python.exe"
& $proj\build_exe.ps1 -Python $py
```

脚本会先生成单文件版 `dist_v18\5ive的考公计时器.exe`，再生成快速版 `dist_fast_v18\5ive的考公计时器\`。也可以手动执行：

```powershell
$base = & $py -c "import sys; print(sys.base_prefix)"
$tcl = Join-Path $base "tcl\tcl8.6"
$tk = Join-Path $base "tcl\tk8.6"

# 单文件版
& $py -m PyInstaller --noconfirm --clean --onefile --windowed `
  --name "5ive的考公计时器" --icon "$proj\app_icon.ico" `
  --manifest "$proj\app.manifest" `
  --add-data "$proj\app_icon.ico;." `
  --add-data "$tcl;tcl/tcl8.6" --add-data "$tk;tcl/tk8.6" `
  --distpath "$proj\dist_v18" --workpath "$proj\build_v18" `
  --specpath "$proj\build_v18" "$proj\source\gk_timer.py"

# 快速版（onedir，启动更快，推荐交付）
& $py -m PyInstaller --noconfirm --clean --onedir --windowed `
  --name "5ive的考公计时器" --icon "$proj\app_icon.ico" `
  --manifest "$proj\app.manifest" `
  --add-data "$proj\app_icon.ico;." `
  --add-data "$tcl;tcl/tcl8.6" --add-data "$tk;tcl/tk8.6" `
  --distpath "$proj\dist_fast_v18" --workpath "$proj\build_fast_v18" `
  --specpath "$proj\build_fast_v18" "$proj\source\gk_timer.py"
```

打包后的快速版必须保留整个 `5ive的考公计时器` 文件夹（含 `_internal`），不能只移动 exe。

## 结构

```text
source\
  gk_timer.py     入口、窗口、页头、页面切换、主题初始化
  timer_page.py   计时页：模块、顺序计时、公安整卷模式、目标编辑、开始/暂停/结束
  focus_page.py   专注页：学霸模式开关、白名单、拦截统计
  focus_guard.py  学霸模式的前台窗口检测与最小化（Win32，只挡不杀）
  tray.py         系统托盘图标：关闭即隐藏、左键唤回、右键菜单退出
  records_page.py 记录页：折线图、套题明细、用时/得分编辑、CSV
  settings_page.py 设置页：模板、模块编辑、数据工具
  widgets.py      自绘控件：按钮、开关、输入框、卡片、折线图等
  theme.py        日/夜色板与运行时换色
  store.py        本地 JSON 读写
app.manifest      Windows DPI 感知清单（避免打包版右侧被裁）
app_icon.ico      程序图标
build_exe.ps1     一键打包单文件版 / 快速版
tools\
  selftest.py     无窗口自测
  check_animations.py 页面动效/最小化冒烟测试
  check_drag_events.py 拖拽事件冒烟测试
  check_dialogs.py 目标与记录编辑弹窗测试
  check_focus_guard.py 学霸模式真实窗口拦截测试
  check_tray.py   托盘隐藏/唤回/退出路径测试
  check_preview_police.py 公安模板演示数据与截图
  check_preview_focus.py 专注页演示截图
  check_packaged.py 已打包 exe 的窗口截图冒烟测试
```

## 数据字段

`data.json` 顶层包含 `preset`、`total_target_min`、`modules`、`runs`、`ui`、`focus`，`version` 为 3。
`preset` 可为 `行测` / `申论` / `公安`；公安只有 1 个模块 `公安专业科目`，且 `total_target_min` 与该模块目标一致。
每条 `runs` 记录包含 `name`、`preset`、`date`、`total`、`modules`（每段 `name/seconds/target/score`）。
`score` 可为 `None`（未录分）；`total` 在编辑实际用时后按模块用时重新求和。
`ui.theme` 为 `dark` 或 `light`。
`focus` 为 `{enabled, whitelist, blocked}`：白名单条目是 `{name, exe, path}`，`exe` 按小写文件名匹配；`blocked` 是累计挡回次数。

## 说明

个人备考自用项目，代码可自由参考；转载或二次分发请注明出处（boyboyBOYV）。
