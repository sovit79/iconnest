<p align="center"><img src="docs/images/banner.png" alt="IconNest — 把散乱的桌面图标经搜索·分类引擎整理成每显示器的网格" width="100%"/></p>

<h1 align="center">IconNest — 桌面图标分类整理工具</h1>

<p align="center">
  <a href="README.md">한국어</a> ·
  <a href="README.en.md">English</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.es.md">Español</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows-0ea5e9" alt="Platform: Windows"/>
  <img src="https://img.shields.io/badge/license-Proprietary-22d3ee" alt="License: Proprietary"/>
  <img src="https://img.shields.io/badge/languages-33-f59e0b" alt="33 UI languages"/>
  <a href="https://github.com/sovit79/iconnest/releases"><img src="https://img.shields.io/github/v/release/sovit79/iconnest?color=FF8C1A&label=release" alt="Release"/></a>
</p>

IconNest 直接读取 Windows 桌面的**真实 ListView**，扫描每个图标，自动分类（游戏/程序/文档/媒体/压缩包/文件夹），再按显示器整齐成组排列。文件不移动——只改图标坐标，随时可撤销。

> **💜 支持请花 $0.99** — 安装包在本仓库 [Releases](https://github.com/sovit79/iconnest/releases) **人人免费下载**。如果你觉得好用，欢迎在 [Microsoft Store 花 $0.99 购买](https://apps.microsoft.com/detail/9NXLTNRFBF19)以示支持。免费版与付费版功能 100% 相同，购买就是开发与更新的动力。

- Microsoft Store: https://apps.microsoft.com/detail/9NXLTNRFBF19 *（审核通过后上线）*
- 主页: https://sovit79.github.io/iconnest/
- 隐私政策: https://gist.github.com/sovit79/3b83b223400a22b45cf51ac18502532e
- 发布页（免费安装包）: https://github.com/sovit79/iconnest/releases

## ⬇️ 下载与安装 (Windows 10/11 x64)

| 文件 | 大小 | 用途 |
|---|---|---|
| **[IconNest-Setup-1.2.1.exe](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest-Setup-1.2.1.exe)** | 15.7 MB | 常规安装 — 推荐 |
| [IconNest_1.2.1_x64.msix](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest_1.2.1_x64.msix) | 21.0 MB | 需要 MSIX 应用包时 |

1. 下载 exe 并运行。若出现 SmartScreen 警告，请点击 **更多信息 → 仍要运行**（签名证书尚新，出现警告属正常）
2. Next → Install。安装到 `%LOCALAPPDATA%\Programs\IconNest`，**无需管理员权限**
3. 启动后按 **Ctrl+Alt+I**，或右键托盘图标 → 立即整理

校验哈希 (PowerShell):
```powershell
Get-FileHash "$env:USERPROFILE\Downloads\IconNest-Setup-1.2.1.exe" -Algorithm SHA256
# 94cfc21baff5188140d83abb1c29b1b1445f7a2ad451ffb51e42b10bea8ceb61
```

## ☕ 赞助（Solana）

```
7ezFFRe8fvEPPFySXcgUZoh9sHWN7De7gDCEVceVgDGm
```

这一个地址同时接收 SOL、USDC、USDT（SPL 网络）。**通过非 SPL 网络转账无法追回**；给出不同地址的人都是骗子。最好的支持仍是在商店购买，其次是加密货币。

## 截图

<p align="center"><img src="shots/hero.png" alt="IconNest 主视觉" width="900"/></p>

| 分类后的桌面（游戏·程序·文档分列） | 主窗口（依据列 + ⌕web 徽标） |
|---|---|
| <img src="shots/store_01_desktop.png" alt="整理后的桌面" width="460"/> | <img src="shots/store_02_window.png" alt="主窗口" width="460"/> |
| **分屏分配对话框** | **33 种语言实时切换** |
| <img src="shots/store_03_assign.png" alt="屏幕分配" width="460"/> | <img src="shots/store_04_language.png" alt="语言选择" width="460"/> |

| | 普通整理工具 | IconNest |
|---|---|---|
| 判断图标"是什么" | ✕（只看名字/后缀） | ✓ PE 版本信息 + 卸载注册表 + 快捷方式目标 + 网页搜索 |
| 游戏 vs 启动器 | ✕ | ✓（Steam 客户端=程序，steam:// 条目=游戏） |
| 多显示器策略 | 简单网格 | 自动保持 / 集中到一屏 / **按类别分配屏幕** |
| 依据透明度 | 无 | 分类依据列（规则/缓存/网页 + 得分），`⌕web` 徽标 |
| 撤销 | 有限 | 全量快照 |
| 语言 | — | **33 种界面语言**，自动跟随系统语言，实时切换 |

```
扫描 → 分类(缓存) → [网页增强] → 屏幕/排列决策 → 应用 → (撤销)
```

## 商店与许可

提交资产见 [STORE.md](STORE.md)。代码采用专有许可（保留所有权利）— 源代码仅公开供查看与参考；未经事先书面许可，禁止复制、修改、再分发、转售或创作衍生作品。**IconNest 名称与 Microsoft Store 销售页与代码分离**。如果它在你的桌面上挣到了位置，去商店买一次就是最好的感谢。

相关项目: [GridTile](https://github.com/sovit79/gridtile) · [session-tracker](https://github.com/sovit79/session-tracker)
