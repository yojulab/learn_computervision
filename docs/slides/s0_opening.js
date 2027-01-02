(function () {
  const { h } = DECK;
  const { title, card, chip, abbr, codeLinkPill, diagramCard } = UI;

  DECK.slide({
    id: 'cover',
    part: 'opening',
    chap: '과정 표지',
    theme: 'night',
    dots: true,
    noChrome: true,
    title: 'Book 2. 이미지 전처리 & 컴퓨터 비전 기초 (3 Parts · 6 Chapters)',
    notes: '메인 강의 웹 PPT 표지입니다. 좌우 방향키/Space로 이동하며 O키로 전체 목차를 열 수 있습니다. 연습문제와 긴 코드는 제외하고 GitHub 링크로 연결했습니다.',
    build(el, A) {
      const tag = h('div', 'row abs', el);
      tag.style.cssText = 'left:110px;top:92px;gap:12px;flex-wrap:wrap';
      chip(tag, '3 Parts · 6 Chapters (32 Slides)', { bg: 'rgba(75,227,166,.16)', fg: '#4BE3A6' });
      chip(tag, 'OpenCV · NumPy · Albumentations', { bg: 'rgba(47,107,255,.22)', fg: '#9DBBFF' });
      chip(tag, '초급자 맞춤 · 다이어그램 & 표 중심', { bg: 'rgba(124,92,255,.22)', fg: '#C7B8FF' });
      A(tag, 'fade', 0, { dur: 0.4 });

      const qrBox = h('div', 'row abs', el);
      qrBox.style.cssText = 'right:110px;top:170px;gap:18px';
      qrBox.innerHTML = `<a class="qr-slide-card" href="https://www.linkedin.com/in/oh-sanghun-5a5b11b9/" target="_blank" rel="noopener noreferrer">
          <img src="assets/qr_linkedin.svg" alt="LinkedIn QR 코드"><span>LinkedIn</span>
        </a>
        <a class="qr-slide-card" href="https://www.facebook.com/otter.oh" target="_blank" rel="noopener noreferrer">
          <img src="assets/qr_facebook.svg" alt="Facebook QR 코드"><span>Facebook</span>
        </a>`;
      A(qrBox, 'fade', 0.2, { dur: 0.42 });

      const hero = h('div', 'abs', el);
      hero.style.cssText = 'left:110px;top:215px;width:1280px';
      h('h1', 'h1', hero, '이미지 전처리 &amp; 컴퓨터 비전 기초:<br><span class="hl">숫자 격자에서 학습용 텐서까지</span>').style.cssText = 'font-size:58px;line-height:1.2';
      h('div', 'b1', hero, '스마트 제조 부품 외관 · 기울어진 계기판 · 저조도 CCTV를 예제로 배우는 <b>Part 1(색공간·기하)</b> · <b>Part 2(명암·필터·엣지·비디오)</b> · <b>Part 3(포맷·EDA·증강)</b>').style.cssText = 'margin-top:26px;color:#AEB8D3;font-size:25px;line-height:1.58';
      A(hero, 'up', 0.12, { dur: 0.48 });

      const infoCard = card(el, { x: 110, y: 635, w: 1700, h: 270, pad: 28 });
      infoCard.innerHTML = `
        <div class="row" style="justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap">
          <div class="h4">빠른 시작 가이드 &amp; 저장소 핵심 링크</div>
          <div class="link-group">
            ${codeLinkPill('doc', '저장소 README', 'README.md')}
            ${codeLinkPill('doc', 'Docker 가이드', 'dockers/README.md')}
            ${codeLinkPill('py', '샘플 데이터 생성기', 'data/generate_samples.py')}
            ${codeLinkPill('doc', '전체 교안 허브', 'docs/README.md')}
          </div>
        </div>
        <div class="mini-card-grid" style="grid-template-columns:repeat(3,1fr);margin-top:20px">
          <div class="mini-card"><strong>1. 연습문제 대신 직관 이해</strong><span>다이어그램과 비교표로 "왜 이 기법을 쓰는지" 먼저 파악합니다.</span></div>
          <div class="mini-card"><strong>2. 코드는 GitHub 링크로 열기</strong><span>각 챕터 마지막 장에서 <code>.ipynb</code> / <code>.py</code> 파일을 새 탭으로 바로 엽니다.</span></div>
          <div class="mini-card"><strong>3. 키보드 단축키</strong><span><code>→/Space</code> 다음 · <code>←</code> 이전 · <code>O</code> 전체 목차 · <code>P</code> 발표자 창</span></div>
        </div>`;
      A(infoCard, 'up', 0.25, { dur: 0.45 });

      abbr(el, [['EDA', 'Exploratory Data Analysis'], ['ROI', 'Region of Interest'], ['BBox', 'Bounding Box']], { noChrome: true });
    },
  });

  DECK.slide({
    id: 'e2e-architecture',
    part: 'opening',
    chap: '전체 파이프라인 지도',
    theme: 'white',
    title: '전체 아키텍처: 원본 사진이 AI 학습 텐서가 되기까지 (3 Parts)',
    notes: '원본 이미지나 동영상이 Part 1, 2, 3을 거치며 어떻게 정제·검증·텐서화되는지 한 장으로 조망합니다.',
    build(el, A) {
      const T = title(el, 'SYSTEM OVERVIEW · END-TO-END PIPELINE', '원본 이미지가 <span class="hb">AI 학습 텐서</span>가 되기까지 (3 Parts)', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const diag = diagramCard(el, {
        x: 100, y: 202, w: 1720, h: 276, pad: 20,
        title: 'Part 1 → Part 2 → Part 3 데이터 변환 흐름',
        svg: UI.chainSvg([
          { badge: 'INPUT', title: '원본 사진 · CCTV', sub: 'JPG / PNG / MP4', tone: 'slate' },
          { badge: 'PART 1', title: '색공간·기하 정규화', sub: 'Ch.01 ~ Ch.02', tone: 'blue' },
          { badge: 'PART 2', title: '명암·노이즈·엣지·ROI', sub: 'Ch.03 ~ Ch.04', tone: 'amber' },
          { badge: 'PART 3', title: '라벨 EDA·동기화 증강', sub: 'Ch.05 ~ Ch.06', tone: 'violet' },
          { badge: 'OUTPUT', title: '학습용 float32 텐서', sub: '(B, 3, H, W) + 검증 라벨', tone: 'green' },
        ], { boxH: 118, gap: 50 }),
        boxH: 196,
      });
      A(diag, 'up', 0.08, { dur: 0.4 });

      const tblCard = card(el, { x: 100, y: 498, w: 1720, h: 402, pad: 24 });
      tblCard.innerHTML = `<div class="table-wrapper" tabindex="0" role="region" aria-label="파트별 입출력 데이터 변화 표">
        <table class="tbl">
          <thead>
            <tr><th scope="col" style="width:170px">파트</th><th scope="col" style="width:220px">챕터</th><th scope="col">입력 상태</th><th scope="col">핵심 처리</th><th scope="col">출력 결과</th></tr>
          </thead>
          <tbody>
            <tr><th scope="row">Part 1</th><td>Ch.01 · Ch.02</td><td>기울어지고 BGR로 읽힌 원본</td><td>색공간 분리 · 보간법 리사이즈 · 원근 보정</td><td>정면·규격화된 RGB/HSV 이미지</td></tr>
            <tr><th scope="row">Part 2</th><td>Ch.03 · Ch.04</td><td>저조도 · 반사 · 노이즈 · 연속 영상</td><td>CLAHE · 노이즈 필터 · 이진화 · 컨투어 · 스레드 큐</td><td>선명한 결함 후보 ROI &amp; 프레임</td></tr>
            <tr><th scope="row">Part 3</th><td>Ch.05 · Ch.06</td><td>서로 다른 라벨(VOC/COCO/YOLO)</td><td>포맷 통일 · 4대 결함 EDA · BBox 동기화 증강</td><td>검증된 라벨 &amp; NCHW 정규화 텐서</td></tr>
          </tbody>
        </table>
      </div>`;
      A(tblCard, 'up', 0.18, { dur: 0.42 });

      abbr(el, [['CLAHE', 'Contrast Limited Adaptive Histogram Equalization'], ['NCHW', 'Batch-Channel-Height-Width (PyTorch 텐서 순서)']]);
    },
  });

  DECK.slide({
    id: 'master-curriculum',
    part: 'opening',
    chap: '3 Parts · 6 Chapters 편성표',
    theme: 'paper',
    title: '3 Parts · 6 Chapters 마스터 편성표 & GitHub 바로가기',
    notes: '각 챕터의 슬라이드 위치, 시각화 대시보드, GitHub 교안/코드 폴더를 한 표로 제공합니다.',
    build(el, A) {
      const T = title(el, 'CURRICULUM MAP · 3 PARTS · 6 CHAPTERS', '한눈에 보는 <span class="hl">6개 챕터</span> 마스터 편성표', { y: 46 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const c = card(el, { x: 100, y: 196, w: 1720, h: 700, pad: 22 });
      c.innerHTML = `<div class="table-wrapper" tabindex="0" role="region" aria-label="6개 챕터 마스터 편성표">
        <table class="tbl tbl-sm">
          <thead>
            <tr>
              <th scope="col" style="width:120px">Part</th>
              <th scope="col" style="width:240px">챕터</th>
              <th scope="col">초급자 핵심 개념</th>
              <th scope="col" style="width:260px">제조·비전 적용 사례</th>
              <th scope="col" style="width:300px">바로가기</th>
            </tr>
          </thead>
          <tbody>
            <tr><th scope="row">Part 1</th><td><b>Ch.01</b> 영상 구조와 색공간</td><td>HWC/CHW, BGR↔RGB, Gray, HSV, LAB</td><td>반사 공정 컬러 부품 분리</td><td><div class="link-group">${codeLinkPill('doc', '교안', 'docs/ch01_image_color.md')}${codeLinkPill('ipynb', '코드', 'chapters/ch01_image_color', true)}</div></td></tr>
            <tr><th scope="row">Part 1</th><td><b>Ch.02</b> 기하 변환과 ROI</td><td>Resize 보간법, Letterbox, Affine, Homography</td><td>기울어진 계기판 정면 보정</td><td><div class="link-group">${codeLinkPill('doc', '교안', 'docs/ch02_geometry_roi.md')}${codeLinkPill('ipynb', '코드', 'chapters/ch02_geometry_roi', true)}</div></td></tr>
            <tr><th scope="row">Part 2</th><td><b>Ch.03</b> 히스토그램·필터·이진화</td><td>HE vs CLAHE, Gaussian/Median/Bilateral, Otsu</td><td>저조도 부품 노이즈 제거</td><td><div class="link-group">${codeLinkPill('doc', '교안', 'docs/ch03_histogram_filter.md')}${codeLinkPill('ipynb', '코드', 'chapters/ch03_histogram_filter', true)}</div></td></tr>
            <tr><th scope="row">Part 2</th><td><b>Ch.04</b> 엣지·모폴로지·비디오</td><td>Sobel/Canny, 열기/닫기, Contour, 멀티스레드 큐</td><td>스크래치 ROI · CCTV 리더</td><td><div class="link-group">${codeLinkPill('doc', '교안', 'docs/ch04_edge_contour_video.md')}${codeLinkPill('ipynb', '코드', 'chapters/ch04_edge_contour_video', true)}</div></td></tr>
            <tr><th scope="row">Part 3</th><td><b>Ch.05</b> 데이터셋 포맷과 EDA</td><td>VOC XML, COCO JSON, YOLO TXT, 결함 진단</td><td>학습 전 불량 라벨 차단</td><td><div class="link-group">${codeLinkPill('doc', '교안', 'docs/ch05_dataset_format_eda.md')}${codeLinkPill('ipynb', '코드', 'chapters/ch05_dataset_format_eda', true)}</div></td></tr>
            <tr><th scope="row">Part 3</th><td><b>Ch.06</b> 데이터 증강 파이프라인</td><td>정규화, NCHW 텐서, Albumentations, 시드 감사</td><td>BBox 밀림 없는 증강</td><td><div class="link-group">${codeLinkPill('doc', '교안', 'docs/ch06_augmentation_pipeline.md')}${codeLinkPill('ipynb', '코드', 'chapters/ch06_augmentation_pipeline', true)}</div></td></tr>
          </tbody>
        </table>
      </div>
      <div class="key-callout" style="position:relative;left:auto;right:auto;top:auto;margin-top:18px">
        <span class="kc-badge">파일 구성</span>
        <span>모든 챕터는 <b>L1_intro</b>(기초 <code>.ipynb</code> + <code>.py</code> 1:1 쌍)와 <b>L2_practice / L3_advanced</b>(실무 통합 <code>.py</code>)로 구성되어 있습니다.</span>
      </div>`;
      A(c, 'up', 0.1, { dur: 0.42 });

      abbr(el, [['HWC', 'Height-Width-Channel (OpenCV/NumPy)'], ['EDA', 'Exploratory Data Analysis']]);
    },
  });
})();
