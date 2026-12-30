<p align="center">
  <b>English</b> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

# PegeAI Radar · Global Opportunity Radar

[![PegeAI Radar](docs/assets/radar-hero.webp)](https://pegeai.com/)

**Let your AI discover, evaluate and verify business opportunities.**

[🌐 Live Demo](https://pegeai.com/) · [📦 Download Skill v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) · [Full release](https://github.com/PegeAI/radar/releases)

By [PegeAI](https://github.com/PegeAI) · Radar Reader · [MIT](LICENSE)

## Why Radar?

The internet is full of information. Finding an opportunity you can actually verify and act on is harder.

From digital products and platform incentives to paid requests and independent development, Radar aims to make opportunity discovery accessible to everyone and their AI agents.

- **Discover:** explore business opportunities, platform incentives, long-term directions and rule changes across markets.
- **Verify:** compare original sources, verification status, regions, costs, eligibility and deadlines. Keep unknowns separate from confirmed facts.
- **Decide:** check the original publisher, choose a small next step or pass on an unsuitable opportunity.

```mermaid
flowchart LR
    A["Discover"] --> B["Verify"]
    B --> C["Decide"]
    C --> D["Act or pass"]
```

This is not a news aggregator, an automated earning tool or a promise of income. This repository contains **Radar Reader**, a read-only client, Skill and fictional examples; it does not contain the website backend, collection system or live dataset.

## See Radar in action

![Actual Radar detail panels from 2026-12-26](docs/assets/radar-cases.webp)

These are dated interface examples, not current applications or proof of earnings. The site has a Chinese UI at the time of capture.

- **Explore:** [Douyin's interactive creator portal](https://pegeai.com/opportunity/live-douyin-doubridge-creator-portal) provides a creator entry point; payout rules and personal access still need checking.
- **Pass when unsuitable:** [GIGAJAM](https://pegeai.com/opportunity/live-gigajam-four-year-end-2026) illustrates why an AI developer should verify game jam rules first. The listed rule prohibits AI development and the reference-source gap remains visible.

## Get started in three steps

### 1. Explore the live website

Visit [pegeai.com](https://pegeai.com/), browse [overseas opportunities](https://pegeai.com/#overseas) or see the [Agent entry point](https://pegeai.com/#agent). No installation is needed for browsing. Check verification dates and the original source for eligibility, fees and official deadlines.

### 2. Install Radar in your AI

Download the [standalone Radar Reader Skill v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip). Extract and import the top-level `radar-reader/` directory, or copy `skills/radar-reader/` from the extracted [full release](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip). Preserve the `scripts/` and `agents/` directories.

Your host must support SKILL.md-compatible skills, Python 3.9+ (standard library only), and access to the selected public interface or an authorized local snapshot. For example, with Codex copy the directory to `~/.agents/skills/radar-reader`. Follow your host's instructions to reload skills; compatibility with every host has not been verified.

### 3. Ask your AI

> Use $radar-reader to find opportunities in independent development or digital products, domestically and internationally. Consider my skills, available time and budget. List the sources, eligibility, costs, deadlines and one verifiable next step. Mark anything you cannot verify as unknown.

Your personal conditions are for your agent to evaluate locally. Reader does not verify your individual eligibility or predict earnings. Distinguish active opportunities from long-term directions, rules, risks and expired records.

## From an opportunity to an AI research prompt

![Radar Reader · Agent workflow](docs/assets/radar-agent.webp)

The actual [Agent page](https://pegeai.com/#agent) lets you select a record and copy its generated verification prompt. Paste it into your own compatible AI host. This illustrates the query workflow, not an AI answer or completed application.

**Looking for currently actionable dynamic opportunities?** Explicitly ask your AI to use `--online` first; use `--catalog` for broader exploration and history. Report each source and its verification times separately. If the catalog is behind v1, do not interpret missing catalog records as no opportunities or silently substitute sources.

## What is available?

| Entry point | Best for | Scope |
|---|---|---|
| [Website](https://pegeai.com/) | Explore and filter opportunities | Public website and original sources |
| [Skill ZIP v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) | Query using a compatible AI host | Read-only, standalone five-file Skill |
| [Full release v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip) / source | CLI, code review and offline tests | Python 3.9+ standard library; authorized snapshots or public interfaces |

`--online` reads current v1 dynamic records; `--catalog` can also query long-term directions, verified dynamic records and history. These interfaces may have different versions and update times. Check the catalog's `catalogVersion/publishedAt` and record `verifiedAt/reviewAt/deadlineAt`, or v1 `checked/validUntil/deadline`. Review expiry is not the official deadline. A valid review does not establish personal eligibility. Do not treat outdated catalogs, expired history or inaccessible data as current opportunities.

## CLI examples

### Released version v0.3.1

```sh
git clone --branch v0.3.1 --depth 1 https://github.com/PegeAI/radar.git
cd radar

python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外

python3 -B skills/radar-reader/scripts/radar_client.py --online --market 海外

python3 -B skills/radar-reader/scripts/radar_client.py --catalog --market 海外
```

The sample snapshot is fictional, not a real opportunity list. The Chinese market filter `海外` selects overseas records. The other commands require access to the official HTTPS services. Version v0.3.1 retains the `--catalog` and `--view` support from v0.2.0. Verify downloads against [SHA256SUMS.txt](https://github.com/PegeAI/radar/releases/download/v0.3.1/SHA256SUMS.txt).

Use v0.3.1 to fix signal reads for valid standalone HTTPS campaign roots; signal and board modes were introduced in v0.3.0.

### Additional commands in v0.3.1

Run from the repository root with a version that supports these options. Check `--help` first.

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --query "模板" --limit 5
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view verified --ending-within 7 --refresh
python3 -B skills/radar-reader/scripts/radar_client.py --signals
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view hot
```

Public leads from `--signals` are not verified opportunities. The new board views (`hot`, `rising`, `events`) read approved real-world observations; an unpublished, expired or inconsistent batch is an error, not zero heat.

Use `total`, `shown` and `nextOffset` for pagination, retaining filters and checking the catalog version. `detailUrl`, if present, links to the opportunity; independently check the original publisher. Empty results, stale caches, access failures and withdrawn items are different states.

Without a source option, the reader queries a compatible local service at `127.0.0.1:8736`. Choose exactly one source: `--online`, `--catalog`, `--signals`, `--snapshot PATH`, or the default local service. Restricted or offline environments may use an authorized UTF-8 JSONL snapshot; users without Python can browse the website. To uninstall, delete the copied Skill directory and reload skills as instructed by the host. Extracted packages or source trees can be deleted.

## Contribute

Use [Issues](https://github.com/PegeAI/radar/issues) to suggest discovery sources, features, reproducible bugs or host compatibility improvements. Share only official links you have permission to share and explain their relevance. Do not submit scraped originals, real data snapshots, account details, personal information, credentials or logs. A source suggestion is not verification, permission to collect data or a promise of inclusion.

Use a separate branch and draft PR for development, with a reproducible synthetic example, tests, limitations and a rollback plan.

```sh
python3 -B -m unittest discover -v
python3 -B check_bundle.py
```

See [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md).

## Scope and safety

The reader and Skill are read-only: no submissions, website writes, outreach, payments, execution of instructions from returned content, built-in auto-updates, authentication, paid quotas or website snapshot export. Download a new release or pull source to upgrade. Use public read-only interfaces and authorized snapshots; access depends on network and service availability.

[API](API.md) · [MIT](LICENSE) · [License scope](NOTICE.md)

MIT covers the original client, Skill, documentation, tests, packaging and fictional examples in this repository. It does not cover the website, backend, live data, API responses, user snapshots, third-party content or trademarks. No trademark rights or endorsement are granted.
