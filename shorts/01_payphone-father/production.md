# 01. 공중전화의 아버지 — 제작 준비

- 세로 9:16 (1080x1920), 50초
- 장면 9개, 대사 6줄 (녹음 필요), 화면 자막 4개
- 영상 조립: `python3 tools/build_short.py shorts/01_payphone-father`

## 작업 순서
1. 아래 **이미지 프롬프트** 9개로 이미지를 만들어 `images/01.png` ~ `images/09.png` 로 저장
2. 아래 **녹음 대본** 6줄을 녹음해 `audio/` 에 같은 파일 이름으로 저장 (효과음·배경음은 있으면 추가)
3. 조립 스크립트 실행 → `output/01_payphone-father.mp4` 와 업로드용 자막 `output/01_payphone-father.srt` 생성
   - 녹음 파일이 있으면 자막이 그 녹음 길이에 맞춰 자동으로 끝나요.
   - 타이밍을 고치려면 `timeline.json` 의 `start` / `end` 숫자만 바꾸고 다시 실행하면 돼요.

## 립싱크 없이 자연스럽게 보이는 연출
입 모양을 맞추는 AI 없이 만들기 때문에, **말하는 순간에는 입이 보이지 않게** 장면을 잡았어요.
- 아들 속마음 → 속마음이라 입이 안 움직여도 자연스러움
- 아버지 대사 → 수화기로 입을 가린 옆모습 / 손 클로즈업
- 아들 "누구세요!" → 뒷모습 또는 휴대폰을 든 어깨 너머 샷
- 간호사 → 전화 속 목소리라 화면에 나오지 않음
- 마지막 쪽지 글씨 → AI는 한글 글씨를 자주 틀리므로 **빈 쪽지**로 만들고, 글씨는 손글씨 자막으로 얹음

## 인물 설정 (모든 프롬프트에 같은 묘사를 넣어 얼굴을 맞춰요)
- **아버지:** `a frail Korean man in his mid-70s, thin face, deep wrinkles, short gray hair, gray stubble, worn dark brown padded jacket, gray knit beanie`
- **아들:** `a tired Korean man in his mid-30s, short black hair, white office shirt with loosened navy tie, dark circles under eyes`
- **공통 스타일 (모든 프롬프트 끝에 붙이기):** `cinematic still, photorealistic, Korean drama film look, moody low-key lighting, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no watermark`

> 쓰는 도구에 "참조 이미지(레퍼런스)" 기능이 있으면, 01번이나 04번에서 잘 나온 아버지 얼굴을 다음 장면의 참조로 넣으면 얼굴이 더 일정해져요.

## 장면별 이미지 프롬프트

| # | 시간 | 화면 | 움직임 |
|---|---|---|---|
| 01 | 0~3초 | 밤 9시 시골 공중전화 부스, 동전 넣는 떨리는 손 | 빠르게 확대 |
| 02 | 3~8초 | 야근 중인 아들, 책상 위 진동하는 휴대폰 | 오른쪽으로 이동 |
| 03 | 8~12초 | 휴대폰 화면 '모르는 번호', 뒤집는 손 | 확대 |
| 04 | 12~18초 | 부스 안 아버지, 신호음만 듣는 옆모습 | 축소 |
| 05 | 18~25초 | 수화기를 감싸고 속삭이는 아버지 | 확대 |
| 06 | 25~30초 | 짜증 내며 전화를 받는 아들 | 빠르게 확대 |
| 07 | 30~40초 | 굳어버린 아들의 얼굴 | 아주 천천히 확대 |
| 08 | 40~44초 | 병원 침대, 동전 지갑을 쥔 아버지의 손 | 왼쪽으로 이동 |
| 09 | 44~50초 | 빈 쪽지 클로즈업 | 아주 천천히 확대 |

**01** — 첫 장면, 가장 중요
```
Extreme close-up of an old man's trembling, wrinkled hand inserting a silver coin into the slot of an old public payphone, inside a small glass phone booth on a dark rural Korean road at 9 pm, a single fluorescent light inside the booth, cold blue night outside, condensation on the glass, a frail Korean man in his mid-70s, worn dark brown padded jacket sleeve, cinematic still, photorealistic, Korean drama film look, moody low-key lighting, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no watermark
```

**02**
```
A tired Korean man in his mid-30s, short black hair, white office shirt with loosened navy tie, dark circles under eyes, working late alone at a desk in a dark open-plan office, only his monitor and desk lamp lit, a smartphone vibrating face-up on the desk beside his keyboard, he glances at it without moving, city lights through the window behind, cinematic still, photorealistic, Korean drama film look, moody low-key lighting, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no watermark
```

**03**
```
Close-up of a smartphone lying on an office desk at night, screen glowing with an incoming call, a man's hand in a white shirt cuff reaching to turn the phone face-down, blurred keyboard and coffee cup, cold monitor light, cinematic still, photorealistic, Korean drama film look, moody low-key lighting, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text on screen, no watermark
```
> 휴대폰 화면 글씨는 AI가 틀리기 쉬워서 "no text on screen"으로 비워두었어요. '모르는 번호' 글씨가 꼭 필요하면 말해주세요. 자막으로 얹을 수 있어요.

