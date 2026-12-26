<p align="center"><img src="docs/images/banner.png" alt="IconNest — 散らばったデスクトップアイコンを検索・分類エンジンでモニター別のグリッドに整理" width="100%"/></p>

<h1 align="center">IconNest — デスクトップアイコン分類・整理アプリ</h1>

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

IconNest は Windows デスクトップの**実際の ListView を読み取り**、すべてのアイコンをスキャンしてゲーム／プログラム／ドキュメント／メディア／圧縮／フォルダに自動分類し、モニターごとにきれいなクラスターへ配置する。ファイルは移動せず、アイコン座標だけ動く。Undo は常に可能。

> **💜 応援は $0.99 で** — インストーラーはこのリポジトリの [Releases](https://github.com/sovit79/iconnest/releases) から**誰でも無料**でダウンロードできます。気に入っていただけたら [Microsoft Store での $0.99 購入](https://apps.microsoft.com/detail/9NXLTNRFBF19)で応援してもらえると嬉しいです。無料版・有料版の機能は 100% 同一で、購入は開発とアップデートの原資になります。

- Microsoft Store: https://apps.microsoft.com/detail/9NXLTNRFBF19 *(承認後公開)*
- ホームページ: https://sovit79.github.io/iconnest/
- プライバシーポリシー: https://gist.github.com/sovit79/3b83b223400a22b45cf51ac18502532e
- リリース（無料インストーラー）: https://github.com/sovit79/iconnest/releases

## ⬇️ ダウンロード・インストール (Windows 10/11 x64)

| ファイル | サイズ | 用途 |
|---|---|---|
| **[IconNest-Setup-1.2.1.exe](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest-Setup-1.2.1.exe)** | 15.7 MB | 通常のインストール — 推奨 |
| [IconNest_1.2.1_x64.msix](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest_1.2.1_x64.msix) | 21.0 MB | MSIX パッケージが必要な場合 |

1. exe をダウンロードして実行。SmartScreen の警告が出たら **詳細情報 → 実行**（署名証明書がまだ新しいため警告が出ます）
2. Next → Install。`%LOCALAPPDATA%\Programs\IconNest` にインストールされ、**管理者権限は不要**
3. 起動して **Ctrl+Alt+I**、またはトレイアイコンを右クリック → 今すぐ整理

チェックサム確認 (PowerShell):
```powershell
Get-FileHash "$env:USERPROFILE\Downloads\IconNest-Setup-1.2.1.exe" -Algorithm SHA256
# 94cfc21baff5188140d83abb1c29b1b1445f7a2ad451ffb51e42b10bea8ceb61
```

## ☕ サポート (Solana)

```
7ezFFRe8fvEPPFySXcgUZoh9sHWN7De7gDCEVceVgDGm
```

この1アドレスでSOL・USDC・USDT（SPLネットワーク）を受け取ります。**SPL以外のネットワークで送金すると回収不能**です。このアドレスと異なるアドレスを案内する者はすべて詐欺です。最高の応援はStoreでの購入、その次が暗号資産です。

## スクリーンショット

<p align="center"><img src="shots/hero.png" alt="IconNest ヒーロー" width="900"/></p>

| 分類済みデスクトップ（ゲーム・アプリ・ドキュメント列） | メインウィンドウ（根拠列 + ⌕web バッジ） |
|---|---|
| <img src="shots/store_01_desktop.png" alt="整理されたデスクトップ" width="460"/> | <img src="shots/store_02_window.png" alt="メインウィンドウ" width="460"/> |
| **モニター割り当てダイアログ** | **33言語のライブ切替** |
| <img src="shots/store_03_assign.png" alt="画面割り当て" width="460"/> | <img src="shots/store_04_language.png" alt="言語選択" width="460"/> |

## 普通の整頓ツールとの違い

| | 整頓ツール | IconNest |
|---|---|---|
| アイコンの「正体」判定 | ✕（名前・拡張子のみ） | ✓ PEバージョン情報 + インストールレジストリ + リンク先 + Web検索 |
| ゲーム vs ランチャー | ✕ | ✓（Steamクライアント=プログラム、steam://タイトル=ゲーム） |
| マルチモニター戦略 | 単純グリッド | 自動維持 / 1画面に集結 / **カテゴリ別モニター割り当て** |
| 根拠の透明性 | なし | 分類根拠列（ルール/キャッシュ/Web + スコア）、`⌕web` バッジ |
| Undo | 限定 | フルスナップショット方式 |
| 言語 | — | **33言語UI**、OS言語自動検出、ライブ切替 |

```
スキャン → 分類(キャッシュ) → [Web補強] → 画面/配置決定 → 適用 → (Undo)
```

## ストアとライセンス

提出資産は [STORE.md](STORE.md)。コードは独占ライセンス（All rights reserved）— ソースは閲覧・参照用としてのみ公開しています。コピー・改変・再配布・再販売・派生作品の作成には事前の書面による許可が必要です。**IconNest という名前と Microsoft Store の販売リストはコードとは別**です。デスクトップで役立ったなら Store で一度購入することが最高の応援です。

関連: [GridTile](https://github.com/sovit79/gridtile) · [session-tracker](https://github.com/sovit79/session-tracker)
