# 5ive的考公计时器 · 离线网页版

移动优先的行测 / 申论 / 公安套题计时器。用 iPhone Safari 打开后「添加到主屏幕」，首次加载完成即可断网使用；记录、模板和设置只保存在本机浏览器。

在线地址：<https://boyboyboyv.github.io/gongkao-timer/>

## 功能

- 行测、申论、公安三套模板；行测 / 申论分模块，公安整卷一条计时。
- 固定顺序计时：默认从第 1 段开始；计时前可点模块行选择起始段，计时中也可点行切换，不能拖动排序。
- 总用时、分模块用时、目标进度、到点提示、暂停 / 继续 / 结束保存。
- 套题记录：用时趋势、得分趋势、用时 / 得分切换、筛选、明细、改用时 / 改分数、重命名、删除。
- 模板设置：模块增删、目标分钟、上下移动、总时长；三套默认模板一键恢复。
- 专注提醒：统计计时中离开页面的次数与时长；网页无法拦截其他 App，真正限制请用 iOS「屏幕使用时间 / 专注模式」。
- 数据互通：导出 JSON 可导入 Windows 桌面版；桌面版 `data.json` 也可导入这里。CSV 可给 Excel 用。
- 离线：`manifest.webmanifest` + `sw.js` 缓存应用外壳；本地数据不联网、不上传。

## 目录

```text
webapp/
  index.html              构建后的单文件入口（CSS / JS 已内联）
  manifest.webmanifest    PWA manifest
  sw.js                   service worker 缓存
  icons/                  192 / 512 / maskable / apple-touch-icon
  src/shell.html          HTML 壳
  src/styles.css          设计系统与响应式样式
  src/app.js              状态、计时、记录、设置、专注、导入导出
tools/build_web.py        把 src 内联成 index.html
```

## 构建

```powershell
python tools\build_web.py
```

构建脚本只做字符串替换，不依赖第三方库。修改 `webapp/src/` 后重新构建，再部署 `webapp/`。

## 部署

仓库用 `gh-pages` 分支发布静态文件：

```powershell
git subtree push --prefix webapp origin gh-pages
```

GitHub Pages 的 source 设为 `gh-pages` / `/`。`.nojekyll` 已放在 `webapp/`，subtree 会带到分支根目录。

## 数据格式

内部状态用 camelCase，存在 `localStorage` 的 `gkt.web.state.v1`；导入 / 导出会转换成桌面版兼容的 version 3 字段：`preset`、`total_target_min`、`modules[{name,target_min}]`、`runs[...]`。网页的 `created` 用毫秒，导出时转成秒；导入时小于 `1e12` 的 `created` 按秒处理。

## 已知边界

- iOS 不允许网页监控或强制关闭其他 App，网页版做不了 Windows 的「学霸模式」。
- 首次打开需要联网完成缓存；之后断网可打开。直接用 `file://` 双击 `index.html` 也能计时，但 `file://` 不能注册 service worker，无法获得 PWA 离线缓存。
- iOS 主屏幕 Web App 与 Safari 可能各自保存一套本地数据，建议固定用同一个入口打开；换手机或清理网站数据前先在设置页导出 JSON。
- 计时按时间戳计算，锁屏 / 切走再回来会按实际时间继续；离开超过 30 分钟自动暂停，不把整段离开时间算进套题。
