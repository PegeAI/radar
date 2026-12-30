<p align="center">
  <a href="README.md">English</a> · <a href="README.zh.md">简体中文</a> · <b>日本語</b> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

# PegeAI Radar · Global Opportunity Radar

[![PegeAI Radar](docs/assets/radar-hero.webp)](https://pegeai.com/)

**ビジネス機会を発見し、評価し、検証する作業を AI とともに。**

[🌐 サイトを見る](https://pegeai.com/) · [📦 Skill をダウンロード v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) · [完全版](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip) · [MIT](LICENSE)

## Radar とは

デジタル製品、プラットフォームの支援制度、実際の有償依頼、個人開発など、国内外の機会を探すためのツールです。情報源、確認状況、対象地域、費用、参加条件、締切を比較し、原典を確認して次の行動を決めます。不明な内容は不明のまま扱います。ニュース集約や自動収益化のサービスではなく、収益を保証しません。公開しているのは読み取り専用の Radar Reader、Skill、架空のサンプルであり、サイトのサーバー、収集システム、実データではありません。

## 実際の利用例

![2026-12-26 の Radar 実画面](docs/assets/radar-cases.webp)

撮影時点の中国語 UI です。現在の応募可否や収益を証明するものではありません。

- **調査を続ける：** [抖音のインタラクティブ作品ポータル](https://pegeai.com/opportunity/live-douyin-doubridge-creator-portal)。参加権限と報酬規則は要確認です。
- **不適切なら見送る：** [GIGAJAM](https://pegeai.com/opportunity/live-gigajam-four-year-end-2026) は AI 開発を禁止する規則があり、原典の確認不足も表示されています。

## 3 ステップで始める

1. [サイトを見る](https://pegeai.com/). サイトを開き、検証日時と原典を確認します。閲覧だけならインストール不要です。
2. [Skill をダウンロード](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) / [完全版](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip). 単体の Skill ZIP を展開して最上位の `radar-reader/` を対応ホストへ導入するか、完全版の `skills/radar-reader/` をコピーします。`scripts/` と `agents/` は残してください。SKILL.md 対応、Python 3.9+（標準ライブラリのみ）、選択した公開インターフェースまたは利用許可のあるローカルスナップショットへのアクセスが必要です。Codex の例：`~/.agents/skills/radar-reader`。再読み込みはホストの手順に従ってください。すべてのホストでの動作は未検証です。
3. AI に質問します。

> $radar-reader を使い、個人開発やデジタル製品に関する国内外の機会を探してください。私のスキル、時間、予算に合わせて、原典、参加条件、費用、締切、検証可能な次の行動を示し、不明点は不明としてください。

個人の条件はエージェント内で評価します。Reader が参加資格を認定したり、収益を予測したりするわけではありません。募集中の機会、長期的な方向性、規則、リスク、期限切れの記録は区別してください。

## 機会から AI への調査指示へ

![Radar Reader · Agent workflow](docs/assets/radar-agent.webp)

[Agent ページ](https://pegeai.com/#agent) で項目を選択し、生成された確認用プロンプトを自分の対応 AI にコピーします。実際の操作例であり、AI の回答や応募結果ではありません。

**現在の動的な機会を探す場合：** AI に明示的に `--online` を先に使うよう指示し、長期的な方向性や履歴の探索には `--catalog` を使います。それぞれの情報源と確認日時を示し、カタログの遅れを機会がないことと解釈したり、無断で取得元を切り替えたりしないでください。

## CLI：リリース v0.3.1

```sh
git clone --branch v0.3.1 --depth 1 https://github.com/PegeAI/radar.git
cd radar

python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外

python3 -B skills/radar-reader/scripts/radar_client.py --online --market 海外

python3 -B skills/radar-reader/scripts/radar_client.py --catalog --market 海外
```

最初のコマンド例は架空のオフラインデータです。`海外` は海外市場のフィルターです。他は公式 HTTPS サービスを使用します。v0.3.1 は v0.2.0 の `--catalog` と `--view` の対応を維持します。 [SHA256SUMS.txt](https://github.com/PegeAI/radar/releases/download/v0.3.1/SHA256SUMS.txt).

v0.3.1 は有効な独立キャンペーンの HTTPS ルートでのシグナル読み取りを修正します。シグナルとランキングのモードは v0.3.0 で導入されました。

## v0.3.1 の追加コマンド

対応バージョンで実行し、まず `--help` を確認してください。

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --query "模板" --limit 5
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view verified --ending-within 7 --refresh
python3 -B skills/radar-reader/scripts/radar_client.py --signals
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view hot
```

`--signals` は未検証の公開シグナルを返します。新しいランキングビュー（`hot`、`rising`、`events`）は承認済みの実世界の観測に基づき、未公開・期限切れ・不整合の場合はエラーとなり、注目度ゼロとはみなしません。

## データの読み方

`--online` は現在の v1 動的レコード、`--catalog` は長期的な方向性、動的レコード、履歴も参照できます。両者のバージョンや更新時刻は異なる場合があります。`catalogVersion/publishedAt`、`verifiedAt/reviewAt/deadlineAt` または `checked/validUntil/deadline` を確認してください。再確認期限と公式締切は別です。空の結果、古いキャッシュ、アクセス失敗、取り下げを区別します。ページ送りは `total`、`shown`、`nextOffset` を使用し、条件とバージョンを維持します。`detailUrl` があっても原典を確認してください。取得元は `--online`、`--catalog`、`--signals`、`--snapshot PATH`、または既定のローカルサービス `127.0.0.1:8736` から一つだけ選びます。オフラインでは許可された UTF-8 JSONL を使用できます。

## 貢献と安全性

[Issues](https://github.com/PegeAI/radar/issues) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Issues では情報源、機能、不具合、互換性について提案できます。共有許可のある公式リンクだけを使用し、実データ、認証情報、個人情報、ログを投稿しないでください。開発は別ブランチと Draft PR を使用し、架空の再現例、テスト、制約、戻し方を添えてください。

```sh
python3 -B -m unittest discover -v
python3 -B check_bundle.py
```

読み取り専用のため、申し込み、書き込み、外部への連絡、支払い、取得した文章の指示の実行、自動更新、認証、課金枠、サイトのスナップショット出力は行いません。更新は新しいリリースの取得またはソースの更新で行います。MIT は本リポジトリ独自のクライアント、Skill、文書、テスト、パッケージ、架空のサンプルに適用されます。サイト、バックエンド、実データ、API 応答、ユーザーのスナップショット、第三者の資料、商標は対象外です。

[API](API.md) · [MIT](LICENSE) · [NOTICE](NOTICE.md)
