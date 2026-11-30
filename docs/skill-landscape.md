# 스킬 지형도와 이 저장소의 빈자리 (2026-11-29 조사, 2026-11-30 보강)

어떤 스킬이 어느 분야에서 많이 쓰이는지 공개 순위를 모으고, 이 저장소의 스킬과 나란히 놓았다(조사 당시 22개, 6절 비교 뒤 28개).
설치 수는 **채택의 크기이지 품질이 아니다**. 레지스트리마다 세는 방식이 달라 서로 더하거나 비교하지 않는다.

## 1. 출처

| 출처 | 무엇을 세나 | 기준일 |
|---|---|---|
| [Linkly AI, State of AI Agent Skills: November 2026](https://linkly.ai/blog/state-of-ai-agent-skills-2026-11) | skills.sh·ClawHub·SkillHub 설치와 증가, 언급량 | 2026-10-27 ~ 11-25 |
| [Linkly AI, Best 100 (live)](https://linkly.ai/skills) / [CSV 공개 데이터](https://github.com/LinklyAI/best-skills) | 인기·증가·언급·유지보수·신뢰를 합친 점수(WIS) | 2026-11-29 / 2026-11-23 |
| [claudeskills.info, Best Agent Skills by Use Case](https://claudeskills.info/best/) | 용도별 61개 순위, 보고된 설치 수 | 2026-10-15 표기 |
| [Agent Skills 명세](https://agentskills.io/llms-full.txt), [작성 모범 사례](https://agentskills.io/skill-creation/best-practices) | 형식 규칙과 토큰 예산 | 조회일 2026-11-29 |
| 사용자가 준 인기 저장소 23곳의 README·LICENSE (6절) | 각 저장소가 다루는 일과 라이선스 | 조회일 2026-11-30 |

## 2. 많이 쓰이는 스킬, 분야별

용도별 1위(claudeskills.info, 설치 수는 사이트 표기 그대로).

| 분야 | 1위 스킬 | 설치 | 이 저장소에서 맡는 스킬 |
|---|---|---|---|
| 프론트엔드 디자인 | frontend-design (anthropics) | 686.9K | anti-ui-slop-pro (흡수) |
| UI/UX | ui-ux-pro-max | 276.9K | anti-ui-slop-pro, ux-intent-first |
| 브라우저 자동화 | agent-browser (vercel-labs) | 564.1K | 없음 (외부 사용) |
| 테스트·QA | tdd (mattpocock) | 484.9K | robust-testing, independent-verification |
| 클라우드·DevOps | azure-deploy (microsoft) | 465.3K | **없음** → 이번에 CI 워크플로로 일부 |
| 디버깅 | azure-diagnostics | 465.1K | 없음 (superpowers:systematic-debugging 사용) |
| 보안 감사 | azure-compliance | 464K | security-first |
| 데이터베이스 | supabase-postgres-best-practices | 298.2K | **없음** (kic-data-explore-clean은 읽기 전용 탐색만) |
| 교육 | teach (mattpocock) | 283.4K | 없음 |
| 영상 | ai-video-generation | 270.3K | precise-editing, kinetic-typo-engine |
| Git·GitHub | caveman-commit | 253.7K | **없음** |
| SEO | seo-audit (marketingskills) | 166.6K | seo-check (2026-11-30 추가) |
| 마케팅 카피 | copywriting (marketingskills) | 156.7K | clear-marketing |
| 리팩터링 | request-refactor-plan | 157.9K | clean-code-agent |
| 코드 리뷰 | code-review (mattpocock) | 142.4K | 없음 (code-review 플러그인 사용) |
| MCP | mcp-builder (anthropics) | 92.1K | `tools/mcp/server.py`, mcp-server-check |
| 성능 | convex-performance-audit | 88.2K | editorial-3d-motion-web의 motion_probe(웹 프레임)만 |
| 음악·오디오 | ai-music | 39.1K | intentional-audio, audio-plugin-dsp |
| 이미지·로고 | ai-image-generation | 269.5K | 2d-visual-system → 이번에 **logo-design-studio** |

종합 순위(Linkly Best 100, 2026-11-29) 상위: agent-browser, find-skills, frontend-design, grill-me, remotion-best-practices, web-design-guidelines, vercel-react-best-practices.
흐름: 한 달 사이 디자인 계열(impeccable, hallmark, taste-skill)이 GitHub 별 증가 상위 10에 셋 들었고, Microsoft의 Azure 스킬이 Best 100에서 28자리를 차지했다. 가장 많이 설치된 obra/superpowers는 skills.sh 442,000회.

## 3. 명세가 정한 토큰 예산

- 시작할 때 모든 스킬의 이름 + 설명만 읽는다: 스킬당 약 50~100 토큰.
- 스킬이 불리면 SKILL.md 본문 전체를 읽는다: **5,000 토큰 이하, 500줄 이하 권장**.
- scripts/, references/는 본문이 가리킬 때만 읽는다. 스크립트는 **실행 결과만** 컨텍스트에 들어온다.
- `name` 64자, `description` 1024자 한도.
- 결정적인 일은 스크립트로, 출력은 짧고 에이전트가 읽기 좋게.

이 저장소에 대입하면:

| 스킬 | SKILL.md 추정 토큰 | 판정 |
|---|---|---|
| anti-ui-slop-pro | 약 7,700 → 약 4,970 | 권장 초과 → 5절·핸드오프·출처 상세를 references/로 옮겨 해소 |
| editorial-3d-motion-web | 약 4,600 | 한도 근처 |
| 나머지 19개 | 1,000 ~ 2,300 | 여유 |

(추정: 한글 1자 ≈ 1토큰, 그 밖 3.5자 ≈ 1토큰. 실제 토크나이저 수치가 아니다.)

## 4. 이 저장소의 빈자리

| 빈자리 | 근거 | 이번 처리 |
|---|---|---|
| CI가 없다. 검사 코드가 있어도 PR마다 자동으로 돌지 않는다 | `.github/` 없음 | GitHub Actions: skill_lint + 스킬별 적용 후 명령, 결과를 배지로 |
| README에서 어떤 스킬이 지금 통과하는지 알 수 없다 | 정적 표뿐 | 스킬별 실시간 on/off 배지 |
| 예제로 한 번도 실행되지 않은 검사 4개 | blend_budget, security_gate, check_video, kic_profile | blend_budget은 예제에 넣음. security_gate(그날의 취약점 DB), check_video(영상 파일), kic_profile(Neon DB)은 예제 결과가 매번 달라지거나 외부 자원이 필요해 README 예제에서 뺌 |
| SKILL.md 하나가 권장 토큰 초과 | 3절 | 본문을 줄이고 상세는 references/로 |
| 명세 한도(이름·설명 길이, 줄 수)를 검사하지 않음 | skill_lint에 없음 | skill_lint에 추가 |
| 스킬을 고르고 명령을 조립하는 데 SKILL.md를 통째로 읽어야 함 | 라우터·MCP 없음 | `tools/route.py`, `tools/mcp/server.py` |
| 로고 | 2d-visual-system은 아이콘 세트 규칙만 | logo-design-studio |
| DB·백엔드, Git 커밋, SEO, 브라우저 자동화 | 2절 표의 **없음** | 다음 차례(아래) |

## 5. 다음 차례 (추천 순서)

1. **backend-safety**: Django·Next 마이그레이션 안전성, N+1, 폼 검증, 환경변수 목록 (인계 6절 ④, 2절의 데이터베이스 수요).
2. **ai-pipeline**: 정답 세트 평가, 회귀 비교, 프롬프트 버전, 비용·지연 예산 (인계 6절 ③).
3. **seo-check**: 판매 페이지의 메타·구조화 데이터·OG 이미지·속도 (clear-marketing과 한 쌍, 인계 6절 ⑥).
4. **commit-hygiene**: 커밋 단위와 메시지, 비밀값·대용량 파일 차단 (security-first와 한 쌍).
5. 브라우저 자동화·디버깅·코드 리뷰는 널리 쓰이는 외부 스킬이 이미 있어 만들지 않는다.

## 6. 인기 저장소와 하나씩 비교 (2026-11-30)

사용자가 준 목록의 저장소 23곳을 README와 LICENSE 원문(raw.githubusercontent.com, 2026-11-30 조회)으로 읽고 비교했다.
별 수는 사용자가 준 목록 그대로다(이 환경에서는 다른 저장소의 GitHub API가 막혀 확인하지 못했다).
가져온 것은 **아이디어**뿐이고 코드와 문장은 새로 썼다. 출처는 각 SKILL.md에 적었다.

| 저장소 | 별(목록) | 라이선스 | 핵심 | 이 저장소에 있던 것 | 이번에 더한 것 |
|---|---|---|---|---|---|
| mattpocock/skills | ~336k | MIT | 캐묻기(grill-me), 공유 용어(GLOSSARY.md), 스펙→티켓, TDD, 버그 진단, research | product-clarity(스펙), robust-testing | **domain-language**(용어집 + glossary_check.py), product-clarity에 캐묻기·`tickets_check.py`, **source-research** |
| obra/superpowers | ~330k | MIT | 브레인스토밍→계획→TDD→서브에이전트, 완료 전 검증 | task-contract-and-progress, independent-verification (superpowers는 이미 설치해 씀) | 없음(겹침) |
| affaan-m/ECC | ~313k | MIT | 하네스 최적화, 훅(비밀값·.env 차단), 토큰 최적화 | security-first(비밀값) | **lean-context**(trim_log.py) |
| anthropics/skills | ~202k | Apache-2.0(스킬별) | 문서(docx·pdf·pptx·xlsx), mcp-builder, webapp-testing | 문서 스킬은 외부 설치로 씀 | **mcp-server-check**(mcp_probe.py) |
| elementalsouls/Claude-BugHunter | ~27k | MIT | 버그바운티·레드팀 85개, 허가 범위, 증거 위생, 리포트 | security-first(방어) | security-first에 허가 범위·증거 검증(`findings_check.py`). **공격 기법은 넣지 않음** |
| coreyhaines31/marketingskills | ~58k | MIT | 카피, CRO, SEO, ai-seo, 광고, 분석 등 약 50개 | clear-marketing(카피) | **seo-check**(seo_check.py) |
| K-Dense-AI/scientific-agent-skills | ~56k | MIT | 과학 패키지·DB 177개, 근거 추적 글쓰기 | 없음 | source-research에 근거 추적 원칙만. 분야 패키지는 범위 밖 |
| nextlevelbuilder/ui-ux-pro-max-skill | ~155k | MIT | 스타일·팔레트·폰트·UX 규칙 검색 | anti-ui-slop-pro, ux-intent-first | 없음(겹침) |
| Nutlope/hallmark, Leonxlnx/taste-skill | ~58k, ~123k | MIT | AI 슬롭 방지 디자인 | anti-ui-slop-pro에 규칙을 합침(taste-skill은 예전 커밋 952435f) | 2026-11-30 taste-skill 2.5.1과 다시 비교: 글로만 있던 규칙 5가지를 `render.py` 검사로 더함(kind별 WebGL, 자리표시·지어낸 주소, 페이지 무게, 섹션 가장자리·높이, 긴 헤드라인). Node 에셋 묶음(팔레트·글꼴 배정, 레이아웃 11종, 사진·아이콘 라이브러리, 셰이더)은 가져오지 않음 |
| heydamir/unslop | ~23k | CC (README 기준) | 슬롭 감사, 방향, 단계별 수정 | anti-ui-slop-pro | 없음(겹침, 라이선스상 가져오지 않음) |
| cloudflare/security-audit-skill | ~75k | MIT | 단계별 감사, findings.json 스키마·검증기, 교차 검증 | 없음 | security-first에 `findings_check.py`(근거 줄, 심각도 표, 다른 리뷰어 확정) |
| JuliusBrussee/caveman | ~123k | Apache-2.0 | 말 줄이기, 도구 출력 줄이기, 테스트 요약 | 없음 | **lean-context** |
| mvanhorn/last30days-skill | ~67k | MIT | 최근 30일, 여러 커뮤니티 조사 | 없음 | **source-research**(`--window 30`, 사이트 다양성) |
| kepano/obsidian-skills | ~49k | MIT | Obsidian 마크다운·속성·Bases·Canvas | 없음(외부 /ingest) | **knowledge-vault**(vault_lint.py) |
| borghei/Claude-Skills, mohitagw15856/pm-claude-skills | 수 k, ~1.6k | MIT | PRD, RICE, 회고, 컴플라이언스, C-레벨 | product-clarity | product-clarity 티켓 분해. RICE·컴플라이언스는 다음 차례 |
| kajisho5/ffmpeg-skill | ~12k | MIT | 타입 있는 ffmpeg 도구, 원본 보호, 결과 검증 | precise-editing(검사만) | precise-editing에 `ff.py`(자르기·화면비·라우드니스·자막, selftest) |
| tradermonty/claude-trading-skills | 상승 중 | MIT | 시장 분석·포트폴리오 | equity-research 플러그인, kic-* | 없음(외부로 충분) |
| 큐레이션 목록 4곳 | ~80k 등 | MIT·CC·없음 | 스킬 목록 | `tools/route.py` | 없음(스킬이 아니라 목록) |

## 7. UI 도구·저장소·디자인 시스템 점검 (2026-11-30)

사용자가 준 UI 도구 17개, 저장소 10개, 한국 디자인 시스템 2개, diagram-design을 이 저장소와 맞대 봤다.
스킬이 아닌 앱(minimind, astryx, daily_stock_analysis, nod, univer)은 범위 밖이라 뺐다.

| 대상 | 라이선스 | 있던 것 | 이번에 더한 것 |
|---|---|---|---|
| Radix·shadcn/ui, Floating UI, cmdk, Sonner, Embla, dnd kit, Recharts, Lucide | MIT 등 | 없음(부품을 직접 짜는 쪽) | anti-ui-slop-pro `references/components.md`(부품마다 쓸 라이브러리와 지킬 계약) + **`widgets.py`**(키보드·포커스·화면 안 배치 검사) |
| axe-core | MPL-2.0 | 없음 | `widgets.py`가 설치된 axe를 페이지 안에서 돌림(critical·serious FAIL), CI에 설치 단계 |
| Playwright | Apache-2.0 | render.py | 그대로 + widgets.py·svg_check.py도 씀 |
| Tailwind, Motion, Magic UI, Storybook, Penpot, UI UX Pro Max | MIT 등 | 규칙 일부 | `components.md`에 쓰는 자리 정리(Magic UI 효과는 software·tech·gaming만, Storybook 스토리 URL을 widgets.py·render.py에) |
| daangn/seed-design | Apache-2.0 | 없음 | `references/design-systems.md`(패키지 고르기, palette vs fg/bg 토큰), `ui_gate.py --ds seed` |
| wanteddev/montage-web | MIT(비공개 레지스트리·회사 계정 MCP) | 없음 | 생각만: 규칙은 lint로 강제, 더미 골격은 `data-dummy`로 표시하고 출시 전에 제거 |
| cathrynlavery/diagram-design | MIT | explainable-architecture(Mermaid·C4·ADR) | `references/diagram-types.md`(질문으로 도면 고르기, 그릴 가치, 변경 도면, 범위 띠, 다른 형식에서 옮기기), arch_lint `%% view: delta`, **`svg_check.py`**(한 파일 HTML/SVG: 외부 파일 없음, 이름·설명, 밝은·어두운 판 대비, 라벨 겹침·넘침, 강조색, 4px 격자) |
| zhouxiaoka/autoclip | MIT | precise-editing(자르기·자막 검사) | **`clip_plan.py`**(클립 길이, 자막 경계 컷, 첫 3초 훅, 겹침, 썸네일, 플랫폼별 글 한도, 출처) + `ff.py thumb` |
| alibaba/open-code-review | Apache-2.0 | security-first(비밀값, findings 검증) | **`review_rules.py`**(Python·JS 줄 단위 규칙, `--diff`로 바뀐 줄만, findings.json 초안) |
| elementalsouls/Claude-BugHunter | MIT | security-first 허가 범위·증거 | 변경 없음. 방어용 원칙만 두고 공격 기법은 넣지 않음 |
| mvanhorn/last30days-skill, kajisho5/ffmpeg-skill | MIT | source-research, ff.py | 변경 없음(이미 반영) |

## 8. PPT 스킬 저장소 점검 (2026-11-30)

사용자가 고른 PPT 저장소 6곳을 기획 계열과 디자인 계열로 나눠 봤다. 결론: 새 분류 `slides`에 **deck-craft** 하나를 두고, 기획은 고스트 덱·피라미드·근거 계약으로, 디자인은 anti-ui-slop-pro 규칙에 덱 전용 규칙(16:9 고정 무대, 글자 크기, 밀도)을 더했다.

| 저장소 | 라이선스 | 핵심 | 가져온 생각 |
|---|---|---|---|
| andreworia/claude-powerpoint-skills | MIT | 컨설팅 덱 12개: 고스트 덱, 행동 제목, 그림 고르기, 파트너 리뷰 | 고스트 덱 시험, 메시지 관계 → 그림 표, 리뷰 순서와 Blocker/Major/Minor |
| tyroneross/pyramid-principle | Apache-2.0 | 민토 피라미드, 근거·위치·확신도 계약 | SCQA, MECE, 근거마다 위치·확신도(`deck_plan.py`가 검사) |
| zengguohao1996-alt/academic-pptx-skill | LICENSE는 MIT, SKILL.md는 "Proprietary" | 학회 덱: 행동 제목, 참고문헌, 결론으로 끝 | 일반 점검 항목만(표기 충돌로 문장은 가져오지 않음). `mode: academic` |
| andyqiu847-ai/high-quality-slides | MIT | 5단계 관문, 레이아웃 14·스타일 12, HTML 덱 | 단계 관문, 이름 붙은 레이아웃 목록 |
| zarazhangrui/frontend-slides | MIT | 1920×1080 고정 무대, 밀도 두 가지, 시안 3개 | 고정 무대, speaking/reading 밀도, 시안 고르기 |
| op7418/guizang-ppt-skill | AGPL-3.0 | 매거진·스위스 스타일, 이름 붙은 레이아웃만 | "레이아웃을 발명하지 않는다"는 생각만. 코드·템플릿은 AGPL이라 쓰지 않음 |
| anti AI-slop | (이 저장소) | | anti-ui-slop-pro를 덱 디자인 규칙으로 연결 |

데이터·사실 위주 덱은 `mode: academic`, 나머지는 `mode: business`가 기본(사용자 제안과 같음).

### 다음 차례

- 컴플라이언스 갭 분석(SOC 2, GDPR)과 RICE 우선순위 계산(borghei, pm-claude-skills).
- A/B 테스트 판정과 분석 지표 검증(marketingskills의 ab-testing, analytics).
- 버그 진단 루프는 superpowers:systematic-debugging, 코드 리뷰는 code-review 플러그인을 계속 쓴다.
