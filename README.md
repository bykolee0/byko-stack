```
██████╗ ██╗   ██╗██╗  ██╗ ██████╗     ███████╗████████╗ █████╗  ██████╗██╗  ██╗
██╔══██╗╚██╗ ██╔╝██║ ██╔╝██╔═══██╗    ██╔════╝╚══██╔══╝██╔══██╗██╔════╝██║ ██╔╝
██████╔╝ ╚████╔╝ █████╔╝ ██║   ██║    ███████╗   ██║   ███████║██║     █████╔╝ 
██╔══██╗  ╚██╔╝  ██╔═██╗ ██║   ██║    ╚════██║   ██║   ██╔══██║██║     ██╔═██╗ 
██████╔╝   ██║   ██║  ██╗╚██████╔╝    ███████║   ██║   ██║  ██║╚██████╗██║  ██╗
╚═════╝    ╚═╝   ╚═╝  ╚═╝ ╚═════╝     ╚══════╝   ╚═╝   ╚═╝  ╚═╝ ╚══════╝╚═╝  ╚═╝
 :: byko-plugins ::                                          (Claude Code/Codex)
```

> 별도의 프레임워크 없이, 스킬과 서브에이전트만으로 동작하는 미니멀리즘 하네스.

> English version: [README.en.md](./README.en.md)

## 구조

```
byko-plugins/
├── .agents/plugins/marketplace.json   # Codex 마켓플레이스 (플러그인 목록)
├── .claude-plugin/marketplace.json    # Claude Code 마켓플레이스 (플러그인 목록)
├── plugins/
│   ├── byko-stack/        # Claude Code용 작업 루프: 목표 → 조사 → 설계 → 구현 → 검증 (skills + agents)
│   ├── byko-stack-codex/  # Codex용 목표 중심 플레이북·재사용 스킬
│   ├── byko-goal/         # 장기 목표를 새 세션 반복으로 자율 완수하는 Claude Code 워크플로우
│   ├── byko-goal-codex/   # native goal + subagent 기반 Codex 포팅
│   └── byko-harness/      # 리포 하네스 구축·유지 (Claude Code·Codex 공용)
└── README.md
```

각 플러그인 내부 구조 (해당하는 것만):

```
plugins/<플러그인>/
├── .claude-plugin/plugin.json   # Claude Code 매니페스트 (Codex용은 .codex-plugin/plugin.json)
├── skills/                       # 스킬 (각 <스킬>/SKILL.md)
├── agents/                       # 서브에이전트 정의
├── shared/                       # 스킬 간 공유 규약·템플릿
└── scripts/                      # 스킬이 호출하는 도구
```

## 설치 방법

### Claude Code

#### 1. 마켓플레이스 등록

Claude Code 세션에서 아래 커맨드로 이 저장소를 마켓플레이스로 등록한다.

```
/plugin marketplace add bykolee0/byko-stack
```

로컬에 클론한 경우 경로로 바로 등록할 수도 있다.

```
/plugin marketplace add /path/to/byko-plugins
```

#### 2. 플러그인 설치

등록한 마켓플레이스에서 원하는 플러그인을 설치한다.

```
/plugin install byko-stack@byko-plugins
```

리포 하네스 빌더는 `/plugin install byko-harness@byko-plugins`로 따로 설치한다. 설치 후 `/plugin` 커맨드로 활성 상태를 확인할 수 있다.

#### 3. 업데이트

원본 저장소에 변경이 있으면 마켓플레이스를 갱신한다.

```
/plugin marketplace update byko-plugins
```

### Codex

이 저장소는 Codex 플러그인 매니페스트도 함께 제공한다.

