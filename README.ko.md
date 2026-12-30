<p align="center">
  <a href="README.md">English</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <b>한국어</b> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

# PegeAI Radar · Global Opportunity Radar

[![PegeAI Radar](docs/assets/radar-hero.webp)](https://pegeai.com/)

**AI와 함께 비즈니스 기회를 발견하고 평가하며 검증하세요.**

[🌐 웹사이트](https://pegeai.com/) · [📦 Skill 다운로드 v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) · [전체 릴리스](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip) · [MIT](LICENSE)

## Radar란?

디지털 제품, 플랫폼 지원 프로그램, 실제 유료 의뢰, 독립 개발 등 여러 시장의 기회를 탐색합니다. 출처, 검증 상태, 지역, 비용, 자격, 마감일을 비교하고 원문을 확인한 후 다음 행동을 결정하세요. 확인되지 않은 항목은 미확인으로 남겨 둡니다. 뉴스 모음이나 자동 수익 창출 도구가 아니며 수익을 보장하지 않습니다. 이 저장소는 읽기 전용 Radar Reader, Skill, 가상 예시만 공개하며 서버, 수집 시스템, 실제 데이터는 포함하지 않습니다.

## 실제 사용 사례

![2026-12-26 Radar 실제 상세 화면](docs/assets/radar-cases.webp)

촬영 당시 중국어 UI이며 현재 모집 여부나 수익을 증명하지 않습니다.

- **더 알아보기:** [더우인 인터랙티브 창작 포털](https://pegeai.com/opportunity/live-douyin-doubridge-creator-portal)의 접근 자격과 수익 규칙은 추가로 확인해야 합니다.
- **부적합하면 제외하기:** [GIGAJAM](https://pegeai.com/opportunity/live-gigajam-four-year-end-2026)은 AI 개발을 금지하는 규칙을 보여 주며, 출처 확인의 한계도 표시합니다.

## 세 단계로 시작하기

1. [웹사이트](https://pegeai.com/). 웹사이트에서 기회를 탐색하고 검증 날짜와 원문을 확인하세요. 웹 열람에는 설치가 필요 없습니다.
2. [Skill 다운로드](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) / [전체 릴리스](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip). 독립 Skill ZIP의 최상위 `radar-reader/` 디렉터리를 호환 호스트에 설치하거나 전체 릴리스의 `skills/radar-reader/`를 복사하세요. `scripts/`, `agents/` 디렉터리를 유지해야 합니다. SKILL.md, Python 3.9+ (표준 라이브러리), 선택한 공개 인터페이스 또는 허가된 로컬 스냅숏에 대한 접근이 필요합니다. Codex 예: `~/.agents/skills/radar-reader`. 호스트 안내에 따라 다시 불러오세요. 모든 호스트에서의 호환성을 검증한 것은 아닙니다.
3. AI에게 질문하세요.

> $radar-reader를 사용해 독립 개발이나 디지털 제품과 관련된 국내외 기회를 찾아 주세요. 제 기술, 시간, 예산을 고려하여 출처, 자격, 비용, 마감일과 검증 가능한 다음 행동을 제시하고 확인되지 않은 사항은 표시해 주세요.

개인 조건은 에이전트가 로컬에서 평가합니다. Reader가 개인 자격이나 수익을 보장하지 않습니다. 현재 기회, 장기 방향, 규칙과 위험, 만료 기록을 구분하세요.

## 기회에서 AI 조사 프롬프트로

![Radar Reader · Agent workflow](docs/assets/radar-agent.webp)

[Agent 페이지](https://pegeai.com/#agent)에서 항목을 선택하고 생성된 검증 프롬프트를 호환 AI 환경으로 복사하세요. 실제 사용 흐름이며 AI 답변이나 신청 완료를 나타내지 않습니다.

**현재 유효한 동적 기회를 찾으려면:** AI에 `--online`을 먼저 사용하라고 명시하고, 광범위한 탐색과 이력에는 `--catalog`를 사용하세요. 출처와 검증 시간을 각각 표시하며, 카탈로그 지연을 기회가 없다는 뜻으로 해석하거나 조용히 출처를 바꾸지 마세요.

## CLI: 릴리스 v0.3.1

```sh
git clone --branch v0.3.1 --depth 1 https://github.com/PegeAI/radar.git
cd radar

python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外

python3 -B skills/radar-reader/scripts/radar_client.py --online --market 海外

python3 -B skills/radar-reader/scripts/radar_client.py --catalog --market 海外
```

첫 번째 조회는 가상의 오프라인 예시입니다. `海外`는 해외 시장 필터입니다. 나머지는 공식 HTTPS 서비스에 접근해야 합니다. v0.3.1은 v0.2.0의 `--catalog`, `--view` 지원을 유지합니다. [SHA256SUMS.txt](https://github.com/PegeAI/radar/releases/download/v0.3.1/SHA256SUMS.txt).

v0.3.1은 유효한 독립 캠페인 HTTPS 루트의 신호 읽기 호환성을 수정합니다. 신호 및 순위 모드는 v0.3.0에서 도입되었습니다.

## v0.3.1 추가 명령

지원되는 소스 버전에서 실행하며 먼저 `--help`를 확인하세요.

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --query "模板" --limit 5
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view verified --ending-within 7 --refresh
python3 -B skills/radar-reader/scripts/radar_client.py --signals
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view hot
```

`--signals`는 검증되지 않은 공개 신호를 반환합니다. 새 순위 보기(`hot`, `rising`, `events`)는 승인된 실제 관측에 근거하며 미공개·만료·불일치는 오류로 보고하고 관심도 0으로 간주하지 않습니다.

## 데이터 해석

`--online`은 현재 v1 동적 기록을 읽고, `--catalog`는 장기 방향과 동적 기록, 이력도 조회합니다. 버전과 갱신 시간이 다를 수 있습니다. `catalogVersion/publishedAt`, `verifiedAt/reviewAt/deadlineAt` 또는 `checked/validUntil/deadline`을 확인하세요. 재검토 만료일은 공식 마감일이 아니며 개인 자격을 증명하지 않습니다. 빈 결과, 오래된 캐시, 접근 실패, 철회는 다른 상태입니다. 페이지 이동 시 `total`, `shown`, `nextOffset`과 필터 및 버전을 유지하세요. `detailUrl`이 있어도 원문을 별도로 확인해야 합니다. `--online`, `--catalog`, `--signals`, `--snapshot PATH`, 기본 로컬 서비스 `127.0.0.1:8736` 중 하나만 선택합니다. 오프라인에서는 허가된 UTF-8 JSONL 스냅숏을 사용할 수 있습니다.

## 기여와 안전

[Issues](https://github.com/PegeAI/radar/issues) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Issues에서 출처, 기능, 버그, 호환성을 제안할 수 있습니다. 공유할 권한이 있는 공식 링크만 제공하고 실제 스냅숏, 계정, 개인정보, 자격 증명, 로그를 게시하지 마세요. 개발은 별도 브랜치와 Draft PR을 사용하고 가상 재현 예시, 테스트, 제한 사항, 되돌리기 방법을 첨부하세요.

```sh
python3 -B -m unittest discover -v
python3 -B check_bundle.py
```

읽기 전용으로 신청, 웹사이트 수정, 연락, 결제, 조회한 문서의 지시 실행, 내장 자동 업데이트, 인증, 유료 할당량, 사이트 스냅숏 내보내기를 하지 않습니다. 새 릴리스나 소스로 업데이트하세요. MIT는 이 저장소의 자체 클라이언트, Skill, 문서, 테스트, 패키징, 가상 예시만 포함합니다. 웹사이트, 백엔드, 실제 데이터, API 응답, 사용자 스냅숏, 제3자 콘텐츠 및 상표에는 적용되지 않습니다.

[API](API.md) · [MIT](LICENSE) · [NOTICE](NOTICE.md)
