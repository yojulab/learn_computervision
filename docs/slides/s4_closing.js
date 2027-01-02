(function () {
  const { title, card, abbr, codeLinkPill, diagramCard } = UI;

  DECK.slide({
    id: 'closing-decision-matrix',
    part: 'closing',
    chap: '실전 치트시트',
    theme: 'paper',
    title: '초급자 실전 문제 해결 치트시트 (상황별 추천 기법 & 코드 링크)',
    notes: '실무에서 막혔을 때 "증상 → 원인 → 추천 기법 → 바로 열기 코드" 순서로 찾아볼 수 있는 한 장짜리 의사결정 표입니다.',
    build(el, A) {
      const T = title(el, 'CLOSING · QUICK CHEATSHEET', '현장 문제 만났을 때 바로 찾는 <span class="hl">전처리 치트시트</span>', { y: 46 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const c = card(el, { x: 100, y: 196, w: 1720, h: 705, pad: 22 });
      c.innerHTML = `<div class="table-wrapper" tabindex="0" role="region" aria-label="상황별 전처리 기법 치트시트 표">
        <table class="tbl tbl-sm">
          <thead>
            <tr>
              <th scope="col" style="width:310px">현장 문제 · 업무 예시</th>
              <th scope="col" style="width:240px">추천 해결 기법</th>
              <th scope="col">해결 원리 &amp; 남은 한계(주의점)</th>
              <th scope="col" style="width:250px">참고 코드 링크</th>
            </tr>
          </thead>
          <tbody>
            <tr><th scope="row">조명 따라 색이 변함 (부품 선별)</th><td><b>HSV 마스킹</b></td><td>H 채널 분리로 조명 혼재 해결 (저채도 반사광은 S/V 튜닝 필요)</td><td>${codeLinkPill('l2', 'hsv_color_masking', 'chapters/ch01_image_color/L2_practice/hsv_color_masking_cli.py')}</td></tr>
            <tr><th scope="row">계기판·송장이 비뚤어짐 (OCR)</th><td><b>4점 Homography</b></td><td>원근 사다리꼴 정면 복원 (꼭짓점 순서·곡면 왜곡 주의)</td><td>${codeLinkPill('l2', 'gauge_rectifier', 'chapters/ch02_geometry_roi/L2_practice/gauge_perspective_rectifier.py')}</td></tr>
            <tr><th scope="row">어둡고 반사 노이즈 심함 (라인)</th><td><b>LAB CLAHE + Bilateral</b></td><td>HE 과포화·엣지 뭉개짐 해결 (고해상도 실시간 연산 비용 주의)</td><td>${codeLinkPill('l2', 'lowlight_denoiser', 'chapters/ch03_histogram_filter/L2_practice/lowlight_denoiser.py')}</td></tr>
            <tr><th scope="row">스크래치 결함만 추출 (PCB/금속)</th><td><b>모폴로지 + Contour</b></td><td>노이즈 제거 후 좌표화 (복잡 텍스처 오탐은 모델과 결합)</td><td>${codeLinkPill('l2', 'defect_roi_extractor', 'chapters/ch04_edge_contour_video/L2_practice/defect_roi_extractor.py')}</td></tr>
            <tr><th scope="row">COCO→YOLO 변환·오류 (탐지)</th><td><b>좌표 변환 + EDA 진단</b></td><td>규격 통합·누락/이탈 사전 차단 (오분류는 사람 검수 필수)</td><td>${codeLinkPill('l2', 'coco_to_yolo', 'chapters/ch05_dataset_format_eda/L2_practice/coco_to_yolo_converter.py')}</td></tr>
            <tr><th scope="row">증강 후 박스 밀림 (소량 결함)</th><td><b>AlbumentationsX 동기화</b></td><td>이미지·BBox 동시 변환·잘림 제거 (의미 파괴 변환 배제)</td><td>${codeLinkPill('l2', 'bbox_sync_aug', 'chapters/ch06_augmentation_pipeline/L2_practice/bbox_sync_augmentor.py')}</td></tr>
          </tbody>
        </table>
      </div>`;
      A(c, 'up', 0.12, { dur: 0.42 });

      abbr(el, [['ROI', 'Region of Interest'], ['EDA', 'Exploratory Data Analysis'], ['BBox', 'Bounding Box']]);
    },
  });

  DECK.slide({
    id: 'closing-next-steps',
    part: 'closing',
    chap: '다음 학습 로드맵',
    theme: 'night',
    dots: true,
    title: '완주 요약 & 다음 학습 로드맵 (이미지 전처리 → 딥러닝 기초 · CNN → 탐지 · 트래킹 → 경량화 · 서빙)',
    notes: '이미지 전처리(learn_cv_preprocessing)에서 만든 깨끗한 텐서와 라벨이 딥러닝 기초 · CNN(learn_dl_cnn_core), 탐지 · 트래킹(learn_detection_tracking), 경량화 · 서빙(learn_optimization_mlops)으로 어떻게 이어지는지 안내합니다.',
    build(el, A) {
      const T = title(el, 'CLOSING · NEXT LEARNING ROADMAP', '깨끗한 데이터를 만들었으니, 이제 <span class="hl">모델링·탐지·서빙</span>으로', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const diag = diagramCard(el, {
        x: 100, y: 202, w: 1720, h: 268, pad: 20,
        title: 'Part 2 AI 비전 시리즈 전체 로드맵',
        svg: UI.chainSvg([
          { badge: '현재 완주', title: '이미지 전처리', sub: 'learn_cv_preprocessing', tone: 'green' },
          { badge: 'NEXT 1', title: '딥러닝 기초 · CNN', sub: 'learn_dl_cnn_core', tone: 'blue' },
          { badge: 'NEXT 2', title: '탐지 · 트래킹', sub: 'learn_detection_tracking', tone: 'violet' },
          { badge: 'NEXT 3', title: '경량화 · 서빙', sub: 'learn_optimization_mlops', tone: 'amber' },
        ], { dark: true, boxH: 118, gap: 62 }),
        boxH: 188,
      });
      A(diag, 'up', 0.08, { dur: 0.4 });

      const tblCard = card(el, { x: 100, y: 492, w: 1720, h: 408, pad: 24 });
      tblCard.innerHTML = `<div class="table-wrapper" tabindex="0" role="region" aria-label="다음 학습 저장소 로드맵 표">
        <table class="tbl">
          <thead>
            <tr><th scope="col" style="width:190px">과정</th><th scope="col" style="width:300px">저장소명</th><th scope="col">본 과정의 한계 → 다음 과정에서 해결하는 점</th><th scope="col" style="width:230px">GitHub 링크</th></tr>
          </thead>
          <tbody>
            <tr><th scope="row">이미지 전처리</th><td><b>learn_cv_preprocessing</b></td><td>규칙 기반 전처리·라벨 EDA·증강 텐서 완성 (모델 학습 미포함)</td><td><a class="code-link-pill l2" href="https://github.com/yojulab/learn_cv_preprocessing" target="_blank" rel="noopener noreferrer">📂 현재 저장소 ↗</a></td></tr>
            <tr><th scope="row">딥러닝 기초 · CNN</th><td><b>learn_dl_cnn_core</b></td><td>규칙 기반의 복잡 결함 한계 → CNN 특징 학습·Grad-CAM으로 해결</td><td><a class="code-link-pill py" href="https://github.com/yojulab/learn_dl_cnn_core" target="_blank" rel="noopener noreferrer">📂 저장소 이동 ↗</a></td></tr>
            <tr><th scope="row">탐지 · 트래킹</th><td><b>learn_detection_tracking</b></td><td>단일 분류 한계 → YOLO 다중 탐지·mAP 평가·ByteTrack 추적</td><td><a class="code-link-pill py" href="https://github.com/yojulab/learn_detection_tracking" target="_blank" rel="noopener noreferrer">📂 저장소 이동 ↗</a></td></tr>
            <tr><th scope="row">경량화 · 서빙</th><td><b>learn_optimization_mlops</b></td><td>느린 추론/배포 한계 → AMP·양자화·ONNX·FastAPI 서빙</td><td><a class="code-link-pill ipynb" href="https://github.com/yojulab/learn_optimization_mlops" target="_blank" rel="noopener noreferrer">📂 저장소 이동 ↗</a></td></tr>
          </tbody>
        </table>
      </div>`;
      A(tblCard, 'up', 0.16, { dur: 0.42 });

      abbr(el, [['CNN', 'Convolutional Neural Network'], ['ONNX', 'Open Neural Network Exchange'], ['AMP', 'Automatic Mixed Precision']]);
    },
  });
})();