- 마켓플레이스 메타데이터: `.agents/plugins/marketplace.json`
- 하네스 플러그인 매니페스트: `plugins/byko-harness/.codex-plugin/plugin.json` (Claude Code와 같은 플러그인을 함께 쓴다)
- Codex 전용 포팅 매니페스트: `plugins/byko-stack-codex/.codex-plugin/plugin.json`
- 장기 goal 포팅 매니페스트: `plugins/byko-goal-codex/.codex-plugin/plugin.json`
- 하네스 스킬 디렉토리: `plugins/byko-harness/skills/`
- Codex 전용 스킬 디렉토리: `plugins/byko-stack-codex/skills/`
- Codex goal 스킬 디렉토리: `plugins/byko-goal-codex/skills/`

로컬에서 사용할 때는 Codex가 이 저장소의 `.agents/plugins/marketplace.json`을 읽을 수 있는 위치에 두거나, Codex 환경의 플러그인 마켓플레이스 설정에서 이 저장소를 로컬 마켓플레이스로 등록한다.

예전에 Codex에서 byko-stack을 켜 두었다면, 마켓플레이스를 갱신한 뒤 옛 플러그인을 지우고 byko-harness를 설치한다. 지우지 않으면 캐시에 남은 옛 `agent-harness-builder`가 새 스킬과 함께 로드된다. 목록에 byko-stack이 보이지 않아도 제거 명령은 동작한다.

```
codex plugin remove byko-stack@byko-plugins
codex plugin add byko-harness@byko-plugins
```

## 플러그인 목록

### byko-stack

**0.6.0 — 요청 하나를 목표부터 검증까지 잇고, 문제가 드러나면 원인 단계로 되돌아가는 Claude Code 작업 루프.** 기능 개발·수정·리팩터·리뷰 지적 반영, 제보·알람의 원인·영향 판단, 그런 작업의 재개가 들어오면 `work` 스킬이 요청 전체를 맡는다. 답이나 방법을 모르는 채 몇 시간을 들이는 연구는 `research`가 맡는다. 설명만 원하는 질문과 일반 대화에는 끼어들지 않는다.

```
요청 ─▶ work ─▶ 목표 복원 → 연결 조사 → 설계·검증 기준 → 구현 → 검증 → 인계·보고
                   ▲                                                       │
                   └───── 실패 원인에 따라 그 단계의 항목을 다시 연다 ─────┘
```

- **경로.** 요청이 원하는 결과로 진단(사건·원인·영향), 변경(기능·수정), 구성(비교·계획만 같은 그 밖의 작업) 가운데 하나를 고르고 그 경로의 항목을 작업 기록에 옮긴다. 생략한 항목은 지우지 않고 사유를 남긴다.
- **순서를 지키는 곳은 셋이다.** 현행(as-is)을 보기 전에 방법을 정하지 않는다. 검증 기준은 구현 전에 쓴다. 최종 대상 commit에 독립 판정이 없으면 완료하지 않는다.
- **무게는 조사로 정한다.** 기본은 '보통'이고, '가벼움'은 조사로 근거를 얻어야 줄어든다. 금액·권한·데이터·정책처럼 민감한 축은 사람에게 넘기지 않고 맞는 검토 관점과 보존 기준을 더한다.
- **사람에게 가져가는 것.** 두 가지를 결정할 수 있는 형태로 가져간다. 하나는 조사해도 근거(요청·합의, 정책·계약, 기존 구현)가 답을 정하지 못하는데 고르는 쪽에 따라 결과가 크게 갈리는 선택이다(정책·의도의 충돌이나 공백, 중대한 설계 결정, 우열이 갈리지 않는 맞바꿈). 다른 하나는 요청에 없는 기존 공개 계약·저장 데이터·밖에서 보이는 동작의 변경과 구조의 큰 변경, 허락 없는 비가역·공유·운영 환경 행동이다. 그 밖의 설계 갈림은 근거로 정하고, 사용자 영향이 있거나 요청과 달라진 것은 '정한 것'으로 이유와 함께 보고한다. 단계별 승인 대기는 없다.

**작업 기록** — 대상 리포의 `.byko/work/<날짜-이름>/`. `.byko/.gitignore`(`*` 한 줄)로 git에서 빠지므로 PR에 섞이지 않는다.