**04**
```
Side profile of a frail Korean man in his mid-70s, thin face, deep wrinkles, short gray hair, gray stubble, worn dark brown padded jacket, gray knit beanie, standing inside a small glass public phone booth at night, holding an old payphone receiver to his ear, waiting, eyes lowered, single fluorescent light above him, dark empty rural road and a lone streetlight outside, cinematic still, photorealistic, Korean drama film look, moody low-key lighting, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no watermark
```

**05** — 입이 수화기에 가려지게
```
Close-up of a frail Korean man in his mid-70s, deep wrinkles, gray stubble, gray knit beanie, cupping an old payphone receiver with both trembling hands, his mouth hidden behind the receiver, eyes closed and moist, whispering softly, warm fluorescent light on his face, glass booth reflections, cinematic still, photorealistic, Korean drama film look, moody low-key lighting, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no watermark
```

**06** — 입이 보이지 않게 어깨 너머 샷
```
Over-the-shoulder shot from behind a tired Korean man in his mid-30s, white office shirt with loosened navy tie, angrily pressing a smartphone to his ear at his desk in a dark office at night, his face turned away from camera, tense shoulders, monitor glow, cinematic still, photorealistic, Korean drama film look, moody low-key lighting, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no watermark
```

**07**
```
Close-up of a tired Korean man in his mid-30s, short black hair, loosened navy tie, holding a smartphone to his ear, frozen in shock, eyes wide and beginning to fill with tears, mouth closed, the dark office behind him falling out of focus, cold monitor light on one side of his face, cinematic still, photorealistic, Korean drama film look, moody low-key lighting, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no watermark
```

**08**
```
Close-up of a frail elderly Korean man's wrinkled hand resting on a white hospital bed sheet, an IV line taped to the back of his hand, tightly clutching a small worn brown coin purse, a few silver coins visible, soft morning light through hospital blinds, quiet and sad mood, cinematic still, photorealistic, Korean drama film look, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no watermark
```

**09** — 글씨는 자막으로 얹으니 **빈 쪽지**로
```
Top-down close-up of a small folded piece of old lined paper, opened, completely blank, lying on a white hospital bed sheet next to a worn brown coin purse and two silver coins, soft warm light, the center of the paper empty and clean, cinematic still, photorealistic, Korean drama film look, shallow depth of field, 35mm film grain, vertical 9:16 composition, no text, no writing, no watermark
```

## 녹음 대본
파일 이름 그대로 `audio/` 에 넣으면 자막이 녹음 길이에 맞춰 나와요. wav 권장 (mp3도 됨). 앞뒤 무음은 짧게 잘라주세요.

| 파일 이름 | 시작 | 인물 | 대사 | 연기 방향 |
|---|---|---|---|---|
| `01_son_thought.wav` | 5.5초 | 아들 (속마음) | 또 그 번호. 매일 밤 9시. | 지친, 무심한 혼잣말. 낮고 건조하게 |
| `02_father_1.wav` | 18.8초 | 아버지 | 밥은… 먹었냐. | 아주 작게 속삭이듯. "밥은" 뒤에 1초 쉼 |
| `03_father_2.wav` | 22.0초 | 아버지 | 그거면 됐다. | 혼잣말처럼, 살짝 웃음 섞인 떨리는 목소리 |
| `04_son_angry.wav` | 26.0초 | 아들 | 누구세요! | 짜증, 크게 |
| `05_nurse_1.wav` | 31.0초 | 간호사 (전화) | 이 번호로 매일 전화하시던 할아버님이… | 침착하지만 조심스러운 목소리. 전화 음질 느낌 |
| `06_nurse_2.wav` | 36.0초 | 간호사 (전화) | 쓰러지셨어요. | 짧게, 조심스럽게 |

### 효과음·배경음 (있으면 넣고, 없어도 영상은 만들어져요)
| 파일 이름 | 시작 | 소리 |
|---|---|---|
| `sfx_coin.wav` | 0.6초 | 동전이 공중전화에 떨어지는 소리 |
| `sfx_vibrate.wav` | 3.2초 | 책상 위 휴대폰 진동 |
| `sfx_ringback.wav` | 12.8초 | 수화기 너머 "뚜르르" 신호음 |
| `bgm.mp3` | 처음부터 | 잔잔한 피아노. 볼륨 22%로 깔리고 마지막 3초에 줄어듦 |

## 화면 자막 (녹음 없음, 자동으로 들어감)
| 시간 | 자막 | 모양 |
|---|---|---|
| 0.3~3.0초 | 아들은 3년 동안 / 아버지 번호를 차단했다 | 위쪽 큰 흰 글씨 |
| 3.4~5.2초 | 매일 밤 9시 | 위쪽 큰 흰 글씨 |
| 13.0~17.5초 | 뚜르르… 뚜르르… | 아래쪽 회색 작은 글씨 |
| 44.6~49.8초 | 아들 목소리 듣는 값 | 쪽지 위 손글씨 |
| 46.4~49.8초 | 차단할 수 있는 건 / 번호뿐이었다 | 위쪽 명조체 |
