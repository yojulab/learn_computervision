(function () {
  const { title, card, abbr, diagramCard, partDividerSlide, vizLayout, codeNavSlide } = UI;

  // Part 1 Divider
  DECK.slide({
    id: 'p1-intro',
    part: 'p1',
    chap: 'Part 1 인트로',
    theme: 'ink',
    dots: true,
    title: 'Part 1 · 픽셀·색공간 & 기하 변환 (Ch.01~02)',
    notes: 'Part 1에서는 컴퓨터가 이미지를 숫자 격자로 읽는 방식과 색상 분리, 그리고 기울어진 이미지를 정면으로 펴는 기하 변환을 배웁니다.',
    build(el, A) {
      partDividerSlide(el, A, {
        kicker: 'PART 1 · CH.01 ~ CH.02',
        heading: '픽셀·색공간 &amp; <span class="hl">기하 변환</span>',
        badge: '2 Chapters · 8 Slides',
        badgeBg: 'rgba(47,107,255,.22)',
        badgeFg: '#9DBBFF',
        diagramTitle: 'Part 1 처리 흐름',
        steps: [
          { badge: '01', title: '원본 파일 로드', sub: 'JPG / PNG 입력', tone: 'slate' },
          { badge: '02', title: 'Ch.01 숫자 격자', sub: 'H × W × C 배열', tone: 'blue' },
          { badge: '03', title: '색공간 변환', sub: 'BGR · RGB · HSV · LAB', tone: 'teal' },
          { badge: '04', title: 'Ch.02 크기 정규화', sub: '비율 유지 Letterbox', tone: 'amber' },
          { badge: '05', title: '기하 · 원근 보정', sub: '3점 Affine / 4점 H', tone: 'violet' },
          { badge: '06', title: '정면 ROI 출력', sub: '후속 모델 입력 준비', tone: 'green' },
        ],
        tableTitle: 'Part 1 포함 챕터',
        rows: [
          ['Ch.01', '영상 구조와 색공간', 'OpenCV BGR 순서, HSV 색상 분리, LAB 명도 분리', 'chapters/ch01_image_color'],
          ['Ch.02', '기하 변환과 ROI', '보간법, 비율 유지 Letterbox, 원근 정면 보정', 'chapters/ch02_geometry_roi'],
        ],
        highlights: [
          ['초급자 단골 실수', 'OpenCV(BGR) 이미지를 Matplotlib(RGB)에 그대로 넣어 파랗게 보이는 문제'],
          ['현업 핵심 기술', '기울어진 계기판·문서를 4점 Homography로 펴서 인식률 향상'],
        ],
        callout: '컴퓨터는 사진을 어떻게 "숫자"로 볼까? 그리고 기울어진 사진을 어떻게 "정면"으로 펼까?',
        abbr: [['HWC', 'Height-Width-Channel'], ['HSV', 'Hue-Saturation-Value'], ['ROI', 'Region of Interest']],
      });
    },
  });

  // =========================================================================
  // Ch.01: 영상 구조와 색공간 변환 (4 Slides)
  // =========================================================================
  DECK.slide({
    id: 'ch01-concept',
    part: 'p1',
    chap: 'Ch.01 개념 & 도식 (1/4)',
    theme: 'white',
    title: 'Ch.01 · 디지털 이미지는 숫자 격자(H×W×C)다 (BGR vs RGB)',
    notes: '픽셀 좌표는 (y, x) 행·열 순서이며 OpenCV는 B-G-R 순서로 채널을 저장한다는 점을 SVG 그림으로 직관적으로 설명합니다.',
    build(el, A) {
      const T = title(el, 'PART 1 · CH.01 IMAGE & COLOR SPACE', '디지털 이미지는 <span class="hb">숫자 격자(H×W×C)</span>다', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const svgCard = card(el, { x: 100, y: 205, w: 940, h: 615, pad: 24 });
      svgCard.innerHTML = `<div class="h4" style="margin-bottom:10px">픽셀 좌표 (y, x)와 OpenCV BGR vs Matplotlib RGB</div>
        <div class="svg-diagram-wrap" style="height:520px">
          <svg viewBox="0 0 860 440" role="img" aria-label="HWC 3채널 숫자 격자와 BGR 대 RGB 채널 순서 비교 도식">
            <rect x="20" y="20" width="380" height="400" rx="18" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
            <text x="210" y="54" text-anchor="middle" font-size="20" font-weight="800" fill="#0F1B3D">이미지 배열 shape = (H, W, 3)</text>
            <!-- 3 stacked layers -->
            <rect x="130" y="88" width="210" height="165" rx="10" fill="#FEE2E2" stroke="#EF4444" stroke-width="2.5"/>
            <text x="235" y="114" text-anchor="middle" font-size="16" font-weight="700" fill="#B91C1C">Channel 2 (Red)</text>
            <rect x="95" y="128" width="210" height="165" rx="10" fill="#DCFCE7" stroke="#22C55E" stroke-width="2.5"/>
            <text x="200" y="154" text-anchor="middle" font-size="16" font-weight="700" fill="#15803D">Channel 1 (Green)</text>
            <rect x="60" y="168" width="210" height="165" rx="10" fill="#DBEAFE" stroke="#2563EB" stroke-width="2.5"/>
            <text x="165" y="198" text-anchor="middle" font-size="16" font-weight="700" fill="#1D4ED8">Channel 0 (Blue)</text>
            <g font-family="JetBrains Mono, monospace" font-size="13" fill="#1E3A8A" text-anchor="middle">
              <text x="105" y="242">255</text><text x="165" y="242">120</text><text x="225" y="242">35</text>
              <text x="105" y="280">210</text><text x="165" y="280">90</text><text x="225" y="280">18</text>
              <text x="105" y="314">180</text><text x="165" y="314">44</text><text x="225" y="314">12</text>
            </g>
            <text x="210" y="376" text-anchor="middle" font-size="15" font-weight="700" fill="#334155">픽셀 접근: img[y, x] (행=세로, 열=가로)</text>
            <text x="210" y="400" text-anchor="middle" font-size="14" fill="#64748B">자료형: uint8 (0=어두움 ~ 255=밝음)</text>

            <!-- BGR vs RGB box -->
            <rect x="440" y="20" width="400" height="400" rx="18" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
            <text x="640" y="54" text-anchor="middle" font-size="20" font-weight="800" fill="#0F1B3D">초급자 1순위 함정: 채널 순서</text>

            <text x="640" y="96" text-anchor="middle" font-size="16" font-weight="700" fill="#334155">OpenCV 기본 (cv2.imread)</text>
            <rect x="485" y="110" width="96" height="58" rx="10" fill="#2563EB"/><text x="533" y="146" text-anchor="middle" font-size="20" font-weight="800" fill="#fff">B</text>
            <rect x="592" y="110" width="96" height="58" rx="10" fill="#16A34A"/><text x="640" y="146" text-anchor="middle" font-size="20" font-weight="800" fill="#fff">G</text>
            <rect x="699" y="110" width="96" height="58" rx="10" fill="#DC2626"/><text x="747" y="146" text-anchor="middle" font-size="20" font-weight="800" fill="#fff">R</text>

            <text x="640" y="218" text-anchor="middle" font-size="28" font-weight="800" fill="#0B8A5F">↕ 변환 필수</text>

            <text x="640" y="262" text-anchor="middle" font-size="16" font-weight="700" fill="#334155">Matplotlib / PyTorch 표준</text>
            <rect x="485" y="276" width="96" height="58" rx="10" fill="#DC2626"/><text x="533" y="312" text-anchor="middle" font-size="20" font-weight="800" fill="#fff">R</text>
            <rect x="592" y="276" width="96" height="58" rx="10" fill="#16A34A"/><text x="640" y="312" text-anchor="middle" font-size="20" font-weight="800" fill="#fff">G</text>
            <rect x="699" y="276" width="96" height="58" rx="10" fill="#2563EB"/><text x="747" y="312" text-anchor="middle" font-size="20" font-weight="800" fill="#fff">B</text>

            <rect x="462" y="354" width="356" height="48" rx="10" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="1.6"/>
            <text x="640" y="378" dy="0.35em" text-anchor="middle" font-size="14.5" font-weight="700" fill="#B91C1C">미변환 시 빨간 부품이 파랗게 표시됨!</text>
          </svg>
        </div>`;
      A(svgCard, 'up', 0.1, { dur: 0.42 });

      const rightCard = card(el, { x: 1070, y: 205, w: 750, h: 615, pad: 26 });
      rightCard.innerHTML = `<div class="h4" style="margin-bottom:14px">핵심 개념 4가지 요약</div>
        <div class="mini-card-grid" style="grid-template-columns:1fr;gap:14px">
          <div class="mini-card"><strong>1. 픽셀 (Pixel) &amp; 해상도 (Resolution)</strong><span>가로 W × 세로 H 개의 점이 모여 사진 한 장을 이룹니다. 640×480 컬러는 숫자 921,600개!</span></div>
          <div class="mini-card"><strong>2. 자료형 uint8 (0 ~ 255)</strong><span>0은 완전 검정, 255는 완전 흰색. 덧셈 시 255를 넘기면 오버플로(0으로 꺾임)가 날 수 있습니다.</span></div>
          <div class="mini-card"><strong>3. HWC vs CHW</strong><span>OpenCV/NumPy는 <b>(높이, 너비, 채널)</b>, PyTorch는 <b>(채널, 높이, 너비)</b> 순서입니다.</span></div>
          <div class="mini-card"><strong>4. PNG(무손실) vs JPEG(손실)</strong><span>학습 원본 저장은 PNG가 안전합니다. JPEG는 압축률이 높지만 미세 결함이 뭉개질 수 있습니다(PSNR로 확인).</span></div>
        </div>`;
      A(rightCard, 'up', 0.18, { dur: 0.42 });

      const kc = UI.h ? null : null;
      const call = document.createElement('div');
      call.className = 'key-callout';
      call.innerHTML = `<span class="kc-badge">기억 포인트</span><span>OpenCV로 읽은 컬러 사진은 <b>BGR</b>, 화면 출력·딥러닝 입력은 <b>RGB</b> — 이 한 가지만 기억해도 첫날 버그의 절반이 사라집니다.</span>`;
      el.appendChild(call);
      A(call, 'up', 0.26, { dur: 0.4 });

      abbr(el, [['PSNR', 'Peak Signal-to-Noise Ratio (압축 화질 지표)'], ['CHW', 'Channel-Height-Width']]);
    },
  });

  DECK.slide({
    id: 'ch01-table',
    part: 'p1',
    chap: 'Ch.01 비교표 (2/4)',
    theme: 'paper',
    title: 'Ch.01 · 색공간 4종 완벽 비교표 (BGR/RGB · Gray · HSV · LAB)',
    notes: 'RGB에서 특정 색을 고르기 어려운 이유와 HSV(색상 분리) 및 LAB(명도 분리)의 장점을 비교표와 흐름도로 정리합니다.',
    build(el, A) {
      const T = title(el, 'PART 1 · CH.01 COLOR SPACE COMPARISON', '상황에 맞게 고르는 <span class="hl">색공간 4종 완벽 비교</span>', { y: 46 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const diag = diagramCard(el, {
        x: 100, y: 196, w: 780, h: 690, pad: 22,
        title: '목적별 색공간 선택 분기',
        badge: '1 → 4 분기',
        badgeBg: '#DCE6FF',
        badgeFg: '#1E4FD0',
        svg: UI.branchSvg({
          source: { title: '무엇을 해결할까요?', sub: '입력 BGR 영상', tone: 'slate' },
          rowH: 102,
          rowGap: 24,
          curveW: 52,
          branches: [
            { edge: '사람 눈으로 출력', title: 'RGB (표준 3채널)', sub: 'Matplotlib · 딥러닝 입력', tone: 'blue' },
            { edge: '엣지 · 빠른 연산', title: 'Grayscale (1채널)', sub: '밝기만 사용 · 연산 1/3', tone: 'slate' },
            { edge: '특정 색 부품 분리', title: 'HSV (H 채널 분리)', sub: '조명 바뀌어도 색상 유지', tone: 'amber' },
            { edge: '밝기·대비만 보정', title: 'CIE-LAB (L 채널)', sub: '색 왜곡 없는 CLAHE', tone: 'green' },
          ],
          ariaLabel: '목적별 색공간 선택 4분기 다이어그램',
        }),
        boxH: 595,
      });
      A(diag, 'up', 0.08, { dur: 0.4 });

      const tblCard = card(el, { x: 906, y: 196, w: 914, h: 690, pad: 24 });
      tblCard.innerHTML = `<div class="h4" style="margin-bottom:14px">색공간 4종 핵심 규격 비교표</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="색공간 4종 비교표">
          <table class="tbl tbl-sm">
            <thead>
              <tr>
                <th scope="col" style="width:145px">색공간</th>
                <th scope="col" style="width:205px">채널 의미</th>
                <th scope="col" style="width:175px">OpenCV 범위</th>
                <th scope="col">추천 실무 활용</th>
              </tr>
            </thead>
            <tbody>
              <tr><th scope="row">BGR / RGB</th><td>파랑 · 초록 · 빨강</td><td>각 <code>0~255</code></td><td>파일 입출력, 시각화, 딥러닝 기본 입력</td></tr>
              <tr><th scope="row">Grayscale</th><td>단일 밝기(휘도)</td><td><code>0~255</code></td><td>엣지 검출, 이진화, 연산량 1/3 축소</td></tr>
              <tr><th scope="row">HSV</th><td>색상(H)·채도(S)·명도(V)</td><td>H: <code>0~179</code><br>S/V: <code>0~255</code></td><td>조명 변화 공정 컬러 마커/부품 분리</td></tr>
              <tr><th scope="row">CIE-LAB</th><td>명도(L)·색차(a, b)</td><td>각 <code>0~255</code></td><td>색 왜곡 없는 CLAHE 대비 보정 (Ch.03)</td></tr>
            </tbody>
          </table>
        </div>
        <div class="mini-card-grid" style="margin-top:22px">
          <div class="mini-card"><strong>조명 변화 내성 핵심</strong><span>BGR은 밝기와 색이 섞여 취약하지만, <b>HSV(H)</b>와 <b>LAB(L)</b>은 분리되어 견고합니다.</span></div>
          <div class="mini-card"><strong>초급자 단골 체크</strong><span>OpenCV Hue는 0~360이 아닌 <b>0~179</b>이며, 빨간색은 양 끝(0~10, 170~179)을 합쳐야 합니다.</span></div>
        </div>`;
      A(tblCard, 'up', 0.16, { dur: 0.42 });

      abbr(el, [['HSV', 'Hue-Saturation-Value'], ['LAB', 'Lightness, a*(Green-Red), b*(Blue-Yellow)']]);
    },
  });

  DECK.slide({
    id: 'ch01-viz',
    part: 'p1',
    chap: 'Ch.01 시각화 (3/4)',
    theme: 'white',
    title: 'Ch.01 · 시각화 대시보드: 색공간 변환과 HSV 색상 마스킹',
    notes: '우측 대시보드에서 Ch.01의 핵심 지표·흐름도·색공간 비교표를 다시 확인하고 GitHub 코드 링크로 이동할 수 있습니다.',
    build(el, A) {
      vizLayout(el, A, {
        kicker: 'PART 1 · CH.01 INTERACTIVE OVERVIEW',
        heading: '<span class="hb">HSV 색상 마스킹</span>으로 특정 부품만 분리하기',
        href: 'viz/ch01_image_color.html',
        iframeTitle: 'Ch.01 영상 구조와 색공간 변환 시각화',
        bullets: [
          '• <b>왜 HSV인가요?</b> 빨간색 캡에 조명이 비치면 RGB 값이 크게 흔들리지만, <b>H(색상)</b> 값은 거의 변하지 않습니다.',
          '• <b>빨간색 주의!</b> OpenCV Hue(0~179)에서 빨강은 <b>0~10</b>과 <b>170~179</b> 양 끝에 걸쳐 있어 두 범위를 합쳐야 합니다.',
          '• <b>배치 변환:</b> 폴더 안 수많은 부품 이미지를 한 번에 Gray/HSV/LAB으로 변환해 전처리 파이프라인에 넣습니다.',
        ],
        noteTitle: '초급자 체크포인트',
        note: '색상 임계값(H)만 보고 자르면 흰색·회색 배경까지 섞일 수 있으니 채도(S)와 명도(V) 하한선을 함께 지정하세요.',
        links: [['doc', 'Ch.01 교안', 'docs/ch01_image_color.md']],
        abbr: [['CLI', 'Command-Line Interface']],
      });
    },
  });

  DECK.slide({
    id: 'ch01-code',
    part: 'p1',
    chap: 'Ch.01 코드 링크 (4/4)',
    theme: 'paper',
    title: 'Ch.01 · GitHub 코드 & 노트북 내비게이터',
    notes: '긴 코드 설명 대신 GitHub의 실행 가능한 노트북(.ipynb)과 파이썬(.py) 파일로 바로 연결합니다.',
    build(el, A) {
      codeNavSlide(el, A, {
        kicker: 'PART 1 · CH.01 CODE & NOTEBOOKS',
        heading: 'Ch.01 <span class="hb">코드 &amp; 노트북</span> 바로가기',
        flowSteps: [
          { badge: 'L1', title: '01 입출력·shape', tone: 'blue' },
          { badge: 'L1', title: '02 BGR / RGB / Gray', tone: 'blue' },
          { badge: 'L1', title: '03 HSV / LAB', tone: 'blue' },
          { badge: 'L2', title: 'HSV 마스킹 CLI', tone: 'green' },
          { badge: 'L2', title: '배치 색공간 변환기', tone: 'green' },
        ],
        docPath: 'docs/ch01_image_color.md',
        readmePath: 'chapters/ch01_image_color/README.md',
        vizHref: 'viz/ch01_image_color.html',
        files: [
          { level: 'L1 입문', title: '01_read_write_shape', desc: 'OpenCV 입출력, HWC shape/dtype, PNG vs JPEG PSNR 비교', output: 'comparison_io.png', links: [['ipynb', '.ipynb', 'chapters/ch01_image_color/L1_intro/01_read_write_shape.ipynb'], ['py', '.py', 'chapters/ch01_image_color/L1_intro/01_read_write_shape.py']] },
          { level: 'L1 입문', title: '02_rgb_bgr_gray', desc: 'BGR↔RGB 변환, Grayscale 변환, 채널 분리·병합 확인', output: 'comparison_rgb_gray.png', links: [['ipynb', '.ipynb', 'chapters/ch01_image_color/L1_intro/02_rgb_bgr_gray.ipynb'], ['py', '.py', 'chapters/ch01_image_color/L1_intro/02_rgb_bgr_gray.py']] },
          { level: 'L1 입문', title: '03_hsv_lab_conversion', desc: 'HSV·CIE-LAB 변환 및 각 채널 밝기 특성 시각화', output: 'comparison_hsv_lab.png', links: [['ipynb', '.ipynb', 'chapters/ch01_image_color/L1_intro/03_hsv_lab_conversion.ipynb'], ['py', '.py', 'chapters/ch01_image_color/L1_intro/03_hsv_lab_conversion.py']] },
          { level: 'L2 실무', title: 'hsv_color_masking_cli', desc: '저조도 공정 이미지에서 특정 색상(red/green/blue/yellow) 마스크 분리 CLI', output: 'mask_*.png', links: [['l2', '.py', 'chapters/ch01_image_color/L2_practice/hsv_color_masking_cli.py']] },
          { level: 'L2 실무', title: 'batch_color_converter', desc: 'batch_parts 폴더 전체 이미지를 HSV/LAB/GRAY로 일괄 변환', output: 'batch_converted/', links: [['l2', '.py', 'chapters/ch01_image_color/L2_practice/batch_color_converter.py']] },
        ],
        abbr: [['PSNR', 'Peak Signal-to-Noise Ratio']],
      });
    },
  });

  // =========================================================================
  // Ch.02: 기하 변환과 ROI 처리 (4 Slides)
  // =========================================================================
  DECK.slide({
    id: 'ch02-concept',
    part: 'p1',
    chap: 'Ch.02 개념 & 도식 (1/4)',
    theme: 'white',
    title: 'Ch.02 · Resize/Letterbox, Affine(3점), Homography(4점)',
    notes: '원본 비율을 지키는 Letterbox와 평행성을 유지하는 Affine, 기울어진 사각형을 정면으로 펴는 Homography의 기하학적 차이를 도식으로 비교합니다.',
    build(el, A) {
      const T = title(el, 'PART 1 · CH.02 GEOMETRY & ROI', '크기 조절부터 기울어진 계기판 <span class="hb">정면 펴기</span>까지', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const svgCard = card(el, { x: 100, y: 205, w: 1720, h: 615, pad: 24 });
      svgCard.innerHTML = `<div class="svg-diagram-wrap" style="height:565px">
        <svg viewBox="0 0 1600 470" role="img" aria-label="Letterbox, 3점 Affine 변환, 4점 Homography 원근 변환 비교 도식">
          <!-- Panel 1: Letterbox -->
          <rect x="20" y="20" width="490" height="430" rx="18" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
          <text x="265" y="60" text-anchor="middle" font-size="22" font-weight="800" fill="#0F1B3D">1. Resize vs Letterbox</text>
          <rect x="55" y="120" width="170" height="100" rx="8" fill="#DBEAFE" stroke="#2563EB" stroke-width="2.5"/>
          <circle cx="140" cy="170" r="32" fill="#3B82F6" opacity="0.5"/>
          <text x="140" y="250" text-anchor="middle" font-size="15" fill="#475569">원본 (가로 긴 사진)</text>
          <text x="255" y="178" text-anchor="middle" font-size="28" font-weight="800" fill="#0B8A5F">→</text>
          <!-- Bad resize -->
          <rect x="290" y="95" width="160" height="145" rx="8" fill="#FEE2E2" stroke="#EF4444" stroke-width="2.5"/>
          <ellipse cx="370" cy="168" rx="30" ry="52" fill="#EF4444" opacity="0.45"/>
          <text x="370" y="262" text-anchor="middle" font-size="14" font-weight="700" fill="#B91C1C">강제 Resize: 찌그러짐</text>
          <!-- Good letterbox -->
          <rect x="290" y="280" width="160" height="130" rx="8" fill="#CBD5E1" stroke="#0B8A5F" stroke-width="2.5"/>
          <rect x="290" y="302" width="160" height="86" fill="#D5F2E6"/>
          <circle cx="370" cy="345" r="28" fill="#12B07A" opacity="0.6"/>
          <text x="370" y="432" text-anchor="middle" font-size="14" font-weight="700" fill="#0B8A5F">Letterbox: 비율 유지!</text>

          <!-- Panel 2: Affine -->
          <rect x="555" y="20" width="490" height="430" rx="18" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
          <text x="800" y="60" text-anchor="middle" font-size="22" font-weight="800" fill="#0F1B3D">2. 3점 Affine 변환 (2×3)</text>
          <polygon points="620,175 760,175 760,295 620,295" fill="#DBEAFE" stroke="#2563EB" stroke-width="2.5"/>
          <circle cx="620" cy="175" r="7" fill="#EF4444"/><circle cx="760" cy="175" r="7" fill="#EF4444"/><circle cx="620" cy="295" r="7" fill="#EF4444"/>
          <text x="805" y="242" text-anchor="middle" font-size="28" font-weight="800" fill="#2F6BFF">→</text>
          <polygon points="855,155 995,185 955,315 815,285" fill="#E0E7FF" stroke="#4F46E5" stroke-width="2.5"/>
          <circle cx="855" cy="155" r="7" fill="#EF4444"/><circle cx="995" cy="185" r="7" fill="#EF4444"/><circle cx="815" cy="285" r="7" fill="#EF4444"/>
          <text x="800" y="378" text-anchor="middle" font-size="17" font-weight="700" fill="#1E3A8A">회전 · 이동 · 스케일 · 전단</text>
          <text x="800" y="408" text-anchor="middle" font-size="15" fill="#475569">특징: 평행선은 변환 후에도 항상 평행!</text>

          <!-- Panel 3: Homography -->
          <rect x="1090" y="20" width="490" height="430" rx="18" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
          <text x="1335" y="60" text-anchor="middle" font-size="22" font-weight="800" fill="#0F1B3D">3. 4점 Homography (3×3)</text>
          <polygon points="1165,140 1300,170 1320,315 1135,280" fill="#FEF3C7" stroke="#D97706" stroke-width="2.5"/>
          <circle cx="1165" cy="140" r="7" fill="#DC2626"/><circle cx="1300" cy="170" r="7" fill="#DC2626"/>
          <circle cx="1320" cy="315" r="7" fill="#DC2626"/><circle cx="1135" cy="280" r="7" fill="#DC2626"/>
          <text x="1352" y="242" text-anchor="middle" font-size="28" font-weight="800" fill="#0B8A5F">→</text>
          <rect x="1385" y="150" width="160" height="150" rx="6" fill="#D5F2E6" stroke="#0B8A5F" stroke-width="2.5"/>
          <circle cx="1385" cy="150" r="7" fill="#DC2626"/><circle cx="1545" cy="150" r="7" fill="#DC2626"/>
          <circle cx="1545" cy="300" r="7" fill="#DC2626"/><circle cx="1385" cy="300" r="7" fill="#DC2626"/>
          <text x="1335" y="378" text-anchor="middle" font-size="17" font-weight="700" fill="#0B8A5F">기울어진 사각형 → 정면 사각형</text>
          <text x="1335" y="408" text-anchor="middle" font-size="15" fill="#475569">필수: 꼭짓점 순서(TL → TR → BR → BL) 통일</text>
        </svg>
      </div>`;
      A(svgCard, 'up', 0.1, { dur: 0.42 });

      const call = document.createElement('div');
      call.className = 'key-callout';
      call.innerHTML = `<span class="kc-badge">핵심 요약</span><span>2D 평면 기울임은 <b>Affine(3점)</b>, 카메라 각도 때문에 사다리꼴이 된 계기판·문서는 <b>Homography(4점)</b>로 폅니다.</span>`;
      el.appendChild(call);
      A(call, 'up', 0.24, { dur: 0.4 });

      abbr(el, [['TL-TR-BR-BL', 'Top-Left, Top-Right, Bottom-Right, Bottom-Left']]);
    },
  });

  DECK.slide({
    id: 'ch02-table',
    part: 'p1',
    chap: 'Ch.02 비교표 (2/4)',
    theme: 'paper',
    title: 'Ch.02 · Resize 보간법 & 기하 변환 선택 가이드 표',
    notes: '이미지 축소 시에는 INTER_AREA, 확대 시에는 INTER_LINEAR/CUBIC을 쓰는 이유와 행렬 차이를 한눈에 정리합니다.',
    build(el, A) {
      const T = title(el, 'PART 1 · CH.02 INTERPOLATION & TRANSFORMS', '초급자가 헷갈리는 <span class="hl">보간법 &amp; 기하 변환</span> 선택표', { y: 46 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const c1 = card(el, { x: 100, y: 205, w: 830, h: 645, pad: 24 });
      c1.innerHTML = `<div class="h4" style="margin-bottom:12px">1. Resize 보간법(Interpolation) 비교</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="Resize 보간법 비교표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">옵션</th><th scope="col">추천 상황</th><th scope="col">특징</th></tr></thead>
            <tbody>
              <tr><th scope="row">INTER_AREA</th><td><b>이미지 축소</b></td><td>영역 평균 계산으로 계단·물결무늬 최소화</td></tr>
              <tr><th scope="row">INTER_LINEAR</th><td>일반 확대 / 실시간</td><td>속도와 화질 균형이 좋은 기본값</td></tr>
              <tr><th scope="row">INTER_CUBIC</th><td>고화질 확대</td><td>4×4 주변 픽셀 참조로 경계가 부드러움</td></tr>
              <tr><th scope="row">INTER_NEAREST</th><td>마스크(라벨) 크기 변경</td><td>클래스 정수 ID가 섞이지 않음(중요!)</td></tr>
            </tbody>
          </table>
        </div>
        <div class="mini-card" style="margin-top:20px"><strong>실무 팁: 세그멘테이션 마스크</strong><span>라벨 마스크를 <code>LINEAR</code>로 리사이즈하면 0과 1 사이에 0.5 같은 가짜 클래스가 생깁니다. 마스크는 항상 <b>INTER_NEAREST</b>!</span></div>`;
      A(c1, 'up', 0.1, { dur: 0.42 });

      const c2 = card(el, { x: 960, y: 205, w: 860, h: 645, pad: 24 });
      c2.innerHTML = `<div class="h4" style="margin-bottom:12px">2. Affine vs Homography 비교</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="Affine과 Homography 비교표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">항목</th><th scope="col">Affine</th><th scope="col">Homography</th></tr></thead>
            <tbody>
              <tr><th scope="row">필요 대응점</th><td>3쌍 (6자유도)</td><td>4쌍 (8자유도)</td></tr>
              <tr><th scope="row">행렬 크기</th><td><code>2 × 3</code></td><td><code>3 × 3</code></td></tr>
              <tr><th scope="row">평행선 유지</th><td>유지됨</td><td>보정되며 바뀜</td></tr>
              <tr><th scope="row">대표 사례</th><td>회전·이동·전단 증강</td><td>계기판·명함·문서 스캔</td></tr>
            </tbody>
          </table>
        </div>
        <div class="mini-card" style="margin-top:20px"><strong>Letterbox가 왜 필요할까요?</strong><span>정사각형 모델(예: 224×224)에 넣을 때 원본 비율이 깨지지 않도록 빈 공간에 패딩 색을 채워 정밀도를 지킵니다.</span></div>`;
      A(c2, 'up', 0.18, { dur: 0.42 });

      abbr(el, [['ROI', 'Region of Interest (관심 영역)'], ['DoF', 'Degrees of Freedom (자유도)']]);
    },
  });

  DECK.slide({
    id: 'ch02-viz',
    part: 'p1',
    chap: 'Ch.02 시각화 (3/4)',
    theme: 'white',
    title: 'Ch.02 · 시각화 대시보드: 계기판 정면 보정 & ROI 배치 크롭',
    notes: '기울어진 설비 계기판을 정면으로 펴는 흐름과 JSON 좌표 목록 기반 ROI Letterbox 배치 크롭을 살펴봅니다.',
    build(el, A) {
      vizLayout(el, A, {
        kicker: 'PART 1 · CH.02 INTERACTIVE OVERVIEW',
        heading: '기울어진 계기판 보정 &amp; <span class="hb">ROI 배치 크롭</span>',
        href: 'viz/ch02_geometry_roi.html',
        iframeTitle: 'Ch.02 기하 변환과 ROI 처리 시각화',
        bullets: [
          '• <b>계기판 정면 보정:</b> <code>gauge_corners.json</code>의 4개 꼭짓점(TL→TR→BR→BL)을 정면 사각형 좌표로 매핑합니다.',
          '• <b>OCR·탐지 전처리 효과:</b> 글자·바늘이 수평으로 정렬되면 후속 모델 인식률이 크게 올라갑니다.',
          '• <b>ROI 일괄 크롭:</b> 부품 전체가 아니라 검사 필요한 결함·마커 구역만 잘라 Letterbox 정형 크기로 통일합니다.',
        ],
        noteTitle: '초급자 주의사항',
        note: '4개 꼭짓점 순서가 꼬이면 결과 이미지가 모래시계처럼 뒤집힙니다. 좌상 → 우상 → 우하 → 좌하 시계 방향을 꼭 맞추세요.',
        links: [['doc', 'Ch.02 교안', 'docs/ch02_geometry_roi.md']],
        abbr: [['OCR', 'Optical Character Recognition']],
      });
    },
  });

  DECK.slide({
    id: 'ch02-code',
    part: 'p1',
    chap: 'Ch.02 코드 링크 (4/4)',
    theme: 'paper',
    title: 'Ch.02 · GitHub 코드 & 노트북 내비게이터',
    notes: 'Ch.02의 모든 L1 노트북과 L2 실무 스크립트 링크를 한 표에 정리했습니다.',
    build(el, A) {
      codeNavSlide(el, A, {
        kicker: 'PART 1 · CH.02 CODE & NOTEBOOKS',
        heading: 'Ch.02 <span class="hb">코드 &amp; 노트북</span> 바로가기',
        flowSteps: [
          { badge: 'L1', title: '01 Resize/Crop/Flip', tone: 'blue' },
          { badge: 'L1', title: '02 3점 Affine', tone: 'blue' },
          { badge: 'L1', title: '03 4점 Homography', tone: 'blue' },
          { badge: 'L2', title: '계기판 정면 보정', tone: 'green' },
          { badge: 'L2', title: 'ROI Letterbox 크롭', tone: 'green' },
        ],
        docPath: 'docs/ch02_geometry_roi.md',
        readmePath: 'chapters/ch02_geometry_roi/README.md',
        vizHref: 'viz/ch02_geometry_roi.html',
        files: [
          { level: 'L1 입문', title: '01_resize_crop_flip', desc: '보간법(AREA/LINEAR/CUBIC) 비교, Crop, Rotate, Flip', output: 'comparison_resize_flip.png', links: [['ipynb', '.ipynb', 'chapters/ch02_geometry_roi/L1_intro/01_resize_crop_flip.ipynb'], ['py', '.py', 'chapters/ch02_geometry_roi/L1_intro/01_resize_crop_flip.py']] },
          { level: 'L1 입문', title: '02_affine_transform', desc: '3점 매핑 기반 회전·이동·전단(Shear) 2×3 행렬 변환', output: 'comparison_affine.png', links: [['ipynb', '.ipynb', 'chapters/ch02_geometry_roi/L1_intro/02_affine_transform.ipynb'], ['py', '.py', 'chapters/ch02_geometry_roi/L1_intro/02_affine_transform.py']] },
          { level: 'L1 입문', title: '03_perspective_homography', desc: '4점 매핑 기반 원근 변환(Homography) 정면 보정', output: 'comparison_homography.png', links: [['ipynb', '.ipynb', 'chapters/ch02_geometry_roi/L1_intro/03_perspective_homography.ipynb'], ['py', '.py', 'chapters/ch02_geometry_roi/L1_intro/03_perspective_homography.py']] },
          { level: 'L2 실무', title: 'gauge_perspective_rectifier', desc: 'JSON 4꼭짓점으로 기울어진 계기판을 정면 사각형으로 펴는 파이프라인', output: 'rectified_gauge.png', links: [['l2', '.py', 'chapters/ch02_geometry_roi/L2_practice/gauge_perspective_rectifier.py']] },
          { level: 'L2 실무', title: 'roi_batch_cropper', desc: 'roi_targets.json 좌표 목록을 읽어 Letterbox 포함 일괄 크롭', output: 'roi_letterbox_grid.png', links: [['l2', '.py', 'chapters/ch02_geometry_roi/L2_practice/roi_batch_cropper.py']] },
        ],
        abbr: [['JSON', 'JavaScript Object Notation']],
      });
    },
  });
})();
