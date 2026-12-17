# 청주 철당간을 링크 하나로 걷게 만든 방법

[해가 비치는 광장](https://onlywant-ai.github.io/cheongju-cheoldanggan/) · [돌담 너머 소나무](https://onlywant-ai.github.io/cheongju-cheoldanggan/?view=13&time=13:45) · [밤 풍경](https://onlywant-ai.github.io/cheongju-cheoldanggan/?view=12&time=23:15) · [제작 노트](MAKING.md)

접속하면 조작 표시가 숨겨진 채 오후 2시부터 시간이 흐릅니다. 화면을 누르거나 키를 누르면 오른쪽 위에 시계가 나타납니다. 화면 왼쪽의 건물 쪽으로 몇 걸음 걸어 보세요. 가까운 벤치가 뒤편 상가보다 빠르게 움직입니다. 화면은 키를 누를 때마다 같은 3D 공간을 새로운 카메라 위치에서 그린 결과입니다. GitHub Pages가 실행에 필요한 파일을 보내고, 방문자의 브라우저가 Three.js와 WebGL 2로 이 작업을 합니다.

## 1. 내 컴퓨터에서 똑같이 실행하기

배포된 장면 데이터가 저장소에 있습니다. 빌드에는 Node.js와 npm을 쓰고, 자동 점검에는 설치된 Chrome을 씁니다. 여기서는 Node.js 22.16으로 확인했습니다. 아래 명령은 PowerShell용입니다.

```powershell
git clone https://github.com/onlywant-ai/cheongju-cheoldanggan.git
Set-Location cheongju-cheoldanggan
npm.cmd ci
npm.cmd run build
npm.cmd test
npm.cmd run test:pages
```

- 다운로드용 결과물은 `outputs/Cheoldanggan.html`입니다. 더블클릭해서 열 수 있습니다.
- 웹용 결과물은 저장소 맨 위의 `index.html`입니다. 아래처럼 프로젝트 폴더에서 로컬 서버를 시작한 뒤 브라우저에서 `http://127.0.0.1:8000/`를 엽니다. 확인이 끝나면 터미널에서 Ctrl+C로 종료합니다. 이 예시에는 Python이 필요합니다.

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

빌드 없이 바로 둘러보려면 [릴리스](https://github.com/onlywant-ai/cheongju-cheoldanggan/releases/latest)의 `Cheoldanggan.html`을 받아도 됩니다.

## 2. 웹이 장면을 불러오는 과정

[빌드 스크립트](../tools/bundle.mjs)는 esbuild로 화면 코드와 Three.js를 묶습니다. 웹용 HTML에는 장면 파일의 상대 경로, 바이트 크기, 내용으로 계산한 버전 값이 들어갑니다. 다운로드용 HTML에는 똑같은 데이터가 Base64로 들어갑니다.

| 웹용 HTML이 요청하는 경로 | 쓰임 |
|---|---|
| `source/arrival-day.webp` 또는 `source/arrival-night.webp` | [시작 코드](../src/arrival.js)가 게임 시각을 읽어 먼저 요청하는 사진 한 장 |
| `assets/city.bin` | 광장과 건물의 꼭짓점, 표면 방향, 재질 값, 잎의 위치와 방향 |
| `assets/surfaces.bin` | 돌바닥과 주철, 상점 간판 등 표면 이미지 |
| `source/cloud.hdr` | 움직이는 하늘과 반사에 쓰는 밝기 정보 |
| `assets/bounce.bin` | 아침의 간접광 |
| `assets/sunpath.bin` | 한낮, 오후, 직사광이 없는 하늘의 간접광 |

첫 HTML 안에는 로딩 화면의 서체 윤곽과 은행잎 모양, 배치 규칙, 시작 시각을 읽는 코드가 들어 있습니다. 06시부터 18시 전에는 기둥을 올려다본 사진을, 그 외에는 명문 사진을 엽니다. 웹은 선택한 한 장만 요청하고 오프라인 HTML은 두 장을 모두 내장합니다. 로딩 화면 아래에는 [사진 출처](SOURCES.md)를 표시합니다. 광장에 들어간 다음 화면 아래에서 장소 이름을 누르면 시점 목록 끝에 건물과 지도 자료의 출처가 나옵니다.

[읽기 코드](../src/read.js)는 장면 파일 다섯 개를 동시에 요청합니다. 맨 처음에는 전체 파일 크기에 대한 수신 바이트 비율로, 그다음에는 모형과 표면을 읽은 비율로 막대를 움직입니다. 80%부터는 [렌더러](../src/engine.js)가 조명과 반사, 첫 장면을 준비합니다. 실제로 첫 장면을 그리면 100%가 됩니다. 운영체제에서 동작 줄이기를 선택하면 낙엽과 화면 전환 효과는 건너뜁니다.

이미지와 장면 데이터 주소에는 각 파일의 SHA-256 앞 12글자를 붙입니다. 파일이 바뀌면 요청 주소가 바뀝니다. 사진을 받지 못해도 광장은 열리며, 장면 파일을 받지 못하면 같은 주소로 다시 시도할 수 있습니다.

## 3. 입체감을 만들고 걸을 수 있게 하기

1. **좌표를 맞춥니다.** [추출 코드](../tools/extract.py)에서 Blender의 위쪽 축 Z를 웹 좌표의 Y로 바꿉니다. 점 `(x, y, z)`는 `(x, z, -y)`가 됩니다. 카메라가 바라보는 방향도 같은 좌표 기준을 씁니다.
2. **길을 정합니다.** [보행 검사](../tools/bake_input.py)는 기단과 자전거, 벽 등을 5cm 격자에 표시하고 반지름 25cm를 확보할 수 있는 영역 중 시작점과 이어진 부분을 남깁니다. [이동 코드](../src/walk.js)는 매번 이동하기 전에 이 범위를 확인합니다. 나무가 보이는 곳까지 모두 걸어갈 수 있는 구조는 아닙니다.
3. **조명 계산을 나눕니다.** 네 종류의 간접광은 0.5m 간격의 93,879개 지점에서 미리 계산합니다. [해와 달](../src/day.js)이 움직일 때는 현재 시각에 가까운 빛을 섞습니다. 움직이는 그림자와 [바람](../src/wind.glsl)은 매 프레임 처리합니다.
4. **잎을 여러 번 그립니다.** [나무 생성 코드](../tools/treeline.py)에서 가지의 끝까지 잔가지를 만들고 거기에 잎을 붙였습니다. 웹에서는 단풍잎, 넓은 잎, 바늘잎의 접힌 모양을 여러 위치에서 재사용합니다. [모형 압축 코드](../tools/pack_geo.py)는 편집해서 형태가 달라진 잎을 일반 메시로 저장할 수 있습니다. [렌더링 코드](../src/engine.js)는 그림자에도 같은 변형을 적용합니다.

카메라와 화면만 고치면 다시 `npm.cmd run build`를 실행합니다. 나무를 옮기거나 건물 모형을 바꾸면 [같은 버전의 Blender 파일](https://github.com/onlywant-ai/cheongju-cheoldanggan/releases/download/v2.2.1/Cheoldanggan.blend)을 받아 `outputs/Cheoldanggan.blend`로 편집하고 저장한 뒤 `npm.cmd run rebuild`를 실행합니다. Blender 4.5, Python 3.11 이상과 NumPy·OpenCV, FFmpeg와 OpenMP를 지원하는 C++ 컴파일러가 필요합니다. 처음부터 새 공간을 만들 때는 추출기의 물체 분류, 조명, 보행 범위와 카메라까지 그 공간에 맞춰 바꿔야 합니다.

### 내려받은 Blender 파일에서 다시 만들기

이 프로젝트에서는 Blender 4.5 LTS와 Visual Studio의 C++ 빌드 도구를 썼습니다. 도구가 PATH에 없으면 PowerShell에서 환경 변수 `BLENDER`와 `PYTHON`에 각각 실행 파일의 경로를 지정합니다. FFmpeg와 ffprobe는 PATH에 있어야 합니다. 아래 명령은 프로젝트 루트에서 실행합니다.

```powershell
python -m pip install numpy opencv-python
npm.cmd run study
npm.cmd run rebuild
npm.cmd test
npm.cmd run photos
npm.cmd run day
```

- `study`는 두 장면과 내장 텍스처, 식물의 움직임, 등기구 방향과 간격을 검사합니다. `rebuild`는 형상과 질감을 추출하고 조명과 보행 영역을 계산한 뒤 HTML을 만듭니다.
- `photos`는 4K PNG와 미리보기 한 장을 만듭니다. `day`는 Chrome의 WebCodecs와 WebGL 2, FFmpeg로 하루를 24초 영상으로 기록합니다. 출력물은 `outputs/`에, 웹에서 재생할 같은 영상은 `media/day.mp4`에 저장됩니다.
- `npm.cmd run art`로 상점 그래픽 다섯 장을 `.work/prints/`에 그릴 수 있습니다. Noto Sans KR과 Noto Serif KR을 설치한 환경에서 제작했습니다. 편집했다면 Blender에서 해당 이미지를 교체하고 파일에 패킹한 뒤 다시 빌드합니다.
- 광장 형상과 나무 생성 스크립트는 제작 과정의 참고 자료입니다. 배포된 Blender 파일에는 모든 모델과 질감이 이미 들어 있습니다. 공개본의 빌드는 이 파일에서 시작합니다.
- `npm.cmd run kit`는 배포 목록에 지정한 소스와 실행 파일, 편집 원본, 전경과 영상을 ZIP으로 묶고 각 파일의 해시를 대조합니다.

## 4. 다른 프로젝트를 GitHub Pages로 공개하기

철당간은 작업 중인 여러 프로젝트를 분리한 후 이 장면의 배포 파일과 소스만 독립 저장소에 넣었습니다. 현재 게시 위치는 `main` 브랜치의 루트입니다.

1. 새 저장소에 넣을 파일을 별도 폴더에서 검토합니다. 공개 권한이 있는 자료인지, 개인 경로·토큰·임시 작업물이 빠져 있는지 확인합니다. 이 프로젝트의 [제외 목록](../.gitignore)과 [출처 기록](SOURCES.md)을 참고하세요.
2. 웹용 파일을 빌드한 상태에서 루트에 `index.html`, `.nojekyll`을 두고 사진 두 장과 장면 데이터의 상대 경로를 유지합니다. 이미 연결된 저장소에서는 변경된 소스와 빌드 결과를 같은 커밋에 담아 푸시합니다. 새 저장소를 만들 때는 [GitHub CLI의 저장소 만들기 안내](https://cli.github.com/manual/gh_repo_create)를 참고하세요.
3. 저장소의 **Settings → Pages → Build and deployment**에서 **Deploy from a branch**를 고릅니다. 게시할 브랜치 **main**과 폴더 **/ (root)** 를 지정해 저장합니다. [GitHub의 게시 원본 설정](https://docs.github.com/ko/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
4. 배포가 완료되면 **Visit site**에서 주소를 확인합니다. 기본 프로젝트 주소의 예시는 `https://계정.github.io/저장소이름/`입니다. 다른 프로젝트에 이 점검기를 쓸 때는 [check-pages.mjs](../tools/check-pages.mjs)의 저장소 이름과 계정, 기대하는 장면 이름도 맞춥니다.
5. 큰 편집 원본과 영상을 [GitHub 릴리스](https://docs.github.com/ko/repositories/releasing-projects-on-github/about-releases)에 따로 올립니다. 이전 결과와 비교할 수 있게 버전마다 파일과 SHA-256 목록을 보관합니다.

이 프로젝트에서 게시 위치와 최신 빌드 상태를 확인하고 공개 페이지를 검사하는 명령입니다. GitHub CLI에 로그인한 상태에서 사용합니다.

```powershell
gh api repos/onlywant-ai/cheongju-cheoldanggan/pages --jq '.source'
gh api repos/onlywant-ai/cheongju-cheoldanggan/pages/builds/latest --jq '.status'
node tools/check-pages.mjs public
```

## 5. 장면을 링크로 공유하기

[주소를 처리하는 코드](../src/main.js)에서 `view`는 시점 번호, `time`은 24시간제 시각, `compare`는 비교 항목 번호입니다. `time`을 지정하면 그 시각부터 시간이 흐릅니다. 지정하지 않으면 오후 2시에 시작합니다. 제작 비교에서도 시계가 계속 움직입니다. 시계에서 새 시간대를 고르면 그 시각부터 재생되고, `Y`로 시간을 멈추거나 다시 재생할 수 있습니다.

- [가게 앞 향나무, 오전 9시 35분](https://onlywant-ai.github.io/cheongju-cheoldanggan/?view=15&time=09:35)
- [난간의 그림자 비교](https://onlywant-ai.github.io/cheongju-cheoldanggan/?view=2&compare=1)
- [화면 조작부를 숨긴 소나무](https://onlywant-ai.github.io/cheongju-cheoldanggan/?view=13&time=13:45&clean)

공개 후 첫 화면만 뜨면 개발자 도구의 네트워크 탭에서 사진 한 장과 장면 데이터 다섯 개의 경로와 응답 상태를 먼저 봅니다. 프로젝트 주소에서 `/assets/`처럼 맨 앞에 슬래시를 쓰면 계정의 최상위 주소로 요청됩니다. 파일 이름의 대소문자가 맞는지, 수정한 코드와 웹용 HTML을 함께 올렸는지도 점검합니다.
