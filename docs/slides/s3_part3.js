(function () {
  const { title, card, abbr, diagramCard, partDividerSlide, vizLayout, codeNavSlide } = UI;

  // Part 3 Divider
  DECK.slide({
    id: 'p3-intro',
    part: 'p3',
    chap: 'Part 3 인트로',
    theme: 'ink',
    dots: true,
    title: 'Part 3 · 데이터셋 포맷·EDA & 증강 파이프라인 (Ch.05~06)',
    notes: 'Part 3에서는 객체탐지 3대 어노테이션 포맷을 자유롭게 변환하고 라벨 결함을 EDA로 잡은 뒤, AlbumentationsX로 BBox가 밀리지 않는 증강 텐서를 만듭니다.',
    build(el, A) {
      partDividerSlide(el, A, {
        kicker: 'PART 3 · CH.05 ~ CH.06',
        heading: '데이터셋 EDA &amp; <span class="hv">증강 파이프라인</span>',
        badge: '2 Chapters · 8 Slides',
        badgeBg: 'rgba(124,92,255,.24)',
        badgeFg: '#D8CEFF',
        diagramTitle: 'Part 3 처리 흐름',
        steps: [
          { badge: '01', title: '3대 라벨 입력', sub: 'VOC · COCO · YOLO', tone: 'slate' },
          { badge: '02', title: 'Ch.05 포맷 통합', sub: '변환 + data.yaml', tone: 'blue' },
          { badge: '03', title: '4대 결함 EDA', sub: '불균형·누락·이탈 점검', tone: 'red' },
          { badge: '04', title: 'Ch.06 동기화 증강', sub: 'AlbumentationsX + BBox', tone: 'violet' },
          { badge: '05', title: '정규화 · 텐서 변환', sub: 'ImageNet · NCHW', tone: 'amber' },
          { badge: '06', title: '시드 재현성 감사', sub: 'SHA-256 · 학습 투입', tone: 'green' },
        ],
        tableTitle: 'Part 3 포함 챕터',
        rows: [
          ['Ch.05', '데이터셋 포맷과 EDA', 'VOC/COCO/YOLO 좌표 변환 및 4대 라벨 결함 진단', 'chapters/ch05_dataset_format_eda'],
          ['Ch.06', '데이터 증강 파이프라인', '정규화·텐서, BBox 동기화 증강, 재현성 감사', 'chapters/ch06_augmentation_pipeline'],
        ],
        highlights: [
          ['학습 전 필수 검문', '범위 밖 박스나 빈 라벨 하나가 YOLO 학습 오류·성능 저하를 유발'],
          ['증강 최대 사고 방지', '회전·반전 시 이미지와 BBox 좌표를 반드시 함께 변환해야 함'],
        ],
        callout: '데이터셋이 크고 모델이 좋아도, "틀린 라벨"이나 "밀린 박스"가 들어가면 어떻게 될까?',
        abbr: [['EDA', 'Exploratory Data Analysis'], ['BBox', 'Bounding Box']],
      });
    },
  });

  // =========================================================================
  // Ch.05: 비전 데이터셋 포맷과 EDA (4 Slides)
  // =========================================================================
  DECK.slide({
    id: 'ch05-concept',
    part: 'p3',
    chap: 'Ch.05 개념 & 도식 (1/4)',
    theme: 'white',
    title: 'Ch.05 · 하나의 바운딩박스로 이해하는 VOC · COCO · YOLO 좌표',
    notes: '같은 물체 하나를 Pascal VOC, COCO, YOLO가 어떻게 다른 숫자로 표현하는지 SVG 좌표 그림 하나로 직관적으로 비교합니다.',
    build(el, A) {
      const T = title(el, 'PART 3 · CH.05 ANNOTATION FORMATS', '같은 박스 하나를 표현하는 <span class="hv">3가지 좌표 언어</span>', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const svgCard = card(el, { x: 100, y: 205, w: 1720, h: 615, pad: 24 });
      svgCard.innerHTML = `<div class="svg-diagram-wrap" style="height:560px">
        <svg viewBox="0 0 1600 470" role="img" aria-label="Pascal VOC, COCO, YOLO 바운딩박스 좌표 표현 비교 도식">
          <!-- Image canvas -->
          <rect x="30" y="25" width="600" height="420" rx="16" fill="#F1F5F9" stroke="#64748B" stroke-width="2.5"/>
          <text x="330" y="56" text-anchor="middle" font-size="18" font-weight="800" fill="#0F1B3D">예시 이미지 크기: W = 640 px, H = 480 px</text>
          <!-- Bounding box -->
          <rect x="200" y="135" width="220" height="190" rx="6" fill="rgba(124,92,255,0.16)" stroke="#7C5CFF" stroke-width="3.5"/>
          <!-- Corners & center -->
          <circle cx="200" cy="135" r="8" fill="#EF4444"/>
          <text x="190" y="122" text-anchor="end" font-size="15" font-weight="800" fill="#B91C1C">(xmin, ymin)</text>
          <text x="190" y="142" text-anchor="end" font-size="14" font-family="JetBrains Mono" fill="#B91C1C">(160, 120)</text>

          <circle cx="420" cy="325" r="8" fill="#2563EB"/>
          <text x="430" y="324" text-anchor="start" font-size="15" font-weight="800" fill="#1D4ED8">(xmax, ymax)</text>
          <text x="430" y="344" text-anchor="start" font-size="14" font-family="JetBrains Mono" fill="#1D4ED8">(360, 300)</text>

          <circle cx="310" cy="230" r="8" fill="#0B8A5F"/>
          <text x="310" y="214" text-anchor="middle" font-size="15" font-weight="800" fill="#065F46">중심 (cx, cy)</text>
          <text x="310" y="256" text-anchor="middle" font-size="14" font-family="JetBrains Mono" fill="#065F46">(260, 210)</text>

          <text x="310" y="352" text-anchor="middle" font-size="16" font-weight="700" fill="#5B3FD6">w = 200 px, h = 180 px</text>

          <!-- Format cards -->
          <rect x="680" y="25" width="890" height="125" rx="16" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
          <text x="715" y="65" font-size="21" font-weight="800" fill="#B91C1C">1. Pascal VOC (XML · 이미지당 1파일)</text>
          <text x="715" y="102" font-size="16.5" font-family="JetBrains Mono" fill="#7F1D1D">xmin=160, ymin=120, xmax=360, ymax=300  (절대 픽셀 두 모서리)</text>
          <text x="715" y="130" font-size="15" fill="#991B1B">장점: 사람이 읽기 쉬움 · 단점: 이미지가 많아지면 XML 파일 관리가 번거로움</text>

          <rect x="680" y="172" width="890" height="125" rx="16" fill="#EFF6FF" stroke="#93C5FD" stroke-width="2"/>
          <text x="715" y="212" font-size="21" font-weight="800" fill="#1D4ED8">2. COCO (JSON · 전체 데이터셋 통합 1파일)</text>
          <text x="715" y="249" font-size="16.5" font-family="JetBrains Mono" fill="#1E3A8A">bbox = [160, 120, 200, 180]  (좌상단 x, y + 너비 w, 높이 h)</text>
          <text x="715" y="277" font-size="15" fill="#1E40AF">장점: 학계·산업 표준 (images / annotations / categories 3단 구조)</text>

          <rect x="680" y="319" width="890" height="125" rx="16" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="2"/>
          <text x="715" y="359" font-size="21" font-weight="800" fill="#065F46">3. YOLO (TXT · 이미지당 1파일 + data.yaml)</text>
          <text x="715" y="396" font-size="16.5" font-family="JetBrains Mono" fill="#064E3B">class=0  cx=0.406  cy=0.438  w=0.313  h=0.375  (0~1 정규화!)</text>
          <text x="715" y="424" font-size="15" fill="#047857">장점: 이미지 크기를 바꿔도 비율 좌표가 그대로 유지되어 학습에 즉시 사용</text>
        </svg>
      </div>`;
      A(svgCard, 'up', 0.1, { dur: 0.42 });

      const call = document.createElement('div');
      call.className = 'key-callout';
      call.innerHTML = `<span class="kc-badge">주의</span><span>COCO는 <code>category_id</code>가 1부터 시작하는 경우가 많지만, <b>YOLO 클래스 번호는 항상 0부터 시작</b>합니다.</span>`;
      el.appendChild(call);
      A(call, 'up', 0.24, { dur: 0.4 });

      abbr(el, [['VOC', 'Pascal Visual Object Classes'], ['COCO', 'Common Objects in Context'], ['YOLO', 'You Only Look Once']]);
    },
  });

  DECK.slide({
    id: 'ch05-table',
    part: 'p3',
    chap: 'Ch.05 비교표 (2/4)',
    theme: 'paper',
    title: 'Ch.05 · 3대 어노테이션 규격표 & EDA 4대 결함 진단표',
    notes: '모델 학습 버튼을 누르기 전에 반드시 점검해야 할 4가지 라벨 결함(클래스 불균형, 누락 라벨, 초소형 박스, 범위 이탈 박스)을 정리합니다.',
    build(el, A) {
      const T = title(el, 'PART 3 · CH.05 FORMATS & EDA CHECKLIST', '학습 전 반드시 잡아야 할 <span class="hv">4대 라벨 결함(EDA)</span>', { y: 46 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const c1 = card(el, { x: 100, y: 205, w: 1720, h: 270, pad: 22 });
      c1.innerHTML = `<div class="h4" style="margin-bottom:10px">1. 3대 포맷 핵심 규격 비교</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="3대 어노테이션 포맷 규격표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">포맷</th><th scope="col">좌표 형식</th><th scope="col">단위</th><th scope="col">클래스 ID</th><th scope="col">파일 구성</th></tr></thead>
            <tbody>
              <tr><th scope="row">Pascal VOC</th><td><code>xmin, ymin, xmax, ymax</code></td><td>픽셀</td><td>문자열 이름</td><td>이미지별 XML</td></tr>
              <tr><th scope="row">COCO</th><td><code>x, y, width, height</code></td><td>픽셀</td><td>정수 ID (흔히 1~)</td><td>단일 JSON 파일</td></tr>
              <tr><th scope="row">YOLO</th><td><code>cx, cy, w, h</code></td><td>0~1 비율</td><td>0-indexed 정수</td><td>이미지별 TXT + <code>data.yaml</code></td></tr>
            </tbody>
          </table>
        </div>`;
      A(c1, 'up', 0.08, { dur: 0.4 });

      const c2 = card(el, { x: 100, y: 500, w: 1720, h: 385, pad: 22 });
      c2.innerHTML = `<div class="h4" style="margin-bottom:10px">2. EDA 자동 검증기가 찾아내는 4대 데이터 결함</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="EDA 4대 결함 진단표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col" style="width:230px">결함 유형</th><th scope="col">현상 예시</th><th scope="col">학습에 미치는 악영향</th><th scope="col" style="width:280px">조치 방법</th></tr></thead>
            <tbody>
              <tr><th scope="row">클래스 불균형</th><td>red_cap 100개 vs dent 5개</td><td>소수 결함 클래스를 아예 놓침</td><td>증강·가중치·재수집</td></tr>
              <tr><th scope="row">누락 라벨</th><td>결함 사진인데 라벨 파일이 비어있음</td><td>모델이 결함을 "배경"으로 오학습</td><td>배경 확인 후 라벨 보완/삭제</td></tr>
              <tr><th scope="row">초소형 박스</th><td>너비·높이 3×3 px 이하 점 박스</td><td>라벨링 실수 노이즈, 학습 불안정</td><td>최소 면적 임계값 필터링</td></tr>
              <tr><th scope="row">범위 이탈 박스</th><td><code>x+w &gt; 640</code> 또는 음수 좌표</td><td>변환·학습 중 예외 오류 발생</td><td>이미지 경계로 Clip 보정</td></tr>
            </tbody>
          </table>
        </div>`;
      A(c2, 'up', 0.16, { dur: 0.42 });

      abbr(el, [['EDA', 'Exploratory Data Analysis (탐색적 데이터 분석)'], ['YAML', 'YAML Ain\'t Markup Language']]);
    },
  });

  DECK.slide({
    id: 'ch05-viz',
    part: 'p3',
    chap: 'Ch.05 시각화 (3/4)',
    theme: 'white',
    title: 'Ch.05 · 시각화 대시보드: COCO→YOLO 변환 & EDA 검증기',
    notes: 'COCO JSON을 YOLO TXT와 data.yaml로 변환하고 엣지 케이스 결함을 자동으로 찾아내는 파이프라인입니다.',
    build(el, A) {
      vizLayout(el, A, {
        kicker: 'PART 3 · CH.05 INTERACTIVE OVERVIEW',
        heading: '<span class="hv">COCO → YOLO</span> 변환과 자동 EDA 리포트',
        href: 'viz/ch05_dataset_format_eda.html',
        iframeTitle: 'Ch.05 비전 데이터셋 포맷과 EDA 시각화',
        bullets: [
          '• <b>샘플 속 숨은 결함:</b> <code>coco_instances.json</code>에는 초소형(3×3) 박스, 범위 이탈 박스, 라벨 누락 이미지가 일부러 들어 있습니다.',
          '• <b>자동 클리핑 변환:</b> 변환 CLI가 이미지 경계 밖 좌표를 안전하게 잘라내고(<code>clip</code>) <code>data.yaml</code>까지 한 번에 만듭니다.',
          '• <b>라벨 검수 우선:</b> 모델 성능을 1% 올리기 전에 데이터 결함 1건을 고치는 것이 훨씬 빠르고 확실합니다.',
        ],
        noteTitle: '초급자 체크포인트',
        note: '변환 후 반드시 몇 장을 샘플로 뽑아 박스가 정확한 위치에 그려졌는지 눈으로 확인하세요.',
        links: [['doc', 'Ch.05 교안', 'docs/ch05_dataset_format_eda.md']],
        abbr: [['CLI', 'Command-Line Interface']],
      });
    },
  });

  DECK.slide({
    id: 'ch05-code',
    part: 'p3',
    chap: 'Ch.05 코드 링크 (4/4)',
    theme: 'paper',
    title: 'Ch.05 · GitHub 코드 & 노트북 내비게이터',
    notes: 'Ch.05의 VOC/COCO/YOLO 파싱 노트북과 변환기/검증기 CLI 링크 모음입니다.',
    build(el, A) {
      codeNavSlide(el, A, {
        kicker: 'PART 3 · CH.05 CODE & NOTEBOOKS',
        heading: 'Ch.05 <span class="hv">코드 &amp; 노트북</span> 바로가기',
        flowSteps: [
          { badge: 'L1', title: '01 VOC XML', tone: 'blue' },
          { badge: 'L1', title: '02 COCO JSON', tone: 'blue' },
          { badge: 'L1', title: '03 YOLO TXT', tone: 'blue' },
          { badge: 'L2', title: 'COCO → YOLO CLI', tone: 'green' },
          { badge: 'L2', title: 'EDA 자동 검증기', tone: 'green' },
        ],
        docPath: 'docs/ch05_dataset_format_eda.md',
        readmePath: 'chapters/ch05_dataset_format_eda/README.md',
        vizHref: 'viz/ch05_dataset_format_eda.html',
        files: [
          { level: 'L1 입문', title: '01_voc_xml_parse', desc: 'Pascal VOC XML 파싱 및 바운딩박스 시각화', output: 'voc_parsed_preview.png', links: [['ipynb', '.ipynb', 'chapters/ch05_dataset_format_eda/L1_intro/01_voc_xml_parse.ipynb'], ['py', '.py', 'chapters/ch05_dataset_format_eda/L1_intro/01_voc_xml_parse.py']] },
          { level: 'L1 입문', title: '02_coco_json_explore', desc: 'COCO JSON 3단 구조(images/annotations/categories) 탐색', output: 'coco_summary.json', links: [['ipynb', '.ipynb', 'chapters/ch05_dataset_format_eda/L1_intro/02_coco_json_explore.ipynb'], ['py', '.py', 'chapters/ch05_dataset_format_eda/L1_intro/02_coco_json_explore.py']] },
          { level: 'L1 입문', title: '03_yolo_txt_format', desc: 'YOLO 정규화 좌표(cx,cy,w,h) ↔ 픽셀 좌표 상호 변환', output: 'yolo_roundtrip.png', links: [['ipynb', '.ipynb', 'chapters/ch05_dataset_format_eda/L1_intro/03_yolo_txt_format.ipynb'], ['py', '.py', 'chapters/ch05_dataset_format_eda/L1_intro/03_yolo_txt_format.py']] },
          { level: 'L2 실무', title: 'coco_to_yolo_converter', desc: '경계 클리핑 포함 COCO JSON → YOLO TXT & data.yaml 변환 CLI', output: 'yolo_converted/data.yaml', links: [['l2', '.py', 'chapters/ch05_dataset_format_eda/L2_practice/coco_to_yolo_converter.py']] },
          { level: 'L2 실무', title: 'dataset_eda_validator', desc: '클래스 불균형·누락·초소형·범위 이탈 박스 자동 진단 리포트', output: 'eda_report.json', links: [['l2', '.py', 'chapters/ch05_dataset_format_eda/L2_practice/dataset_eda_validator.py']] },
        ],
        abbr: [['EDA', 'Exploratory Data Analysis']],
      });
    },
  });

  // =========================================================================
  // Ch.06: 데이터 증강 파이프라인 (4 Slides)
  // =========================================================================
  DECK.slide({
    id: 'ch06-concept',
    part: 'p3',
    chap: 'Ch.06 개념 & 도식 (1/4)',
    theme: 'white',
    title: 'Ch.06 · 정규화 텐서 변환 & AlbumentationsX BBox 동기화 증강',
    notes: '원본 uint8 BGR 이미지를 PyTorch 표준 NCHW float32 텐서로 바꾸는 과정과 기하 증강 시 BBox를 동시 변환해야 하는 이유를 도식으로 설명합니다.',
    build(el, A) {
      const T = title(el, 'PART 3 · CH.06 AUGMENTATION PIPELINE', '박스가 밀리지 않는 <span class="hv">동기화 증강</span> &amp; 텐서 변환', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const d1 = diagramCard(el, {
        x: 100, y: 202, w: 1720, h: 268, pad: 22,
        title: '1. OpenCV 이미지 → PyTorch 입력 텐서 변환 4단계',
        svg: UI.chainSvg([
          { badge: 'INPUT', title: 'OpenCV 원본', sub: '(H, W, 3) BGR · uint8', tone: 'slate' },
          { badge: 'STEP 1', title: 'BGR → RGB', sub: '색 채널 순서 정렬', tone: 'blue' },
          { badge: 'STEP 2', title: 'Min-Max [0, 1]', sub: '÷ 255.0 (float32)', tone: 'teal' },
          { badge: 'STEP 3', title: 'ImageNet 표준화', sub: '(x - mean) / std', tone: 'amber' },
          { badge: 'OUTPUT', title: '축 변환 · 배치', sub: '(1, 3, H, W) NCHW', tone: 'green' },
        ], { boxH: 114, gap: 50 }),
        boxH: 184,
      });
      A(d1, 'up', 0.08, { dur: 0.4 });

      const svgCard = card(el, { x: 100, y: 492, w: 1720, h: 344, pad: 22 });
      svgCard.innerHTML = `<div class="h4" style="margin-bottom:8px">2. 이미지와 BBox 동기화 증강 (AlbumentationsX)</div>
        <div class="svg-diagram-wrap" style="height:265px">
          <svg viewBox="0 0 1560 230" role="img" aria-label="기하 증강 시 BBox 미동기화 실패 vs AlbumentationsX 동기화 성공 비교 도식">
            <rect x="20" y="15" width="460" height="200" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
            <text x="250" y="46" text-anchor="middle" font-size="18" font-weight="800" fill="#0F1B3D">원본 이미지 + 정답 박스</text>
            <rect x="90" y="72" width="120" height="100" rx="8" fill="#DBEAFE" stroke="#2563EB" stroke-width="3"/>
            <circle cx="150" cy="122" r="24" fill="#EF4444"/>
            <text x="330" y="128" font-size="16" font-weight="700" fill="#334155">좌우 반전 적용 →</text>

            <rect x="550" y="15" width="460" height="200" rx="14" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
            <text x="780" y="46" text-anchor="middle" font-size="18" font-weight="800" fill="#B91C1C">잘못된 예 (이미지만 반전)</text>
            <rect x="620" y="72" width="120" height="100" rx="8" fill="none" stroke="#EF4444" stroke-dasharray="6,4" stroke-width="3"/>
            <circle cx="880" cy="122" r="24" fill="#EF4444"/>
            <text x="780" y="198" text-anchor="middle" font-size="15" font-weight="700" fill="#B91C1C">정답 박스가 허공에 남음!</text>

            <rect x="1080" y="15" width="460" height="200" rx="14" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="2"/>
            <text x="1310" y="46" text-anchor="middle" font-size="18" font-weight="800" fill="#065F46">올바른 예 (AlbumentationsX)</text>
            <rect x="1350" y="72" width="120" height="100" rx="8" fill="#D5F2E6" stroke="#0B8A5F" stroke-width="3"/>
            <circle cx="1410" cy="122" r="24" fill="#EF4444"/>
            <text x="1310" y="198" text-anchor="middle" font-size="15" font-weight="700" fill="#065F46">박스 자동 이동 + min_visibility 필터!</text>
          </svg>
        </div>`;
      A(svgCard, 'up', 0.18, { dur: 0.4 });

      abbr(el, [['NCHW', 'Batch-Channel-Height-Width'], ['BBox', 'Bounding Box']]);
    },
  });

  DECK.slide({
    id: 'ch06-table',
    part: 'p3',
    chap: 'Ch.06 비교표 (2/4)',
    theme: 'paper',
    title: 'Ch.06 · 광학 vs 기하 증강 & 정규화 방식 비교표',
    notes: '증강이 BBox 좌표에 미치는 영향과 Min-Max vs ImageNet 표준화를 언제 쓰는지 비교합니다.',
    build(el, A) {
      const T = title(el, 'PART 3 · CH.06 AUGMENTATION & NORMALIZATION', '<span class="hv">광학 vs 기하 증강</span> &amp; 정규화 선택표', { y: 46 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const c1 = card(el, { x: 100, y: 205, w: 920, h: 650, pad: 24 });
      c1.innerHTML = `<div class="h4" style="margin-bottom:12px">1. 광학 증강 vs 기하 증강</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="광학 증강과 기하 증강 비교표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">구분</th><th scope="col">대표 변환</th><th scope="col">BBox 변화</th><th scope="col">주의할 점</th></tr></thead>
            <tbody>
              <tr><th scope="row">광학 증강</th><td>밝기·대비·블러·색조</td><td>변화 없음</td><td>과하면 원본 색상 의미 손상</td></tr>
              <tr><th scope="row">기하 증강</th><td>좌우반전·회전·아핀</td><td><b>좌표 재계산!</b></td><td>AlbumentationsX <code>bbox_params</code> 필수</td></tr>
              <tr><th scope="row">잘림 방어</th><td><code>min_visibility=0.3</code></td><td>작은 박스 제거</td><td>화면 밖으로 잘려 나간 라벨 자동 삭제</td></tr>
            </tbody>
          </table>
        </div>`;
      A(c1, 'up', 0.1, { dur: 0.42 });

      const c2 = card(el, { x: 1050, y: 205, w: 770, h: 650, pad: 24 });
      c2.innerHTML = `<div class="h4" style="margin-bottom:12px">2. 정규화(Normalization) 2종</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="정규화 방식 비교표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">방식</th><th scope="col">결과 범위 &amp; 용도</th></tr></thead>
            <tbody>
              <tr><th scope="row">Min-Max</th><td><code>[0.0, 1.0]</code> (÷ 255.0)<br>직접 처음부터 학습(scratch)할 때</td></tr>
              <tr><th scope="row">ImageNet 표준화</th><td>평균 <code>[0.485, 0.456, 0.406]</code><br>표준편차 <code>[0.229, 0.224, 0.225]</code><br><b>사전학습 모델(ResNet·ViT) 전이학습 필수!</b></td></tr>
            </tbody>
          </table>
        </div>
        <div class="mini-card" style="margin-top:18px"><strong>L3 결정론적 증강 감사</strong><span>동일 <code>seed</code>로 두 번 실행해 SHA-256 해시가 같은지 확인하면 실험 재현성이 보장됩니다.</span></div>`;
      A(c2, 'up', 0.18, { dur: 0.42 });

      abbr(el, [['SHA-256', 'Secure Hash Algorithm 256-bit (동일성 지문)']]);
    },
  });

  DECK.slide({
    id: 'ch06-viz',
    part: 'p3',
    chap: 'Ch.06 시각화 (3/4)',
    theme: 'white',
    title: 'Ch.06 · 시각화 대시보드: E2E 전처리 & 결정론적 증강 감사',
    notes: '원본 정제 → BBox 동기화 증강 → 재현성 감사로 이어지는 End-to-End 파이프라인입니다.',
    build(el, A) {
      vizLayout(el, A, {
        kicker: 'PART 3 · CH.06 INTERACTIVE OVERVIEW',
        heading: '정제부터 증강까지 <span class="hv">E2E 파이프라인</span>',
        href: 'viz/ch06_augmentation_pipeline.html',
        iframeTitle: 'Ch.06 데이터 증강 파이프라인 시각화',
        bullets: [
          '• <b>AlbumentationsX 호환:</b> <code>HorizontalFlip</code>, <code>RandomBrightnessContrast(brightness_range=...)</code>, <code>Affine</code>, <code>GaussianBlur(blur_range=...)</code> 최신 API 사용.',
          '• <b>원클릭 E2E 실행기:</b> 원본 → CLAHE/블러 정제 → 증강 → 비교 리포트 그리드를 한 번에 저장합니다.',
          '• <b>시드 재현성 감사:</b> 팀원이 같은 결과로 디버깅할 수 있도록 <code>seed</code> 고정과 박스 유효성을 JSON으로 증명합니다.',
        ],
        noteTitle: '초급자 체크포인트',
        note: '좌우 반전 후 숫자가 거꾸로 읽히는 계기판처럼, <b>도메인 의미가 깨지는 증강</b>은 꺼두세요.',
        links: [['doc', 'Ch.06 교안', 'docs/ch06_augmentation_pipeline.md']],
        abbr: [['E2E', 'End-to-End']],
      });
    },
  });

  DECK.slide({
    id: 'ch06-code',
    part: 'p3',
    chap: 'Ch.06 코드 링크 (4/4)',
    theme: 'paper',
    title: 'Ch.06 · GitHub 코드 & 노트북 내비게이터',
    notes: 'Ch.06의 L1 노트북 2쌍, L2 실무 2개, L3 심화 1개 GitHub 바로가기입니다.',
    build(el, A) {
      codeNavSlide(el, A, {
        kicker: 'PART 3 · CH.06 CODE & NOTEBOOKS',
        heading: 'Ch.06 <span class="hv">코드 &amp; 노트북</span> 바로가기',
        flowSteps: [
          { badge: 'L1', title: '01 정규화·텐서', tone: 'blue' },
          { badge: 'L1', title: '02 AlbumentationsX', tone: 'blue' },
          { badge: 'L2', title: 'BBox 동기화 증강', tone: 'green' },
          { badge: 'L2', title: 'E2E 전처리 실행기', tone: 'green' },
          { badge: 'L3', title: '결정론적 감사', tone: 'violet' },
        ],
        docPath: 'docs/ch06_augmentation_pipeline.md',
        readmePath: 'chapters/ch06_augmentation_pipeline/README.md',
        vizHref: 'viz/ch06_augmentation_pipeline.html',
        files: [
          { level: 'L1 입문', title: '01_normalization_tensor', desc: 'Min-Max, ImageNet Mean/Std 정규화 및 NCHW 텐서 왕복 검증', output: 'normalization_compare.png', links: [['ipynb', '.ipynb', 'chapters/ch06_augmentation_pipeline/L1_intro/01_normalization_tensor.ipynb'], ['py', '.py', 'chapters/ch06_augmentation_pipeline/L1_intro/01_normalization_tensor.py']] },
          { level: 'L1 입문', title: '02_albumentations_basic', desc: 'AlbumentationsX 기하·광학 증강 개별 적용 시각화', output: 'albumentations_basic.png', links: [['ipynb', '.ipynb', 'chapters/ch06_augmentation_pipeline/L1_intro/02_albumentations_basic.ipynb'], ['py', '.py', 'chapters/ch06_augmentation_pipeline/L1_intro/02_albumentations_basic.py']] },
          { level: 'L2 실무', title: 'bbox_sync_augmentor', desc: 'COCO bbox 동기화 및 min_visibility=0.3 필터 증강 파이프라인', output: 'bbox_sync_aug.png', links: [['l2', '.py', 'chapters/ch06_augmentation_pipeline/L2_practice/bbox_sync_augmentor.py']] },
          { level: 'L2 실무', title: 'e2e_preprocess_runner', desc: '원본 정제 → 증강 → 시각화 리포트 그리드 원클릭 실행기', output: 'e2e_report_grid.png', links: [['l2', '.py', 'chapters/ch06_augmentation_pipeline/L2_practice/e2e_preprocess_runner.py']] },
          { level: 'L3 심화', title: 'deterministic_aug_audit', desc: 'seed 고정 SHA-256 재현성 & 바운딩박스 경계 유효성 감사 JSON', output: 'aug_audit_report.json', links: [['l3', '.py', 'chapters/ch06_augmentation_pipeline/L3_advanced/deterministic_aug_audit.py']] },
        ],
        abbr: [['NCHW', 'Batch-Channel-Height-Width'], ['SHA-256', 'Secure Hash Algorithm 256-bit']],
      });
    },
  });
})();
