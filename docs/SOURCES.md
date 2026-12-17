# 철당간 앞 · 참고 자료와 출처

[장면 소개로 돌아가기](../README.md)

## 유산의 형태와 글씨

- [국가유산청의 청주 용두사지 철당간 해설](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0000410000000&ccbaCtcd=33&ccbaKdcd=11&menuId=03)을 참고해 안내판에 고려 광종 13년인 962년의 건립 기록과 철통 20개, 아래에서 세 번째 철통에 남은 글을 소개했습니다.
- [한국민족문화대백과사전의 청주 용두사지 철당간](https://encykorea.aks.ac.kr/Article/E0039446)을 참고해 안내 도해에 12.7m를 표시했습니다. 장면에서 철통의 전체 높이는 낮춰진 기단 안쪽의 하단부터 약 12.7m입니다.
- [국사편찬위원회 고려시대 사료의 용두사철당기 판독문](https://db.history.go.kr/goryeo/gskoCompareViewer.do?levelId=gsko_003_0280)에서 표제와 날짜, 주조를 나타내는 구절을 발췌했습니다. 기존 모델에 있던 모의 글자 질감을 교체했습니다. 서체와 배치는 시각화를 위해 조판했으며 실제 명문 전체를 복원한 탁본이 아닙니다.
- 안내판 본문과 단면 도해는 이번 장면을 위해 작성했습니다. 재조판한 [안내판](../source/guide.png)과 [명문 마스크](../source/epigraph.png)를 사용합니다.

## 청주 광장 자료

- **건물 윤곽과 높이**는 국토교통부 GIS건물통합정보를 바탕으로 했습니다. 제작 기록상 [브이월드](https://www.vworld.kr/)의 충청북도 자료를 2026년 12월 9일 기준으로 사용했습니다. 출처를 표시하고, 광장 중심의 상대 좌표로 옮겨 건물 형태를 단순화했습니다. [공공데이터포털의 자료 안내](https://www.data.go.kr/data/15083092/fileData.do)와 [공공누리 제1유형](https://www.kogl.or.kr/info/licenseType1.do)을 참고하세요.
- **도로와 공원**에는 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)의 자료를 사용했습니다. 원자료의 이용 조건은 ODbL입니다. 장면의 바닥과 주변 경관에 맞춰 형태를 편집했습니다. [게임과 시뮬레이션의 표시 지침](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines#Computer_games_and_simulations)도 참고하세요.
- 창호와 상점 내부, 소품은 기존 청주 작업에서 직접 모델링한 요소를 편집했습니다. 간판, 배너, 메뉴, 실내 안내의 상호와 광고는 이 장면을 위해 다시 만들었습니다. 주변 가게의 실제 입점 상태를 안내하지 않습니다.
- 형태와 시점을 맞출 때 참고한 국가유산청·한국관광공사 등의 사진, 현장 사진과 지리정보 원본은 포함하지 않았습니다.

## 나무 형태

소나무 세 종류의 [줄기와 가지 중심선](../source/pines.json)은 기존 청주 프로젝트에서 직접 절차적으로 만든 나무의 좌표를 정리한 것입니다. 이 자료를 바탕으로 [나무 생성기](../tools/treeline.py)에서 가지 굵기, 솔잎, 수피와 바람에 쓰는 값을 새로 만들었습니다. 단풍나무와 상록수의 잎도 [접힌 잎 모양](../tools/leaf_shapes.py)에서 생성합니다.

## 재질과 구현

- 하늘은 [Poly Haven의 Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) HDRI를 사용하고 밝기와 방향을 조정했습니다.
- 기존 모델 재질의 [Poly Haven](https://polyhaven.com/textures) [CC0](https://polyhaven.com/license) 출처 목록은 아래와 같습니다. 실시간 버전은 필요한 일부 맵을 골라 크기를 조절하고 WebP로 변환했습니다.
  - `asphalt_04`, `beige_wall_001`, `brown_brick_02`, `concrete_pavement_02`, `concrete_pavers_02`, `concrete_tile_facade`, `concrete_wall_008`, `factory_brick`, `granite_tile_03`
  - `rust_coarse_01`, `rock_boulder_dry`, `concrete_floor_02`, `pine_bark`, `trident_maple_bark`, `stone_wall_04`, `wood_planks_grey`, `concrete_floor_worn_001`, `grey_roof_tiles`, `corrugated_iron_02`
- `tools/craft.py`는 로컬 청주 모델의 형상 생성 도구인 `plaza_kit.py`를 이 작업에 맞게 정리했습니다. `tools/bounce.cpp`는 앞선 유나기역 작업에서 사용한 간접광 계산 코드를 청주 장면에 적용했습니다.
- 실시간 렌더링은 [Three.js](https://threejs.org/) 0.187.0과 직접 작성한 GLSL 셰이더를 사용합니다. [Three.js MIT 라이선스](../THREE-LICENSE.txt)는 프로젝트와 실행 파일에 포함했습니다.

- 간판의 입체 글자와 인쇄물에는 Noto Sans KR, Noto Serif KR 등을 사용했습니다. [OFL 문답](https://openfontlicense.org/ofl-faq/)과 [Windows 글꼴 사용 안내](https://learn.microsoft.com/en-us/typography/fonts/font-faq)를 참고했습니다. 완성된 글자 모양과 정적 그림을 담았고 글꼴 파일은 배포하지 않습니다.

## 자료를 사용할 때

프로젝트 전체에 일괄 적용되는 별도 오픈소스 라이선스는 없습니다. 각 외부 자료에는 위 이용 조건이 적용됩니다. 저장소 공개와 재사용 허락의 범위는 [GitHub의 라이선스 안내](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)를 참고하세요. 장면이나 영상을 소개할 때는 자료 제공자와 이 문서로 연결되는 출처를 함께 남겨 주세요.

> 청주 용두사지 철당간 앞에서 · 국토교통부 GIS건물통합정보(브이월드) 가공 · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [자료 출처](https://github.com/onlywant-ai/cheongju-cheoldanggan/blob/main/docs/SOURCES.md)
