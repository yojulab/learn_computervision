(function () {
  const { title, card, abbr, diagramCard, partDividerSlide, vizLayout, codeNavSlide } = UI;

  // Part 2 Divider
  DECK.slide({
    id: 'p2-intro',
    part: 'p2',
    chap: 'Part 2 인트로',
    theme: 'ink',
    dots: true,
    title: 'Part 2 · 명암·필터링 & 엣지·비디오 (Ch.03~04)',
    notes: 'Part 2에서는 어둡고 반사가 심한 이미지를 선명하게 정제하고, 경계선·모폴로지·컨투어로 결함을 찾으며, 동영상 프레임을 끊김 없이 읽는 구조를 배웁니다.',
    build(el, A) {
      partDividerSlide(el, A, {
        kicker: 'PART 2 · CH.03 ~ CH.04',
        heading: '명암·필터링 &amp; <span class="ha">엣지·비디오</span>',
        badge: '2 Chapters · 8 Slides',
        badgeBg: 'rgba(245,165,36,.22)',
        badgeFg: '#FDE68A',
        diagramTitle: 'Part 2 처리 흐름',
        steps: [
          { badge: '01', title: '저조도 공정 영상', sub: '노이즈 · 빛 반사', tone: 'slate' },
          { badge: '02', title: 'Ch.03 히스토그램', sub: 'LAB L-채널 CLAHE', tone: 'amber' },
          { badge: '03', title: '필터 · 이진화', sub: 'Bilateral · Otsu/Adaptive', tone: 'blue' },
          { badge: '04', title: 'Ch.04 엣지 · 모폴로지', sub: 'Sobel / Canny / 열기·닫기', tone: 'teal' },
          { badge: '05', title: 'Contour 결함 ROI', sub: '면적 필터링 & 크롭', tone: 'green' },
          { badge: '06', title: '멀티스레드 비디오 큐', sub: '프레임 드롭 방지', tone: 'violet' },
        ],
        tableTitle: 'Part 2 포함 챕터',
        rows: [
          ['Ch.03', '히스토그램·필터·이진화', 'HE 과포화·엣지 뭉개짐 한계 → CLAHE·Bilateral·Adaptive (저조도 라인)', 'chapters/ch03_histogram_filter'],
          ['Ch.04', '엣지·모폴로지·비디오', '단일 루프 병목·좌표화 부재 → Contour·멀티스레드 큐 (PCB/CCTV)', 'chapters/ch04_edge_contour_video'],
        ],
        highlights: [
          ['이전 한계 → 해결', '반사광 과포화·단일 스레드 지연을 LAB CLAHE와 Queue 분리로 극복'],
          ['남은 한계 · 다음 연결', '규칙 기반 오탐·라벨 규격 부재 해결을 위해 Part 3(Ch.05~06)로 이어짐'],
        ],
        callout: '조명이 들쭉날쭉하고 노이즈가 많은 현장에서 "결함 모양"만 깔끔하게 떠낼 수 있을까?',
        abbr: [['HE', 'Histogram Equalization'], ['CLAHE', 'Contrast Limited Adaptive Histogram Equalization']],
      });
    },
  });

  // =========================================================================
  // Ch.03: 히스토그램·필터링·이진화 (4 Slides)
  // =========================================================================
  DECK.slide({
    id: 'ch03-concept',
    part: 'p2',
    chap: 'Ch.03 개념 & 도식 (1/4)',
    theme: 'white',
    title: 'Ch.03 · 히스토그램 분포 & Global HE vs CLAHE',
    notes: '어두운 사진은 픽셀 밝기 막대가 왼쪽(0 근처)에 몰려 있습니다. 전역 HE와 국소 타일 기반 CLAHE의 차이를 SVG로 직관적으로 보여줍니다.',
    build(el, A) {
      const T = title(el, 'PART 2 · CH.03 HISTOGRAM & CLAHE', '어둡고 반사된 이미지를 <span class="ha">자연스럽게 선명화</span>하기', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const svgCard = card(el, { x: 100, y: 205, w: 1720, h: 615, pad: 24 });
      svgCard.innerHTML = `<div class="svg-diagram-wrap" style="height:560px">
        <svg viewBox="0 0 1600 470" role="img" aria-label="히스토그램 분포 변화와 Global HE 대 CLAHE 타일 처리 비교 도식">
          <!-- Left: Lowlight Histogram -->
          <rect x="20" y="20" width="490" height="430" rx="18" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
          <text x="265" y="58" text-anchor="middle" font-size="21" font-weight="800" fill="#0F1B3D">1. 저조도 이미지 히스토그램</text>
          <line x1="70" y1="340" x2="460" y2="340" stroke="#475569" stroke-width="2.5"/>
          <line x1="70" y1="110" x2="70" y2="340" stroke="#475569" stroke-width="2.5"/>
          <rect x="88" y="245" width="26" height="95" fill="#64748B"/><rect x="118" y="160" width="26" height="180" fill="#475569"/>
          <rect x="148" y="140" width="26" height="200" fill="#334155"/><rect x="178" y="210" width="26" height="130" fill="#475569"/>
          <rect x="208" y="285" width="26" height="55" fill="#94A3B8"/><rect x="395" y="295" width="22" height="45" fill="#F59E0B"/>
          <text x="150" y="370" text-anchor="middle" font-size="14" font-weight="700" fill="#334155">어두운 영역 몰림</text>
          <text x="405" y="284" text-anchor="middle" font-size="13" font-weight="700" fill="#B45309">빛 반사</text>
          <text x="70" y="366" text-anchor="middle" font-size="13" fill="#64748B">0</text><text x="458" y="366" text-anchor="middle" font-size="13" fill="#64748B">255</text>
          <text x="265" y="418" text-anchor="middle" font-size="15" fill="#475569">밝기 값이 좁은 구간에 모여 흐릿하게 보임</text>

          <!-- Middle: Global HE -->
          <rect x="555" y="20" width="490" height="430" rx="18" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
          <text x="800" y="58" text-anchor="middle" font-size="21" font-weight="800" fill="#B91C1C">2. Global HE (전체 평활화)</text>
          <rect x="655" y="100" width="290" height="210" rx="12" fill="#E2E8F0" stroke="#EF4444" stroke-width="2.5"/>
          <circle cx="860" cy="175" r="56" fill="#FFFFFF" stroke="#EF4444" stroke-dasharray="6,4" stroke-width="2"/>
          <text x="860" y="180" text-anchor="middle" font-size="15" font-weight="800" fill="#B91C1C">하얗게 날아감!</text>
          <text x="725" y="245" text-anchor="middle" font-size="15" font-weight="700" fill="#334155">노이즈도 같이 증폭</text>
          <text x="800" y="365" text-anchor="middle" font-size="16" font-weight="700" fill="#B91C1C">전체에 하나의 변환 곡선을 적용</text>
          <text x="800" y="405" text-anchor="middle" font-size="15" fill="#7F1D1D">반사광(Glare)이 있는 공정 영상에선 과포화 발생</text>

          <!-- Right: CLAHE -->
          <rect x="1090" y="20" width="490" height="430" rx="18" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="2"/>
          <text x="1335" y="58" text-anchor="middle" font-size="21" font-weight="800" fill="#065F46">3. CLAHE (타일 제한 평활화)</text>
          <g transform="translate(1190,100)">
            <rect x="0" y="0" width="290" height="210" rx="12" fill="#D5F2E6" stroke="#0B8A5F" stroke-width="2.5"/>
            <line x1="72" y1="0" x2="72" y2="210" stroke="#0B8A5F" stroke-dasharray="4,4"/>
            <line x1="145" y1="0" x2="145" y2="210" stroke="#0B8A5F" stroke-dasharray="4,4"/>
            <line x1="217" y1="0" x2="217" y2="210" stroke="#0B8A5F" stroke-dasharray="4,4"/>
            <line x1="0" y1="70" x2="290" y2="70" stroke="#0B8A5F" stroke-dasharray="4,4"/>
            <line x1="0" y1="140" x2="290" y2="140" stroke="#0B8A5F" stroke-dasharray="4,4"/>
            <text x="145" y="112" text-anchor="middle" font-size="17" font-weight="800" fill="#065F46">8×8 타일별 국소 보정</text>
            <text x="145" y="178" text-anchor="middle" font-size="14" font-weight="700" fill="#047857">clipLimit=2.0 과포화 제한</text>
          </g>
          <text x="1335" y="365" text-anchor="middle" font-size="16" font-weight="700" fill="#065F46">어두운 부품은 밝게, 반사광은 억제!</text>
          <text x="1335" y="405" text-anchor="middle" font-size="15" fill="#047857">컬러 사진은 CIE-LAB L채널에만 적용 권장</text>
        </svg>
      </div>`;
      A(svgCard, 'up', 0.1, { dur: 0.42 });

      const call = document.createElement('div');
      call.className = 'key-callout';
      call.innerHTML = `<span class="kc-badge">한계 &amp; 해결</span><span>단순 <code>+80</code> 오버플로와 전역 HE 과포화는 <b>포화 연산·LAB CLAHE</b>로 해결하나, <code>clipLimit</code> 과다 시 질감 노이즈 주의!</span>`;
      el.appendChild(call);
      A(call, 'up', 0.24, { dur: 0.4 });

      abbr(el, [['HE', 'Histogram Equalization'], ['CLAHE', 'Contrast Limited Adaptive Histogram Equalization']]);
    },
  });

  DECK.slide({
    id: 'ch03-table',
    part: 'p2',
    chap: 'Ch.03 비교표 (2/4)',
    theme: 'paper',
    title: 'Ch.03 · 노이즈 필터 3종 & 이진화 3종 의사결정 표',
    notes: '노이즈 종류에 따라 어떤 블러 필터를 고를지, 조명 편차에 따라 어떤 이진화를 고를지 한 장의 표로 정리했습니다.',
    build(el, A) {
      const T = title(el, 'PART 2 · CH.03 FILTERS & THRESHOLDING', '노이즈 필터 3종 &amp; <span class="ha">이진화 3종</span> 의사결정 표', { y: 46 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const c1 = card(el, { x: 100, y: 205, w: 830, h: 650, pad: 24 });
      c1.innerHTML = `<div class="h4" style="margin-bottom:12px">1. 노이즈 제거 필터 3종</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="노이즈 필터 3종 비교표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">필터</th><th scope="col">잘 잡는 노이즈</th><th scope="col">장점 / 단점</th></tr></thead>
            <tbody>
              <tr><th scope="row">Gaussian</th><td>일반 열·센서 노이즈</td><td>빠름 / 경계선도 약간 흐려짐</td></tr>
              <tr><th scope="row">Median</th><td>소금후추(점) 노이즈</td><td>튀는 픽셀 완벽 제거 / 커널 크면 디테일 손실</td></tr>
              <tr><th scope="row">Bilateral</th><td>표면 잡음 (결함 검사)</td><td><b>경계선(엣지) 보존</b> / 연산 시간 느림</td></tr>
            </tbody>
          </table>
        </div>
        <div class="mini-card" style="margin-top:20px"><strong>이전 한계 → 해결 &amp; 주의</strong><span>일반 블러의 엣지 손실 → 점 잡음 <b>Median</b>·외곽 보존 <b>Bilateral</b>(단 연산 느림).</span></div>`;
      A(c1, 'up', 0.1, { dur: 0.42 });

      const c2 = card(el, { x: 960, y: 205, w: 860, h: 650, pad: 24 });
      c2.innerHTML = `<div class="h4" style="margin-bottom:12px">2. 이진화(Thresholding) 3종</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="이진화 기법 3종 비교표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">기법</th><th scope="col">기준값 방식</th><th scope="col">조명 편차 대응</th></tr></thead>
            <tbody>
              <tr><th scope="row">Global (고정)</th><td>직접 지정 (예: 127)</td><td>매우 취약 (조명 바뀌면 실패)</td></tr>
              <tr><th scope="row">Otsu (자동)</th><td>히스토그램 분산 자동 탐색</td><td>보통 (배경이 고를 때 최적)</td></tr>
              <tr><th scope="row">Adaptive (지역)</th><td>주변 픽셀 평균/가우시안 대비</td><td><b>강함</b> (그림자·반사에도 선명)</td></tr>
            </tbody>
          </table>
        </div>
        <div class="mini-card" style="margin-top:20px"><strong>부족한 점 &amp; 보완책</strong><span>고정 임계값 실패 → <b>Adaptive</b>로 해결. <code>blockSize</code>(홀수)·<code>C</code> 현장 튜닝 필수.</span></div>`;
      A(c2, 'up', 0.18, { dur: 0.42 });

      abbr(el, [['Otsu', "Otsu's Binarization (클래스 간 분산 최대화 자동 임계값)"]]);
    },
  });

  DECK.slide({
    id: 'ch03-viz',
    part: 'p2',
    chap: 'Ch.03 시각화 (3/4)',
    theme: 'white',
    title: 'Ch.03 · 시각화 대시보드: 저조도 디노이저 & 이진화 벤치마크',
    notes: 'Ch.03의 CLAHE + Bilateral 자동 보정 흐름과 조명 편차 샘플 이진화 비교 대시보드입니다.',
    build(el, A) {
      vizLayout(el, A, {
        kicker: 'PART 2 · CH.03 INTERACTIVE OVERVIEW',
        heading: '<span class="ha">CLAHE + Bilateral</span> 저조도 자동 보정 파이프라인',
        href: 'viz/ch03_histogram_filter.html',
        iframeTitle: 'Ch.03 히스토그램 필터링 이진화 시각화',
        bullets: [
          '• <b>사용 이유·예시:</b> 저조도 생산 라인 품질 보정에서 반사광 과포화 없이 어두운 부품 대비를 복원합니다.',
          '• <b>이전 한계 → 해결:</b> 전역 HE 빛 번짐·블러 엣지 손실을 <b>LAB L-채널 CLAHE + Bilateral</b>로 해결합니다.',
          '• <b>정량 검증:</b> Global · Otsu · Adaptive 결과를 동일 입력으로 비교해 분리율·속도를 선택합니다.',
        ],
        noteTitle: '한계 & 보완 방향',
        note: 'Bilateral 연산 비용과 blockSize(3 이상 홀수) 튜닝이 필요하며, 결함 좌표화·비디오 처리는 Ch.04로 이어집니다.',
        links: [['doc', 'Ch.03 교안', 'docs/ch03_histogram_filter.md']],
        abbr: [['LAB', 'CIE-LAB Color Space']],
      });
    },
  });

  DECK.slide({
    id: 'ch03-code',
    part: 'p2',
    chap: 'Ch.03 코드 링크 (4/4)',
    theme: 'paper',
    title: 'Ch.03 · GitHub 코드 & 노트북 내비게이터',
    notes: 'Ch.03의 L1 노트북 4쌍과 L2 실무 스크립트 2개의 GitHub 바로가기입니다.',
    build(el, A) {
      codeNavSlide(el, A, {
        kicker: 'PART 2 · CH.03 CODE & NOTEBOOKS',
        heading: 'Ch.03 <span class="ha">코드 &amp; 노트북</span> 바로가기',
        flowSteps: [
          { badge: 'L1', title: '01 히스토그램', tone: 'blue' },
          { badge: 'L1', title: '02 HE vs CLAHE', tone: 'blue' },
          { badge: 'L1', title: '03 노이즈 필터', tone: 'blue' },
          { badge: 'L1', title: '04 Otsu/Adaptive', tone: 'blue' },
          { badge: 'L2', title: '저조도 디노이저', tone: 'green' },
          { badge: 'L2', title: '이진화 벤치마크', tone: 'green' },
        ],
        docPath: 'docs/ch03_histogram_filter.md',
        readmePath: 'chapters/ch03_histogram_filter/README.md',
        vizHref: 'viz/ch03_histogram_filter.html',
        files: [
          { level: 'L1 입문', title: '01_brightness_histogram', desc: '오버플로 한계 해결: 포화 연산·히스토그램 분포 (노이즈 증폭 주의)', output: 'comparison_brightness.png', links: [['ipynb', '.ipynb', 'chapters/ch03_histogram_filter/L1_intro/01_brightness_histogram.ipynb'], ['py', '.py', 'chapters/ch03_histogram_filter/L1_intro/01_brightness_histogram.py']] },
          { level: 'L1 입문', title: '02_he_clahe', desc: '전역 HE 과포화 극복: LAB CLAHE 비교 (clipLimit 과다 시 거침 주의)', output: 'comparison_he_clahe_lab.png', links: [['ipynb', '.ipynb', 'chapters/ch03_histogram_filter/L1_intro/02_he_clahe.ipynb'], ['py', '.py', 'chapters/ch03_histogram_filter/L1_intro/02_he_clahe.py']] },
          { level: 'L1 입문', title: '03_noise_filters', desc: '유형별 잡음 제거: Median/Bilateral PSNR (Bilateral 속도 병목 주의)', output: 'comparison_noise_filters.png', links: [['ipynb', '.ipynb', 'chapters/ch03_histogram_filter/L1_intro/03_noise_filters.ipynb'], ['py', '.py', 'chapters/ch03_histogram_filter/L1_intro/03_noise_filters.py']] },
          { level: 'L1 입문', title: '04_thresholding_otsu', desc: '고정 임계값 실패 극복: Otsu/Adaptive 비교 (blockSize 홀수 필수)', output: 'comparison_thresholding.png', links: [['ipynb', '.ipynb', 'chapters/ch03_histogram_filter/L1_intro/04_thresholding_otsu.ipynb'], ['py', '.py', 'chapters/ch03_histogram_filter/L1_intro/04_thresholding_otsu.py']] },
          { level: 'L2 실무', title: 'lowlight_denoiser', desc: '저조도 라인 보정: Gamma+Bilateral+CLAHE (고해상도 속도 점검)', output: 'denoised_comparison.png', links: [['l2', '.py', 'chapters/ch03_histogram_filter/L2_practice/lowlight_denoiser.py']] },
          { level: 'L2 실무', title: 'threshold_benchmark', desc: '현장 선정 기준: 5종 이진화 속도·분리 벤치마크 (실측 재검증 필요)', output: 'threshold_benchmark.png', links: [['l2', '.py', 'chapters/ch03_histogram_filter/L2_practice/threshold_benchmark.py']] },
        ],
        abbr: [['CLAHE', 'Contrast Limited Adaptive Histogram Equalization']],
      });
    },
  });

  // =========================================================================
  // Ch.04: 엣지·모폴로지·컨투어·비디오 (4 Slides)
  // =========================================================================
  DECK.slide({
    id: 'ch04-concept',
    part: 'p2',
    chap: 'Ch.04 개념 & 도식 (1/4)',
    theme: 'white',
    title: 'Ch.04 · 엣지 검출 → 모폴로지 → 컨투어 ROI → 멀티스레드 비디오',
    notes: '이미지에서 경계선을 따서 잡음을 지우고 결함 박스(ROI)를 추출하는 고전 파이프라인과 실시간 비디오의 Producer-Consumer 패턴을 한눈에 보여줍니다.',
    build(el, A) {
      const T = title(el, 'PART 2 · CH.04 EDGE, CONTOUR & VIDEO', '경계선에서 <span class="ha">결함 박스(ROI)</span>와 <span class="hb">비디오 스트림</span>까지', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const d1 = diagramCard(el, {
        x: 100, y: 202, w: 1720, h: 300, pad: 22,
        title: '1. 결함 후보 ROI 자동 추출 4단계',
        badge: '정지 이미지',
        badgeBg: '#FDEFD3',
        badgeFg: '#9A5B00',
        svg: UI.chainSvg([
          { badge: 'INPUT', title: '그레이스케일 이미지', sub: '전처리 완료 프레임', tone: 'slate' },
          { badge: 'STEP 1', title: 'Sobel / Canny 엣지', sub: '밝기 급변 경계 검출', tone: 'blue' },
          { badge: 'STEP 2', title: '모폴로지 연산', sub: '열기: 잡음 / 닫기: 메움', tone: 'amber' },
          { badge: 'STEP 3', title: 'Contour 윤곽선 검출', sub: '외곽선 좌표 리스트', tone: 'teal' },
          { badge: 'OUTPUT', title: '면적 필터링 ROI', sub: 'BoundingRect + JSON', tone: 'green' },
        ], { boxH: 118, gap: 48 }),
        boxH: 214,
      });
      A(d1, 'up', 0.08, { dur: 0.4 });

      const d2 = diagramCard(el, {
        x: 100, y: 524, w: 1720, h: 300, pad: 22,
        title: '2. 프레임 드롭 방지 비디오 리더 (Producer-Consumer 패턴)',
        badge: 'L3 심화',
        badgeBg: '#E6E0FF',
        badgeFg: '#5B3FD6',
        svg: UI.chainSvg([
          { badge: 'SOURCE', title: 'conveyor_3s.mp4 / CCTV', sub: '실시간 입력 스트림', tone: 'slate' },
          { badge: 'THREAD 1', title: 'Producer 스레드', sub: 'VideoCapture 읽기 전용', tone: 'blue' },
          { badge: 'BUFFER', title: 'Bounded Queue', sub: 'queue.Queue(maxsize)', tone: 'amber' },
          { badge: 'THREAD 2', title: 'Consumer 스레드', sub: '전처리 · 결함 검출', tone: 'violet' },
          { badge: 'RESULT', title: '지연·드롭 최소화', sub: 'stream_stats.json', tone: 'green' },
        ], { boxH: 118, gap: 48 }),
        boxH: 214,
      });
      A(d2, 'up', 0.18, { dur: 0.4 });

      abbr(el, [['NMS', 'Non-Maximum Suppression'], ['FPS', 'Frames Per Second']]);
    },
  });

  DECK.slide({
    id: 'ch04-table',
    part: 'p2',
    chap: 'Ch.04 비교표 (2/4)',
    theme: 'paper',
    title: 'Ch.04 · 모폴로지 연산 & 비디오 처리 전략 비교표',
    notes: '침식/팽창/열기/닫기/Blackhat 연산이 마스크 모양을 어떻게 바꾸는지와 비디오 처리 전략 3가지를 비교합니다.',
    build(el, A) {
      const T = title(el, 'PART 2 · CH.04 MORPHOLOGY & STREAMING', '<span class="ha">모폴로지 연산</span> &amp; <span class="hb">비디오 처리 전략</span> 비교표', { y: 46 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const c1 = card(el, { x: 100, y: 205, w: 920, h: 650, pad: 24 });
      c1.innerHTML = `<div class="h4" style="margin-bottom:12px">1. 모폴로지(Morphology) 핵심 연산</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="모폴로지 핵심 연산 비교표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">연산</th><th scope="col">동작 원리</th><th scope="col">시각적 효과</th></tr></thead>
            <tbody>
              <tr><th scope="row">Erosion (침식)</th><td>주변이 다 흰색일 때만 유지</td><td>흰 영역 축소, 작은 점 소거</td></tr>
              <tr><th scope="row">Dilation (팽창)</th><td>하나라도 흰색이면 확장</td><td>흰 영역 확대, 끊김 연결</td></tr>
              <tr><th scope="row">Opening (열기)</th><td>침식 → 팽창</td><td><b>배경 흰 잡음 제거</b> (크기 유지)</td></tr>
              <tr><th scope="row">Closing (닫기)</th><td>팽창 → 침식</td><td><b>내부 검은 구멍 메움</b></td></tr>
              <tr><th scope="row">Blackhat</th><td>Closing − 원본</td><td>밝은 금속 위 어두운 스크래치 강조</td></tr>
            </tbody>
          </table>
        </div>`;
      A(c1, 'up', 0.1, { dur: 0.42 });

      const c2 = card(el, { x: 1050, y: 205, w: 770, h: 650, pad: 24 });
      c2.innerHTML = `<div class="h4" style="margin-bottom:12px">2. 비디오 프레임 처리 3전략</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="비디오 처리 전략 비교표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">전략</th><th scope="col">특징 / 추천 상황</th></tr></thead>
            <tbody>
              <tr><th scope="row">단일 루프 리더</th><td>가장 단순. 오프라인 짧은 영상 메타정보·프레임 확인에 적합</td></tr>
              <tr><th scope="row">모션 키프레임</th><td>이전 프레임과의 차이로 <b>움직임이 큰 프레임만</b> 선별 저장 (중복 데이터 절약)</td></tr>
              <tr><th scope="row">멀티스레드 큐</th><td>I/O 읽기와 이미지 처리를 병렬 분리해 실시간 스트림 지연·드롭 방지</td></tr>
            </tbody>
          </table>
        </div>
        <div class="mini-card" style="margin-top:18px"><strong>한계 &amp; 보완책</strong><span>GIL 제약·메모리 폭주 방지 위해 <code>maxsize</code> 제한·<code>cap.release()</code> 필수.</span></div>`;
      A(c2, 'up', 0.18, { dur: 0.42 });

      abbr(el, [['I/O', 'Input / Output'], ['ROI', 'Region of Interest']]);
    },
  });

  DECK.slide({
    id: 'ch04-viz',
    part: 'p2',
    chap: 'Ch.04 시각화 (3/4)',
    theme: 'white',
    title: 'Ch.04 · 시각화 대시보드: 결함 ROI 추출 & 멀티스레드 스트림',
    notes: 'Blackhat + Otsu + Contour 결함 추출과 threading + queue 멀티스레드 스트림 리더의 핵심 구조를 대시보드로 확인합니다.',
    build(el, A) {
      vizLayout(el, A, {
        kicker: 'PART 2 · CH.04 INTERACTIVE OVERVIEW',
        heading: '결함 후보 <span class="ha">ROI 추출</span> &amp; 멀티스레드 스트림',
        href: 'viz/ch04_edge_contour_video.html',
        iframeTitle: 'Ch.04 엣지 모폴로지 컨투어 비디오 시각화',
        bullets: [
          '• <b>사용 이유·예시:</b> PCB/금속 결함 후보 ROI 자동 크롭과 컨베이어 CCTV 프레임 드롭 방지에 쓰입니다.',
          '• <b>이전 한계 → 해결:</b> 픽셀 마스크 한계와 단일 루프 병목을 <b>Contour 면적 필터·Queue 분리</b>로 해결합니다.',
          '• <b>라벨링 비용 절감:</b> 정적 중복 프레임을 <code>absdiff</code> 모션 샘플링으로 건너뛰어 검수 효율을 높입니다.',
        ],
        noteTitle: '한계 & 보완 방향',
        note: '복잡한 텍스처가 결함으로 오탐될 수 있어 딥러닝 판별기 결합이 필요하며, 라벨 규격 통합은 Ch.05로 이어집니다.',
        links: [['doc', 'Ch.04 교안', 'docs/ch04_edge_contour_video.md']],
        abbr: [['JSON', 'JavaScript Object Notation']],
      });
    },
  });

  DECK.slide({
    id: 'ch04-code',
    part: 'p2',
    chap: 'Ch.04 코드 링크 (4/4)',
    theme: 'paper',
    title: 'Ch.04 · GitHub 코드 & 노트북 내비게이터',
    notes: 'Ch.04의 L1 노트북 4쌍, L2 실무 2개, L3 심화 1개 GitHub 바로가기입니다.',
    build(el, A) {
      codeNavSlide(el, A, {
        kicker: 'PART 2 · CH.04 CODE & NOTEBOOKS',
        heading: 'Ch.04 <span class="ha">코드 &amp; 노트북</span> 바로가기',
        flowSteps: [
          { badge: 'L1', title: '01 Sobel/Canny', tone: 'blue' },
          { badge: 'L1', title: '02 모폴로지', tone: 'blue' },
          { badge: 'L1', title: '03 Contour BBox', tone: 'blue' },
          { badge: 'L1', title: '04 VideoCapture', tone: 'blue' },
          { badge: 'L2', title: '결함 ROI 추출', tone: 'green' },
          { badge: 'L3', title: '멀티스레드 큐', tone: 'violet' },
        ],
        docPath: 'docs/ch04_edge_contour_video.md',
        readmePath: 'chapters/ch04_edge_contour_video/README.md',
        vizHref: 'viz/ch04_edge_contour_video.html',
        files: [
          { level: 'L1 입문', title: '01_sobel_canny_edge', desc: 'PCB·금속 경계 추출: Sobel/Canny 비교 (저대비 임계값 민감 주의)', output: 'comparison_edges.png', links: [['ipynb', '.ipynb', 'chapters/ch04_edge_contour_video/L1_intro/01_sobel_canny_edge.ipynb'], ['py', '.py', 'chapters/ch04_edge_contour_video/L1_intro/01_sobel_canny_edge.py']] },
          { level: 'L1 입문', title: '02_morphology_ops', desc: '이진 마스크 잡음 정리: 열기/닫기 (과도 반복 시 미세 결함 소실)', output: 'comparison_morphology.png', links: [['ipynb', '.ipynb', 'chapters/ch04_edge_contour_video/L1_intro/02_morphology_ops.ipynb'], ['py', '.py', 'chapters/ch04_edge_contour_video/L1_intro/02_morphology_ops.py']] },
          { level: 'L1 입문', title: '03_contour_bbox', desc: '마스크 좌표화 한계 해결: 면적 필터·BoundingRect (오탐 필터 필요)', output: 'contour_bboxes.png', links: [['ipynb', '.ipynb', 'chapters/ch04_edge_contour_video/L1_intro/03_contour_bbox.ipynb'], ['py', '.py', 'chapters/ch04_edge_contour_video/L1_intro/03_contour_bbox.py']] },
          { level: 'L1 입문', title: '04_video_frame_reader', desc: '비디오 기본 메타·추출: VideoCapture (I/O 병목 → L3 큐 보완)', output: 'video_frames_grid.png', links: [['ipynb', '.ipynb', 'chapters/ch04_edge_contour_video/L1_intro/04_video_frame_reader.ipynb'], ['py', '.py', 'chapters/ch04_edge_contour_video/L1_intro/04_video_frame_reader.py']] },
          { level: 'L2 실무', title: 'defect_roi_extractor', desc: '결함 후보 자동 수집: Blackhat+Contour 크롭 (텍스처 오탐 주의)', output: 'defect_rois.json', links: [['l2', '.py', 'chapters/ch04_edge_contour_video/L2_practice/defect_roi_extractor.py']] },
          { level: 'L2 실무', title: 'video_motion_frame_sampler', desc: '중복 프레임 절감: 모션 키프레임 선별 (조명 깜빡임 임계값 주의)', output: 'motion_keyframes.json', links: [['l2', '.py', 'chapters/ch04_edge_contour_video/L2_practice/video_motion_frame_sampler.py']] },
          { level: 'L3 심화', title: 'multithread_stream_reader', desc: '프레임 드롭 방지: Producer-Consumer 큐 (GIL·재연결 보강 필요)', output: 'stream_stats.json', links: [['l3', '.py', 'chapters/ch04_edge_contour_video/L3_advanced/multithread_stream_reader.py']] },
        ],
        abbr: [['FPS', 'Frames Per Second'], ['ROI', 'Region of Interest']],
      });
    },
  });
})();
