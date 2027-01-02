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
              <th scope="col" style="width:310px">내가 겪은 현장 문제</th>
              <th scope="col" style="width:260px">추천 해결 기법</th>
              <th scope="col">왜 이걸 써야 할까요?</th>
              <th scope="col" style="width:260px">참고 코드 링크</th>
            </tr>
          </thead>
          <tbody>
            <tr><th scope="row">색깔이 조명 따라 달라짐</th><td><b>HSV 마스킹</b></td><td>RGB는 밝기와 색이 섞여 있지만 HSV는 색상(H)만 분리</td><td>${codeLinkPill('l2', 'hsv_color_masking', 'chapters/ch01_image_color/L2_practice/hsv_color_masking_cli.py')}</td></tr>
            <tr><th scope="row">계기판·문서가 비뚤어짐</th><td><b>4점 Homography</b></td><td>원근 왜곡을 펴서 정면 사각형으로 변환</td><td>${codeLinkPill('l2', 'gauge_rectifier', 'chapters/ch02_geometry_roi/L2_practice/gauge_perspective_rectifier.py')}</td></tr>
            <tr><th scope="row">어둡고 반사 노이즈가 심함</th><td><b>LAB CLAHE + Bilateral</b></td><td>명도(L)만 국소 보정하고 엣지를 살리며 잡음 완화</td><td>${codeLinkPill('l2', 'lowlight_denoiser', 'chapters/ch03_histogram_filter/L2_practice/lowlight_denoiser.py')}</td></tr>
            <tr><th scope="row">스크래치 결함만 따고 싶음</th><td><b>모폴로지 + Contour</b></td><td>잔 잡음을 지우고 면적 조건으로 결함 ROI만 크롭</td><td>${codeLinkPill('l2', 'defect_roi_extractor', 'chapters/ch04_edge_contour_video/L2_practice/defect_roi_extractor.py')}</td></tr>
            <tr><th scope="row">COCO를 YOLO로 학습해야 함</th><td><b>좌표 변환 + EDA 진단</b></td><td><code>cx,cy,w,h</code> 정규화와 누락·이탈 박스 사전 차단</td><td>${codeLinkPill('l2', 'coco_to_yolo', 'chapters/ch05_dataset_format_eda/L2_practice/coco_to_yolo_converter.py')}</td></tr>
            <tr><th scope="row">증강했더니 박스가 엉뚱한 곳에 감</th><td><b>AlbumentationsX 동기화</b></td><td>이미지·BBox 동시 변환 및 <code>min_visibility</code> 필터</td><td>${codeLinkPill('l2', 'bbox_sync_aug', 'chapters/ch06_augmentation_pipeline/L2_practice/bbox_sync_augmentor.py')}</td></tr>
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
            <tr><th scope="col" style="width:190px">과정</th><th scope="col" style="width:320px">저장소명</th><th scope="col">핵심 학습 내용</th><th scope="col" style="width:240px">GitHub 링크</th></tr>
          </thead>
          <tbody>
            <tr><th scope="row">이미지 전처리</th><td><b>learn_cv_preprocessing</b></td><td>OpenCV 색공간·기하·필터·컨투어·포맷 EDA·증강 (현재)</td><td><a class="code-link-pill l2" href="https://github.com/yojulab/learn_cv_preprocessing" target="_blank" rel="noopener noreferrer">📂 현재 저장소 ↗</a></td></tr>
            <tr><th scope="row">딥러닝 기초 · CNN</th><td><b>learn_dl_cnn_core</b></td><td>퍼셉트론·역전파·PyTorch MNIST·CNN·Grad-CAM</td><td><a class="code-link-pill py" href="https://github.com/yojulab/learn_dl_cnn_core" target="_blank" rel="noopener noreferrer">📂 저장소 이동 ↗</a></td></tr>
            <tr><th scope="row">탐지 · 트래킹</th><td><b>learn_detection_tracking</b></td><td>ResNet/ViT 전이학습·IoU/NMS/mAP·YOLO·SORT/ByteTrack</td><td><a class="code-link-pill py" href="https://github.com/yojulab/learn_detection_tracking" target="_blank" rel="noopener noreferrer">📂 저장소 이동 ↗</a></td></tr>
            <tr><th scope="row">경량화 · 서빙</th><td><b>learn_optimization_mlops</b></td><td>Optimizer·AMP·프루닝·양자화·ONNX·FastAPI 서빙</td><td><a class="code-link-pill ipynb" href="https://github.com/yojulab/learn_optimization_mlops" target="_blank" rel="noopener noreferrer">📂 저장소 이동 ↗</a></td></tr>
          </tbody>
        </table>
      </div>`;
      A(tblCard, 'up', 0.16, { dur: 0.42 });

      abbr(el, [['CNN', 'Convolutional Neural Network'], ['ONNX', 'Open Neural Network Exchange'], ['AMP', 'Automatic Mixed Precision']]);
    },
  });
})();
