# 자료 넣는 법

자료는 `data/` 폴더의 JSON 파일 8개입니다. 모양은 `data.example/` 을 그대로 따르면 됩니다.

- 날짜는 `2027-01-31`, 달은 `2027-01` 모양입니다.
- 금액과 개수는 따옴표 없는 숫자입니다. 모르면 `null` 입니다.
- 목록이 비면 `[]` 로 둡니다.

| 파일 | 메뉴 | 넣는 것 |
| --- | --- | --- |
| `config.json` | 공통 | 이름 `title`, 이유 `purpose`, 기준 시각 `asOf`, 기기 `devices` (`id` · `name` · `role` · `color`) |
| `today.json` | 오늘 | 일정 `schedule`, 할 일 `todos`, 결정할 것 `decisions` |
| `jobs.json` | 봇 관리 · 업무 | 자동으로 도는 일. `cycle` 은 `always` · `daily` · `weekly` · `monthly` · `unknown`. 꺼 둔 일은 `off: true` |
| `alerts.json` | 봇 관리 · 알림 | 받는 곳 `destinations`, 알림 `alerts` (`from` 은 기기 id, `to` 는 받는 곳 id), 겹치는 묶음 `overlaps` |
| `agents.json` | 에이전트 관리 | 스킬 · 에이전트. `uses30` 은 최근 30일 사용 횟수, 모르면 `null`. 일하는 묶음은 `teams` (없어도 됨) |
| `knowledge.json` | 지식베이스 관리 | 저장소 `store`, 들어오는 곳 `sources` (`last` 는 마지막 날짜, `kind` 는 묶을 이름), 읽는 곳 `readers` |
| `business.json` | 비즈니스 관리 | 금액 단위 `unit`, 월별 목표와 실제 `months`, 사업 `lines` (`goal` 은 목표 한 줄, `next` 는 다음 할 일 목록) |
| `finance.json` | 세무 · 자산 관리 | 잔액 `balance`, 받을 돈 `receivables`, 고정 지출 `fixed`, 세금 일정 `taxes` |

## 일하는 팀 `agents.json` 의 `teams`

| 칸 | 뜻 |
| --- | --- |
| `name` · `device` | 팀 이름, 기기 id (꼭 필요) |
| `line` | 받치는 사업 이름. 비우면 「운영」으로 묶임 |
| `when` · `does` · `out` | 시작하는 때, 하는 일, 결과 |
| `members` | 일하는 순서대로 `name` · `kind` · `does` |
| `off` | 쉬는 팀이면 `true` |

## 서로 이어지는 이름

- `teams` 의 `line` 은 `business.json` 의 사업 이름과 똑같아야 합니다.
- `jobs`, `alerts`, `agents` 의 기기는 `config.json` 에 있는 `id` 여야 합니다.
- `business.json` 의 `lines[].jobs` 는 `jobs.json` 의 업무 이름과 똑같아야 합니다. 이 연결로 「매출을 받치는 자동화」 수를 셉니다. 꺼 둔 일은 세지 않습니다.
- 받을 돈의 `state` 가 `입금 확인` 이면 받을 돈 합계에서 빠집니다.
- 세금의 `state` 가 `신고 완료` 이면 「다음 세금」에서 빠집니다.
- 하루 시간표는 `when` 에 적힌 `07:00` 모양의 시각을 읽습니다. 「다음 실행」은 `daily` 와 `weekly` 만 보고, 매주는 `월 08:00` 처럼 요일을 함께 적습니다.

틀린 곳은 `python3 scripts/check.py` 가 파일과 줄을 알려 줍니다. 비밀값 검사는 흔한 모양만 찾으므로, 통과해도 직접 한 번 더 보세요.
