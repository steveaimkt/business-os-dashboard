# 비즈니스 OS 대시보드

흩어진 봇, 스킬, 에이전트, 알림을 한곳에 모으고 지식베이스와 매출까지 이어서 보는 개인 대시보드 틀입니다. 자료만 넣으면 `index.html` 한 파일로 나옵니다.

![예시 화면: 봇 관리](docs/images/bot.png)

화면 속 숫자는 모두 지어낸 예시입니다.

## 메뉴

| 메뉴 | 맨 위 그림 | 답해 주는 질문 |
| --- | --- | --- |
| 오늘 | 봇 → 스킬 → 지식 → 자동화 → 매출 | 오늘 무엇을 하고 무엇을 정해야 하나 |
| 봇 관리 | 기기 → 주기, 보내는 곳 → 받는 곳 | 어느 기기가 언제 일하고, 어떤 알림이 겹치나 |
| 에이전트 관리 | 기기 → 최근 30일 사용 | 무엇을 쓰고 무엇을 정리하나 |
| 지식베이스 관리 | 들어오는 곳 → 저장소 → 읽는 곳 | 멈춘 곳이 있나 |
| 비즈니스 관리 | 자동화 → 사업 → 목표 → 이번 달 | 자동화가 없는 사업은 어디인가 |
| 세무 · 자산 관리 | 받을 돈 → 잔액 → 지출 → 세금 → 기간 | 얼마나 버틸 수 있나 |

## 시작하기

파이썬 3.9 이상만 있으면 됩니다. 따로 설치할 것은 없습니다.

```bash
git clone https://github.com/steveaimkt/business-os-dashboard.git
cd business-os-dashboard
python3 scripts/build.py          # 예시 자료로 먼저 보기
open dist/index.html              # 맥 기준. 다른 컴퓨터는 파일을 더블클릭
```

내 자료로 바꾸기:

```bash
python3 scripts/build.py --init   # data 폴더 만들기
# data/*.json 을 내 자료로 바꾼 뒤
python3 scripts/build.py
```

**클로드 코드를 쓴다면** 이 폴더에서 열고 「내 대시보드 만들어 줘」라고 하면 됩니다. 하나씩 물어보고 자료를 채워 줍니다.

맥에서 스킬, 에이전트, 예약 작업 이름을 자동으로 모으려면 `python3 scripts/collect.py --device laptop --dry` 로 먼저 수를 보고, `--dry` 를 빼고 실행하세요.

자료 형식은 [자료 넣는 법](docs/data-guide.md)에 있습니다.

## 내 자료 지키기

- `data/` 와 `dist/` 는 `.gitignore` 에 있어 깃허브에 올라가지 않습니다.
- `dist/index.html` 안에는 넣은 자료가 그대로 들어 있습니다. 이 파일을 보내면 자료도 함께 갑니다.
- 화면은 외부 서버에 아무것도 보내지 않습니다.
- 요청 버튼은 AI에게 붙여 넣을 문장만 복사합니다. 직접 지우거나 끄지 않습니다.

## 폴더

```
template/index.html   화면 (색은 맨 위 :root 에서)
data.example/         지어낸 예시 자료
data/                 내 자료 (올라가지 않음)
scripts/              build · check · collect
docs/data-guide.md    자료 형식
CLAUDE.md, .claude/   클로드 코드용 규칙, 스킬, 검사 에이전트
```

## 라이선스

MIT
