# 인터랙션 부품: 무엇을 쓰고, 무엇이 되어야 하나

부품은 **직접 만들지 않는다.** 아래 라이브러리가 키보드, 포커스, 화면 밖 위치, 스크린 리더 처리를 이미 해 둔다.
직접 만든 부품은 `widgets.py`를 통과할 때까지 끝난 것이 아니다. 라이브러리를 써도 마찬가지로 돌린다. 설정 하나로 깨진다.

## 고르는 표

| 부품 | 먼저 쓸 것 | 반드시 되어야 하는 것 (widgets.py가 확인) |
|---|---|---|
| 대화상자, 시트 | Radix Dialog / shadcn `Dialog`, 기본 `<dialog>.showModal()` | 열면 포커스가 안으로, 모달이면 Tab이 안에 머묾, Escape로 닫힘, 닫으면 포커스가 연 버튼으로, 이름(aria-labelledby) |
| 드롭다운 메뉴, 셀렉트 | Radix DropdownMenu·Select / shadcn | Enter·↓로 열림(aria-expanded), ↓↑로 항목 이동, Escape로 닫히고 포커스 복귀 |
| 툴팁, 팝오버 위치 | Floating UI (`flip`, `shift`, `offset`), Radix Tooltip | 키보드 포커스로도 보임, Escape로 숨김, 390px에서도 화면 안 |
| 명령 팔레트 | cmdk (shadcn `Command`) | 입력하면 걸러짐, ↓로 활성 항목 이동(aria-activedescendant 또는 aria-selected) |
| 알림(토스트) | Sonner (shadcn `Sonner`) | aria-live 영역 안에 뜸. 되돌리기 버튼이 있으면 키보드로 닿음. 오류는 토스트만으로 끝내지 않고 화면에도 남김 |
| 캐러셀 | Embla Carousel (shadcn `Carousel`) | 이름 있는 이전·다음 버튼, 슬라이드마다 "2 / 5" 같은 이름, 자동 넘김은 정지 버튼 + 모션 줄이기에서 멈춤 |
| 드래그 정렬 | dnd kit (`KeyboardSensor` 포함) | 키보드로 닿고, 집기·옮기기 안내(aria-describedby), 결과를 aria-live로 알림 |
| 차트 | Recharts (`accessibilityLayer`) | 이름(aria-label 또는 `<title>`), 같은 데이터를 표나 문장으로도(figcaption, details 안 표), 계열 8개 이하 |
| 아이콘 | Lucide (하나의 세트) | 아이콘만 있는 버튼은 aria-label, 한 화면 한 세트·한 선 두께, 장식 아이콘은 aria-hidden |
| 모든 화면 | axe-core | critical·serious 0개 (`widgets.py`가 axe.min.js를 찾으면 같이 돌림) |

## 스타일과 모션

- **Tailwind**: 프로젝트에 설정이 있으면 그 테마를 토큰으로 쓴다. 임의값(`text-[13px]`, `bg-[#ff6600]`)은 토큰 밖 값이라 `ui_gate`의 원칙과 같다. 테마에 역할을 추가한다.
- **shadcn/ui**: 컴포넌트를 복사해 오므로 그 파일이 곧 우리 코드다. CSS 변수(`--primary`, `--muted` 등)를 시맨틱 토큰으로 보고, 원시 색을 컴포넌트에 직접 넣지 않는다.
- **Motion (motion.dev)**: 진입 한 번과 의미 있는 모먼트 1~2개에만 쓴다. `useReducedMotion`으로 대체를 둔다. 레이아웃 속성 대신 transform·opacity. 스크롤 연출은 `editorial-3d-motion-web` 규칙을 따른다.
- **Magic UI 같은 시각 효과 묶음**: 셰이더·입자·빛 번짐은 software·tech·gaming 페이지의 한 곳에만 쓴다. place·service·product 페이지에는 쓰지 않는다(`render.py` effects와 같은 기준). 카드마다 빛나는 테두리는 Reflex(AI 기본값)다.

## 상태 미리보기와 시안

- **Storybook**: 부품마다 loading·empty·error·success와 긴 값 스토리를 둔다. 스토리 iframe URL(`iframe.html?id=...`)을 `widgets.py`와 `render.py --states`에 그대로 넣어 검사한다.
- **Penpot**: 오픈소스 디자인·프로토타입 도구다. 화면을 그리기 전에 흐름을 클릭 프로토타입으로 보고 싶을 때 쓴다. 토큰은 Penpot 쪽 이름을 `:root` 시맨틱 토큰 이름과 맞춘다. 결과물은 시안이므로 검사는 실제 HTML에서 한다.
- **UI UX Pro Max** 같은 디자인 시스템 생성기: 업종별 스타일·색·글꼴 추천을 받는 것은 2단계 '디자인 플랜'의 테마 고르기와 같은 자리다. 받은 추천도 Reflex 겹침 검사와 거울 테스트를 거친다.

출처: 각 라이브러리의 공개 문서(이름과 쓰임만 옮김, 코드 없음). widgets.py는 WAI-ARIA Authoring Practices의 패턴을 기준으로 이 저장소에서 새로 썼다.

## widgets.py가 보는 것

ARIA 역할로 부품을 찾아 키보드로 조작한다. 대화상자는 열면 포커스가 안으로, Tab이 안에 갇히고, Escape로 닫히면 포커스가 돌아와야 한다. 메뉴는 화살표로 움직이고 팝업이 화면 안에 있어야 한다(390에서도). 토스트는 live 영역, 캐러셀은 이름 붙은 이전/다음 버튼과 모션 줄이기, 정렬 목록은 키보드 안내, 명령 팔레트는 입력으로 거르기, 차트는 이름과 표 대안, 아이콘 버튼은 이름. 마지막에 axe-core를 돌려 critical·serious를 FAIL로 본다(axe가 없으면 n/a). Storybook이 있으면 스토리 iframe URL마다 돌린다.
