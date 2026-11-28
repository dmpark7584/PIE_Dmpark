# PIE_Dmpark — 감동 사연 쇼츠 제작

## 폴더
- `ideas/` — 시나리오 모음과 형식 정리 (`format.md`)
- `shorts/<번호_이름>/` — 쇼츠 한 편
  - `production.md` — 이미지 프롬프트, 녹음 대본, 자막 표
  - `timeline.json` — 장면 시간, 움직임, 자막, 소리 위치
  - `images/`, `audio/` — 원본 파일을 넣는 곳 (저장소에는 안 올라감)
  - `output/` — 완성 영상과 자막 (저장소에는 안 올라감)
- `tools/build_short.py` — 이미지 + 소리 + 자막을 9:16 영상으로 조립
- `assets/fonts/` — 자막용 나눔 글꼴 (OFL 라이선스)

## 영상 만들기
필요한 것: Python 3, Pillow, ffmpeg

```bash
python3 tools/build_short.py shorts/01_payphone-father                 # 완성본 1080x1920
python3 tools/build_short.py shorts/01_payphone-father --preview       # 빠른 시험본 540x960
python3 tools/build_short.py shorts/01_payphone-father --placeholders  # 이미지가 없으면 임시 이미지로
```

움직임 종류(`motion`): `zoom_in`, `zoom_in_slow`, `zoom_in_fast`, `zoom_out`, `pan_left`, `pan_right`, `pan_up`, `pan_down`, `hold`
자막 모양(`style`): `caption`(위쪽 큰 글씨), `dialogue`(대사), `thought`(속마음), `phone`(전화 목소리), `sfx`(효과음 글씨), `note`(손글씨), `ending`(마지막 명조체)