| 파일 | 담는 것 | 쓰는 이·읽는 이 |
| --- | --- | --- |
| `brief.md` | 일의 정의: 요청 원문 위치, 육하원칙 대목표, 범위·하지 말 것, 리포 맥락 출처, 판단과 연결, 구현 전 검증 기준. 작성자의 결론은 넣지 않는다 | 메인이 쓴다. 모든 작업자가 먼저 읽고, 첫 검토자는 이것만 읽는다 |
| `record.md` | 진행: 경로·무게·구성, 열린 항목, 진행 중 위임, 결정과 바뀐 것, 검토 결과와 처분 | 메인만 쓴다. 압축이나 새 세션 뒤 여기서 이어간다 |
| `answer.md` (연구일 때만) | 지금 결론, 받치는 주장과 근거, 반대 근거, 모르는 것 | 메인만 쓴다. 끝내기 전 결론을 반증하는 검토자가 읽는다 |
| 조사·후보·검토 결과 파일 | 서브에이전트 각자의 결과 | 그 서브에이전트가 쓴다 |

**스킬**

| 스킬 | 역할 |
| --- | --- |
| `work` | 진입 스킬. 요청 전체를 맡고, 작업 기록의 열린 항목으로 다음 행동을 고른다. `/byko-stack:work`로 직접 부를 수도 있다. |
| `research` | 답이나 방법을 모르는 문제를 몇 시간에 걸쳐 파고든다. 시작할 때부터 서로 다른 접근을 서브에이전트에 갈라 맡겨 직접 만들고 재게 하고, 잰 결과로 견줘 나은 것에서 잇는다. 남은 질문은 기록에 적어 두고 답을 볼 때마다 고치며, 끝내기 전에 독립 검토로 결론을 깨 본다. 사용자가 부르거나 몇 시간짜리 연구를 맡길 때 켜진다. 짧게 끝날 조사에는 시간만 더 들어 쓰지 않는다. |
| `design` | 방법 선택과 구현 전 검증 기준. 실제로 다른 접근이 둘 이상이면 후보를 비교한다. "설계·계획만" 요청에 단독으로도 쓴다. |
| `review` | 다관점 독립 검토 구성, 브랜치·PR 단독 리뷰, PR에 달린 외부 지적(리뷰 봇·CI) 판정. |
| `review-run` | 다음 단계를 막는 독립 검토 하나를 reviewer에게 맡기고 결과를 기다린다. `work`·`design`·`review`가 부른다. |

**서브에이전트** (`agents/`)

| 에이전트 | 역할 | 모델·effort |
| --- | --- | --- |
| `code-explorer` | 판단이 기대는 연결을 따라가는 분리 조사. 근거·확인 수준·찾아본 곳을 결과 파일로 돌려준다. | opus-5-6 · high |
| `implementer` | 쓰기 범위가 분리된 구현 단위. 검증 기준에서 테스트를 유도하고 DONE·BLOCKED·BOUNCE_BACK으로 보고한다. | opus-5-6 · high |
| `proposer` | 방향 하나의 설계 후보 작성. 다른 후보를 읽지 않고 판정하지 않는다. | opus-5-6 · high |
| `reviewer` | 독립 검토. '기준 대조'와 '문제 적합' 두 입장으로 통과·수정 필요·미검증을 판정한다. | opus-5-6 · high |

서브에이전트에는 Skill·Agent 도구가 없어 조율 스킬을 되부르거나 다시 위임하지 않는다.

