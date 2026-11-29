# 스킬 지형도와 이 저장소의 빈자리 (2026-11-29 조사)

어떤 스킬이 어느 분야에서 많이 쓰이는지 공개 순위를 모으고, 이 저장소의 21개(+1)와 나란히 놓았다.
설치 수는 **채택의 크기이지 품질이 아니다**. 레지스트리마다 세는 방식이 달라 서로 더하거나 비교하지 않는다.

## 1. 출처

| 출처 | 무엇을 세나 | 기준일 |
|---|---|---|
| [Linkly AI, State of AI Agent Skills: November 2026](https://linkly.ai/blog/state-of-ai-agent-skills-2026-11) | skills.sh·ClawHub·SkillHub 설치와 증가, 언급량 | 2026-10-27 ~ 11-25 |
| [Linkly AI, Best 100 (live)](https://linkly.ai/skills) / [CSV 공개 데이터](https://github.com/LinklyAI/best-skills) | 인기·증가·언급·유지보수·신뢰를 합친 점수(WIS) | 2026-11-29 / 2026-11-23 |
| [claudeskills.info, Best Agent Skills by Use Case](https://claudeskills.info/best/) | 용도별 61개 순위, 보고된 설치 수 | 2026-10-15 표기 |
| [Agent Skills 명세](https://agentskills.io/llms-full.txt), [작성 모범 사례](https://agentskills.io/skill-creation/best-practices) | 형식 규칙과 토큰 예산 | 조회일 2026-11-29 |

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
| SEO | seo-audit (marketingskills) | 166.6K | **없음** |
| 마케팅 카피 | copywriting (marketingskills) | 156.7K | clear-marketing |
| 리팩터링 | request-refactor-plan | 157.9K | clean-code-agent |
| 코드 리뷰 | code-review (mattpocock) | 142.4K | 없음 (code-review 플러그인 사용) |
| MCP | mcp-builder (anthropics) | 92.1K | **없음** → 이번에 `tools/mcp/server.py` |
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