**effort.** `work`와 `research`는 부른 턴을 high로 돈다. 단독으로 부른 `review`·`design`은 세션 effort를 따른다(브리프와 검토 관점을 쓰는 메인의 판단이 검토 정확도를 좌우했다). 세션이 xhigh·max여도 그 턴만 high이고, 다음 입력부터 세션 값으로 돌아온다. Opus 5.5는 xhigh·max에서 호출마다 훨씬 길게 생각하고, 같은 사례 평가에서 이 루프의 시간 대부분이 그 출력에서 나왔다(측정은 [보고서](docs/reports/byko-stack-0.5.md)). 대화형 세션에서는 위임 완료 알림으로 열린 다음 턴부터 세션 effort로 돌아가므로 효과는 부르는 턴에 한정된다. 더 높은 effort로 돌리려면 `CLAUDE_CODE_EFFORT_LEVEL` 환경변수를 쓴다. 스킬과 서브에이전트 설정보다 앞서므로 검토자를 포함한 모든 서브에이전트도 그 값으로 돈다.

**0.4.0에서 바뀐 것.** spec 주도 단계 스킬(`spec-designer`·`spec-dev`·`eval-gate`·옛 `review`)은 `work`·`design`·`review`·`review-run`으로 바꿨고 `codex-eval`은 뺐다. `evaluator`는 `reviewer`로 합쳤다. HTML 문서 체계(`shared/`, `scripts/byko-doc.py`, `assets/`, `examples/`)는 없앴다. 대상 리포에 남은 0.4.0 산출물(`docs/specs/…`)은 관련될 때 원자료로 읽고, 옮기거나 지우지 않는다. `agent-harness-builder`는 Codex에만 노출하는 `codex/skills/`로 옮겼다가, 0.5.2에서 독립 플러그인 [byko-harness](#byko-harness)로 옮겼다. byko-stack은 이제 Codex 마켓플레이스에 없다. Codex에 이미 설치했다면 [Codex 절](#codex)의 안내대로 지운다.

### byko-stack-codex

**0.7.0 — 일반 요청에서 목표·조사·설계·구현·독립 검증을 연결하는 Codex 플러그인.** `byko-work`가 요청과 유효한 합의를 유지하고 진단·연구·변경·그 밖의 작업을 조율한다. 전문 스킬은 메인이나 서브에이전트에서 단독으로 사용할 수도 있다.

| 스킬 | 역할 |
| --- | --- |
| `byko-work` | 이슈·연구·기능·알람·수정·재개 요청의 전체 조율. 진단만 요청하면 설명으로 종료한다. |
| `byko-research` | 원자료의 상충 조건을 밝히거나 서로 다른 해법을 실험한다. `byko-work`와 같은 [연구 플레이북](plugins/byko-stack-codex/playbooks/research.md)을 직접 연다. |
| `byko-design` | 육하원칙 목표·보존·검증 기준을 구체화하고 방법·계획의 독립 검토를 연결한다. |
| `byko-review` | 목표·계획·구현·뷰어의 독립 검토를 구성하고 근거로 종합한다. |
| `byko-propose` | 주어진 기준에 맞는 방법 후보를 작성한다. 전체 조율이나 검토자 생성은 하지 않는다. |
| `byko-analyze` · `byko-implement` | 범위가 정해진 조사·구현을 수행하고 실제 근거를 반환한다. |
| `byko-review-document` · `byko-review-code` · `byko-review-viewer` | 맡은 문서·코드·화면을 검토한다. 직접 작업하거나 위임받은 검토자가 사용한다. |
| `byko-build-viewer` | 분기·전후 차이·수치를 화면에서 읽을 수 있게 설명한다. 기본 형식은 HTML이며 정확한 필드와 예시는 표·코드로 제공한다. |

확실한 진입이 필요하면 `$byko-work`를 지정한다. 스킬 이름을 생략하면 선택은 실행 환경과 모델에 따라 달라진다. [Codex CLI 0.176.0부터](https://learn.chatgpt.com/docs/build-skills#skill-descriptions-in-codex-cli) 기본 초기 스킬 목록에는 이름과 위치가 포함되고 설명은 생략된다. 이름을 지정한 전문 스킬 요청은 해당 범위를 유지한다.

**연구를 맡기는 예**

- `$byko-work 두 자료의 성능 결론이 왜 다른지 원문을 추적해 우리 조건에서 어느 쪽을 채택할지 알려줘. 제품 변경은 보류해.`
- `$byko-research 정답률을 유지하면서 검색 시간을 줄일 방법을 찾아줘. 같은 입력에서 20% 이상 빨라진 방법만 적용하고 검증해줘.`

첫 발견에 따라 다음 질문이나 실험이 달라질 때 연구를 쓴다. 메인이 자료의 출처와 적용 조건을 대조하고, 측정할 수 있는 방법은 별도 사본에서 시험한 뒤 유력한 결과를 다시 잰다. 위임할 수 없는 환경에서는 가능한 직접 작업을 진행하고 독립 검토 여부를 밝힌다. 적용을 요청한 경우에만 조건을 충족한 방법을 변경 경로에 넘긴다.

일반 개발과 성능 개선은 방법을 지정하지 않아도 변경 경로에서 시작한다. 근거 추적이나 대안 실험까지 맡기거나 진행 중 별도 탐색이 필요할 때 연구를 쓴다. 사건의 원인 확인과 단순 비교는 기존 경로를 유지한다.

진단은 관찰·원인·고객 영향·회복·미확인을 구분한다. 변경은 현행 이해와 보존·검증 기준을 준비한 뒤 설계·구현·독립 검토·관련 재작업으로 이어진다. 플레이북에 없는 요청도 원하는 결과와 허용 범위로 재사용 능력을 연결한다. 조사 대상은 코드·정책 같은 예시 목록으로 닫지 않는다. 기본 수행을 먼저 제시하고 충분한 근거로만 축소한다.

기존 문서·진행 체계가 있으면 공유·갱신한다. 새 지속 작업은 `docs/work/<작업>/index.md`에서 시작하고 독립적인 읽기·갱신이 필요할 때만 분석·설계·검증 자료를 나눈다. 단계·작업자별 문서세트나 HTML을 자동 생성하지 않는다. 위임·재개에서는 목표·합의·원자료와 현재 대상을 대조하며 요약의 공백 목록을 조사 범위의 상한으로 삼지 않는다.

해법을 새로 찾아야 하고 병행할 여력이 있으면 메인과 독립 연구자가 따로 실험한다. 메인은 필수 조건을 지킨 후보를 같은 입력에서 다시 비교하고, 더 좋은 결과를 보존하면서 다음 가설을 시험한다. 반복마다 결과가 크게 다르면 이전 실행본도 함께 비교해 하나를 고르고 별도 입력에서 확인한다. 병행하면 모델 사용량이 늘 수 있다.

시간을 정해 긴 연구를 맡기면 기본적으로 1/3 지점에서 첫 결과를 비교하고, 2/3 지점에서 다른 가정을 시험한 결과를 다시 견준다. 마지막 1/6은 검증과 정리에 남긴다. 사용자 일정과 실제 검증에 필요한 시간이 우선이다. [시각 계산기](plugins/byko-stack-codex/scripts/research_clock.py)는 세션에서 호출할 때 남은 시간과 단계를 알려 준다. 세션이 닫혀 있는 동안 작업을 실행하지 않는다.

분석가·설계자·구현자·연구자·검토자·뷰어 제작자의 모델과 설정은 [역할 안내](plugins/byko-stack-codex/agents/README.md)에 있다. TOML helper는 생성 설정을 준비할 뿐 자동 등록·실행·권한 강제를 하지 않는다. 지원하지 않는 위임이나 독립 검토는 미실시로 표시한다.

**0.5에서 이전:** `codex-spec-dev` → `byko-work`, `codex-spec-designer` → `byko-design`, `codex-review` → `byko-review`. 패키지 이름은 유지하며 구명칭 스킬의 중복 wrapper는 제공하지 않는다. 기존 작업 문서는 자동 이관하지 않고 이어받는다. 과거 보고서는 당시 이름을 유지한다.

[0.6 구현·검증 기록](docs/reports/byko-stack-codex-0.6.md)과 [설계 판단 비교](docs/reports/byko-stack-codex-design-decisions/README.md)에 실행 조건과 확인 범위를 담았다.

### byko-goal

장기 실행 목표를 **새 세션 반복**으로 자율 완수하는 워크플로우. 한 세션에 끝나지 않는 큰 목표를, 세션 크기의 체크리스트로 분해해 하나씩 자율적으로 완수한다. 코드뿐 아니라 집필·기획·리서치 등 도메인 무관 — 검증 기준은 목표에 따라 문서로 정의된다.

핵심은 **드라이버(오래 삶, 가벼움) / worker(일회용, 무거움) / 디스크 상태**의 분리다. 오래 사는 드라이버는 직접 일하지 않고 task마다 worker를 띄워 한 줄 결과만 받으므로 비대해지지 않는다. 일회용 worker는 구현·평가·수정을 자기 컨텍스트에서 끝내고 죽는다. 유일한 기억은 `docs/goals/<slug>/`의 문서라, 컨텍스트 요약·세션 종료에도 무손실로 이어진다.

회귀와 계획 드리프트는 세 겹으로 막는다 — 매 task의 evaluator가 자기가 건드린 이전 task를 함께 검증하고(표적), `checkpoint_every`마다 `auditor`가 전역 회귀와 남은 체크리스트의 타당성을 점검하며(주기), 마지막에 최종 eval로 전체를 검수한다. **목표·완수조건은 고정**이고, 체크리스트는 진행에 따라 auditor가 재계획한다(파괴적 변경은 예산으로 제한).

0.3부터는 **비용과 시간의 모델**이 더해졌다(같은 플러그인으로 돌린 목표 9개의 실측에서 나온 것). ① 판정과 회차의 정본은 `eval/NN-<ts>.md` 파일이고 드라이버가 파일 수·판정 줄로 worker의 말을 대조한다 — 한도를 받는 쪽이 스스로 세지 않는다. ② 매 회 읽히는 문서(goal·knowledge·ownership·run-state)에는 읽기 계약(누가 무엇을 매번 읽나)과 쓰기 기준("다음 worker가 매번 읽어야 할 만큼 항구적인가")이 있고, auditor가 체크포인트마다 있을 자리가 아닌 것을 영역 파일·archive/로 옮긴다 — 계약 파일과 append-only 로그(`history.md`)는 섞이지 않는다. 크기는 기준이 아니다; 위치·형태·관련성이 기준이고, 신호는 task당 실제 소요·토큰의 추세다. ③ 완료조건은 evaluator 하나가 한 회차에 닫을 수 있는 양(필요한 만큼만, 진입점 하나로 접기, 고정점 있는 술어)이어야 하고, 하네스 기록은 조건이 아니다. ④ 활성 시간·공회전을 드라이버가, task당 비용 추세를 auditor가 잰다 — 측정은 돈이 나가는 자리에서.

**스킬**

| 스킬 | 역할 |
| --- | --- |
| `goal-design` | 유저와 대화로 장기 목표를 설계해 문서 세트(goal.md·run-state.md·knowledge.md)를 만든다. 목표를 세션 크기 task로 분해하고, 완수 조건과 캡(반복/시간)을 정한다. |
| `goal-run` | fire-and-forget 드라이버. 체크리스트가 전부 완료되거나 캡에 닿을 때까지 task마다 worker를 띄우고, 결과를 디스크(eval 파일·회차 수)와 대조한다. 매 반복 디스크를 재독해 무손실 재개하고, task당 소요·토큰을 기록하며 공회전을 잰다. |

**서브에이전트** (`agents/`)

| 에이전트 | 역할 |
| --- | --- |
| `worker` | task 1개를 끝까지 완결하는 일회용 실행자. 완료조건을 세우고 작업한 뒤 evaluator 하나로 독립 검증을 받아 통과까지 수정한다(판정은 eval 파일에서 읽는다). 큰 task는 explorer·일반 서브에이전트로 팬아웃. |
| `evaluator` | 격리 컨텍스트에서 task 완료조건을 독립 검증한다. 호출자 주장 불신, 디스크 정본과 실측으로 PASS/FAIL 판정. 보고서를 먼저 만들고(PENDING) 갱신하므로 죽어도 회차가 남는다. |
| `auditor` | 주기적 체크포인트마다 전역 회귀·체크리스트 재검증·문서 정리(비용 추세·있을 자리가 아닌 것 옮기기·운영 노트 은퇴)를 수행한다. 상세는 audit/에 남기고 드라이버엔 concise 델타만 반환. |
| `explorer` | read-only 조사 전담(코드 분석·웹 리서치). 근거가 달린 사실만 보고한다. |

네 에이전트 모두 모델은 opus-5-6, effort는 xhigh다.

#### 기본 워크플로우

```
/goal-design               →  목표 설계 + task 분해 (docs/goals/<slug>/ 생성)
claude --dangerously-skip-permissions   →  무프롬프트 세션으로 전환
/goal-run <slug>           →  자율 실행 (완수 또는 캡까지 반복, 재호출로 재개)
```

자율 실행은 무프롬프트(자동승인)를 전제로 한다 — `goal-design`이 마지막에 권장 권한 설정과 실행 커맨드를 안내한다. 공유 규약은 `plugins/byko-goal/shared/`에 있다.

### byko-goal-codex

`byko-goal`의 핵심인 **고정 goal contract + 동적 task plan + 파일 기반 기억 + 독립 검증**을 Codex 실행 모델에 맞게 포팅한 플러그인이다. blanket 자동승인을 요구하지 않고 Codex native goal lifecycle을 사용하며, 자율 실행과 action 권한을 분리한다.

`docs/goals/<slug>/`에는 고정 계약(`goal.md`), 가변 task graph(`plan.md`), machine state(`state.json`), 압축 지식(`knowledge.md`), append-only history(`journal.md`)가 남는다. task는 삭제하지 않고 `superseded`로 보존하므로 auditor가 실행 중 add/split/refine/reorder를 해도 변경 근거와 과거 계획이 사라지지 않는다.

main session만 authoritative state를 갱신한다. worker는 실제 task를 수행하고, fresh evaluator는 worker 설명 없이 disk 정본과 실측으로 판정하며, auditor는 checkpoint마다 회귀와 남은 plan을 검토한다. write scope가 확실히 분리된 task만 병렬화한다.

**스킬**

| 스킬 | 역할 |
| --- | --- |
| `codex-goal-design` | objective, DoD, scope, 승인 경계, task acceptance를 설계하고 durable goal 문서 세트를 만든다. |
| `codex-goal-run` | native goal을 생성·재개하고 worker/evaluator/auditor subagent loop를 완수 또는 안전한 stop까지 실행한다. |

#### 기본 워크플로우

```text
$byko-goal-codex:codex-goal-design <장기 목표>
$byko-goal-codex:codex-goal-run <slug>
```

실행이 cap, 사용자 승인, 반복 blocker에서 멈춰도 같은 run skill을 다시 호출하면 `state.json`과 journal에서 이어진다. 공유 계약은 `plugins/byko-goal-codex/shared/`에 있다.

### byko-harness

**0.2.0 — 리포에 코딩 에이전트용 하네스를 만들고 유지하는 플러그인.** Claude Code와 Codex가 같은 플러그인을 쓴다. 스킬은 `agent-harness-builder` 하나다.

목적은 에이전트가 그 리포에서 일할 때 사람이 같은 설명을 반복하지 않게 하는 것이다. 리포 고유의 목표·정책·도메인·구조·운영 지식을, 에이전트가 실제로 읽고 따르는 자리에 정리한다.

```
<repo>/
├── AGENTS.md          중심: 개요·목표, 영역 색인(언제 여는지), 찾는 법, 코드 규칙, 문서 규격, 명령, 미결정, 지식 관리
├── CLAUDE.md          @AGENTS.md
└── docs/
    ├── wiki/          최종 정의(SSOT). 정책이 중추. 프론트매터 필수, 첫 절은 "## 정의", 정의 줄 끝에 근거
    │   ├── policies/  정책 + index.md (상태: confirmed·from-code)
    │   └── domain.md · architecture.md · infrastructure.md · deploy.md · testing.md
    ├── records/       결정·작업 기록(로그). 관리 의무 없음
    └── references/    참고 자료 + index.md
검사: 리포 test 도구 안의 하네스 규격 검사 + 꼭 지킬 정책의 강제 검사
```

| 경우 | 하는 일 |
| --- | --- |
| 새 개발 리포 | 결정을 모아 정해진 것만 페이지로 만들고 규격 검사를 붙인다 |
| 기존 개발 리포 | 코드·문서를 읽고(큰 리포는 영역별 병렬 분석) 근거가 서로 맞는 것만 정의로 올린다. 기본은 보완, 요청하면 정렬(기존 문서 이동) |
| 하네스 유지 | `verified` 커밋 이후 바뀐 범위만 다시 대조하고, 새 기록을 반영하고, 형식을 고친다 |
| 개발이 아닌 리포 | 같은 층을 쓰고, 페이지는 질문(최종 정의·규칙·매번 다시 찾는 것·확인 방법)으로 정한다 |

```text
/byko-harness:agent-harness-builder 이 리포에 하네스를 구성해줘
/byko-harness:agent-harness-builder 하네스를 점검해서 최신으로 맞춰줘
$agent-harness-builder 이 리포에 하네스를 구성해줘          # Codex
```

근거가 서로 어긋나는 정책은 쓰지 않고 AGENTS.md "미결정"에 올리고, 사람이 대화에 있으면 그때 묻는다. 설계 근거와 검증은 [보고서](docs/reports/byko-harness-0.1.md)에 있다.

**0.2.0에서 바뀐 것.** 에이전트가 wiki를 검색으로 찾아 쓰게 했다. AGENTS.md에 "찾는 법" 절(색인 → 내용 검색 → 정책 scope → 정의와 근거)을 두고, 정의는 한 줄에 하나씩 다른 이름과 함께 쓰며, 줄 끝에 그 근거를 `(근거: 경로)`로 단다. 0.1로 만든 하네스는 "하네스 점검"을 부르면 유지 작업이 찾는 법 절과 새 검사를 더해 올린다. 근거 꼬리표가 없는 줄은 실패가 아니고, 다시 대조할 때 단다. 자세한 내용은 [0.2 보고서](docs/reports/byko-harness-0.2.md)에 있다.

## 신규 플러그인 추가

새 플러그인을 이 마켓플레이스에 추가하려면,

1. `plugins/<플러그인-이름>/` 디렉토리를 만든다.
2. 필요한 `skills/`, `commands/`, `agents/`, `hooks/` 등을 배치한다.
3. Claude Code용 `plugins/<플러그인-이름>/.claude-plugin/plugin.json` 또는 Codex용 `plugins/<플러그인-이름>/.codex-plugin/plugin.json`을 추가한다.
4. Claude Code는 `.claude-plugin/marketplace.json`, Codex는 `.agents/plugins/marketplace.json`의 `plugins` 배열에 항목을 추가한다.

Claude Code:
```json
{
  "name": "<플러그인-이름>",
  "source": "./plugins/<플러그인-이름>"
}
```

Codex:
```json
{
  "name": "<플러그인-이름>",
  "source": {
    "source": "local",
    "path": "./plugins/<플러그인-이름>"
  },
  "policy": {
    "installation": "AVAILABLE",
    "authentication": "ON_INSTALL"
  },
  "category": "Productivity"
}
```
