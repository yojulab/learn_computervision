(function () {
  const { h } = DECK;
  const { title, card, chip, abbr, codeLinkPill, diagramCard } = UI;

  const REPO_URL = 'https://github.com/yojulab/learn_cv_preprocessing';

  DECK.part('prologue', 'Prologue · 입문 오리엔테이션 (4장)', '#2F6BFF');

  DECK.slide({
    id: 'prologue-profile',
    part: 'prologue',
    chap: '강사 소개 & 과정 안내',
    theme: 'paper',
    title: "Let's AX. — 오상훈 대표 프로필 & 초급자 수강 가이드",
    notes: '강사 소개와 함께 Python 기초만 알고 있어도 OpenCV·Albumentations 전처리를 차근차근 따라올 수 있도록 설계된 Book 2 구성을 안내합니다.',
    build(el, A) {
      const T = title(el, "LET'S AX. · BOOK 2 ORIENTATION", '오상훈 대표 <span class="hb">프로필 &amp; 초급자 수강 가이드</span>', { y: 44 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const left = card(el, { x: 100, y: 185, w: 500, h: 735, pad: 18 });
      left.innerHTML = `<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;background:#F6EFE4;border-radius:18px;overflow:hidden;border:1.5px solid var(--ln)">
        <img src="assets/profile_ohsanghun.jpg" alt="오상훈 대표 프로필 이미지" style="width:100%;height:100%;object-fit:contain;display:block">
      </div>`;
      A(left, 'up', 0.1, { dur: 0.42 });

      const right = card(el, { x: 630, y: 185, w: 1190, h: 735, pad: 26 });
      right.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:18px;padding-bottom:16px;border-bottom:1.5px solid var(--ln);flex-wrap:wrap">
          <div>
            <div class="link-group">
              <span class="chip" style="background:var(--blue-l);color:var(--blue-d)">Tech-driven Business Architect</span>
              ${codeLinkPill('doc', 'GitHub 저장소', REPO_URL)}
              ${codeLinkPill('doc', 'Docker 가이드', 'dockers/README.md')}
            </div>
            <div class="h3" style="margin-top:10px">오상훈 대표 <span class="b2" style="font-weight:600">· 22년 차 SI 아키텍트 &amp; AI 실전 강사</span></div>
          </div>
          <div style="display:flex;gap:12px;flex:none">
            <a href="https://www.linkedin.com/in/oh-sanghun-5a5b11b9/" target="_blank" rel="noopener noreferrer" style="text-decoration:none;color:inherit;background:#F6F8FC;border:1.5px solid var(--ln);border-radius:14px;padding:8px 12px;text-align:center">
              <img src="assets/qr_linkedin.svg" alt="LinkedIn QR 코드" style="width:88px;height:88px;display:block;margin:0 auto">
              <div class="cap" style="margin-top:4px;font-size:14px;color:var(--blue-d)">LinkedIn</div>
            </a>
            <a href="https://www.facebook.com/otter.oh" target="_blank" rel="noopener noreferrer" style="text-decoration:none;color:inherit;background:#F6F8FC;border:1.5px solid var(--ln);border-radius:14px;padding:8px 12px;text-align:center">
              <img src="assets/qr_facebook.svg" alt="Facebook QR 코드" style="width:88px;height:88px;display:block;margin:0 auto">
              <div class="cap" style="margin-top:4px;font-size:14px;color:var(--blue-d)">Facebook</div>
            </a>
          </div>
        </div>
        <div class="h4" style="margin:14px 0 10px">주요 경력 &amp; 이 웹 PPT의 3가지 특징</div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="강사 경력 및 강의 특징 표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col" style="width:220px">구분</th><th scope="col">핵심 내용</th></tr></thead>
            <tbody>
              <tr><th scope="row">엔터프라이즈 SI</th><td>22년 차 대형 SI 프로젝트 리드 (Samsung, SK, LG 등) 및 아키텍처 설계</td></tr>
              <tr><th scope="row">실전 교육 PM</th><td>AI 전문 교육 PM · 누적 <b>7,000시간+</b> 강의 및 기업 AX 컨설팅</td></tr>
              <tr><th scope="row">선수 지식</th><td><b>Python 기초</b> · <b>NumPy 배열 기초</b> (수학 유도 없이 직관 중심으로 설명)</td></tr>
              <tr><th scope="row">PPT 구성 원칙</th><td><b>연습문제 없음</b> · 긴 코드 대신 <b>GitHub 링크</b>로 대체 · <b>다이어그램과 표</b> 중심</td></tr>
              <tr><th scope="row">실행 환경</th><td>Docker / Colab / 로컬 어디서나 <code>cv2.imshow()</code> 없이 <code>output/</code> 저장</td></tr>
            </tbody>
          </table>
        </div>`;
      A(right, 'up', 0.18, { dur: 0.42 });

      abbr(el, [['AX', 'AI Transformation'], ['SI', 'System Integration'], ['PM', 'Project Manager']]);
    },
  });

  DECK.slide({
    id: 'prologue-why-cv',
    part: 'prologue',
    chap: '왜 전처리가 먼저인가?',
    theme: 'night',
    dots: true,
    title: '원본 불량 이미지 = AI 오탐·미탐 사고 (단축키 A로 공개)',
    notes: '최신 YOLO나 ViT 모델을 써도 입력 이미지의 색상·원근·조명·라벨이 망가지면 성능이 급락합니다. A 키 또는 버튼 클릭으로 핵심 문구를 공개합니다.',
    build(el, A) {
      const box = h('div', 'abs', el);
      box.style.cssText = 'left:80px;top:210px;width:1760px;text-align:center';
      chip(box, 'PRESS [A] TO REVEAL', { bg: 'rgba(75,227,166,.16)', fg: '#4BE3A6' });

      const eq = h('div', 'prob-eq', box,
        '<span>원본 불량 이미지</span>' +
        '<span class="prob-op-wrap"><span class="prob-op-top">최신 모델 투입</span><span class="prob-op">=</span></span>' +
        '<button type="button" class="prob-reveal" data-revealed="false" aria-pressed="false" aria-label="핵심 결과 공개 토글"><span class="prob-word">99% 오탐 · 미탐 사고</span><span class="prob-mask">? (Press A)</span></button>');
      const btn = eq.querySelector('.prob-reveal');
      btn.addEventListener('click', () => {
        const nextState = btn.getAttribute('data-revealed') !== 'true';
        btn.setAttribute('data-revealed', String(nextState));
        btn.setAttribute('aria-pressed', String(nextState));
      });

      h('div', 'b1', box, '비전 AI 프로젝트 시간의 대부분은 모델 튜닝이 아니라 <b>데이터 정제 · 라벨 검수 · 전처리</b>에 쓰입니다.<br><b>Garbage In, Garbage Out</b> — 좋은 입력을 만드는 6단계 흐름이 이 교재의 핵심입니다.').style.cssText = 'margin-top:46px;color:#AEB8D3;line-height:1.6';
      A(box, 'up', 0.08, { dur: 0.42 });

      abbr(el, [['GIGO', 'Garbage In, Garbage Out'], ['CV', 'Computer Vision'], ['AI', 'Artificial Intelligence']]);
    },
  });

  DECK.slide({
    id: 'prologue-principles',
    part: 'prologue',
    chap: '4대 안전 원칙',
    theme: 'paper',
    title: '초급자가 꼭 지키는 영상 전처리 4대 안전 원칙',
    notes: 'OpenCV 초급자가 가장 자주 겪는 4가지 실수(BGR/RGB 혼동, imshow 크래시, 원본 덮어쓰기, 증강 시 박스 이탈)를 원칙으로 정리했습니다.',
    build(el, A) {
      const T = title(el, 'PROLOGUE · 4 SAFETY RULES', '초급자가 꼭 지키는 <span class="hl">영상 전처리 4대 안전 원칙</span>', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const diag = diagramCard(el, {
        x: 100, y: 202, w: 1720, h: 230, pad: 18,
        svg: UI.chainSvg([
          { badge: '원칙 1', title: 'BGR → RGB 확인', sub: '시각화·모델 입력 전 필수', tone: 'blue' },
          { badge: '원칙 2', title: 'Headless 파일 저장', sub: 'imshow 없이 PNG 출력', tone: 'green' },
          { badge: '원칙 3', title: '원본 보존 · 그리드 비교', sub: 'samples/ · output/ 분리', tone: 'amber' },
          { badge: '원칙 4', title: '이미지–BBox 동기화', sub: 'Albumentations 동시 변환', tone: 'violet' },
        ], { boxH: 112, gap: 60 }),
        boxH: 192,
      });
      A(diag, 'up', 0.08, { dur: 0.4 });

      const tblCard = card(el, { x: 100, y: 452, w: 1720, h: 448, pad: 24 });
      tblCard.innerHTML = `<div class="table-wrapper" tabindex="0" role="region" aria-label="영상 전처리 4대 안전 원칙 비교표">
        <table class="tbl">
          <thead>
            <tr><th scope="col" style="width:240px">원칙</th><th scope="col" style="width:360px">자주 하는 실수</th><th scope="col">안전한 해결 습관</th><th scope="col" style="width:210px">관련 챕터</th></tr>
          </thead>
          <tbody>
            <tr><th scope="row">1. BGR ↔ RGB</th><td>OpenCV 이미지를 Matplotlib에 그대로 띄워 파랗게 보임</td><td>화면 저장·모델 입력 전 항상 RGB 변환 확인</td><td>Ch.01 · Ch.06</td></tr>
            <tr><th scope="row">2. Headless 실행</th><td>Docker/Colab에서 <code>cv2.imshow()</code> 호출로 멈춤</td><td><code>output/</code> 폴더에 비교 그리드 PNG로 저장</td><td>전 챕터 공통</td></tr>
            <tr><th scope="row">3. 원본 보존</th><td>전처리 결과를 원본 파일 위에 덮어써서 복구 불가</td><td><code>data/samples/</code>(읽기 전용)와 <code>output/</code> 분리</td><td>전 챕터 공통</td></tr>
            <tr><th scope="row">4. BBox 동기화</th><td>이미지만 회전·반전해 정답 박스가 허공에 남음</td><td>Albumentations로 이미지와 박스 좌표 동시 변환</td><td>Ch.05 · Ch.06</td></tr>
          </tbody>
        </table>
      </div>`;
      A(tblCard, 'up', 0.16, { dur: 0.42 });

      abbr(el, [['BGR', 'Blue-Green-Red (OpenCV 기본 순서)'], ['RGB', 'Red-Green-Blue (표준 시각화 순서)'], ['BBox', 'Bounding Box']]);
    },
  });

  DECK.slide({
    id: 'prologue-samples',
    part: 'prologue',
    chap: '합성 샘플 데이터',
    theme: 'white',
    title: '외부 파일 없이 바로 실행하는 스마트 제조 합성 데이터셋',
    notes: '별도 대용량 데이터를 내려받지 않아도 data/generate_samples.py가 모든 실습용 이미지·동영상·라벨을 1초 만에 생성합니다.',
    build(el, A) {
      const T = title(el, 'PROLOGUE · SELF-CONTAINED SAMPLES', '외부 파일 없이 즉시 실행되는 <span class="hb">합성 샘플 데이터셋</span>', { y: 48 });
      A(T.t, 'up', 0, { dur: 0.4 });

      const left = diagramCard(el, {
        x: 100, y: 206, w: 760, h: 618, pad: 22,
        title: '샘플 자동 생성 흐름',
        badge: 'CPU 1초',
        badgeBg: '#D5F2E6',
        badgeFg: '#0B8A5F',
        svg: UI.branchSvg({
          source: { title: 'generate_samples.py', sub: '외부 다운로드 0건', tone: 'slate' },
          rowH: 98,
          rowGap: 24,
          curveW: 54,
          branches: [
            { title: '부품 외관 & 배치 이미지', sub: 'part_lowlight · batch_parts', tone: 'blue' },
            { title: '기울어진 계기판 + JSON', sub: '4꼭짓점 · ROI 좌표 목록', tone: 'amber' },
            { title: '3초 컨베이어 동영상', sub: 'conveyor_3s.mp4 (15fps)', tone: 'teal' },
            { title: '3대 라벨 포맷 샘플', sub: 'VOC XML · COCO · YOLO', tone: 'violet' },
          ],
          ariaLabel: 'generate_samples.py 자동 생성 분기 다이어그램',
        }),
        boxH: 520,
      });
      A(left, 'up', 0.1, { dur: 0.42 });

      const right = card(el, { x: 886, y: 206, w: 934, h: 618, pad: 24 });
      right.innerHTML = `
        <div class="row" style="justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px">
          <div class="h4">생성 산출물 (` + '<code>data/samples/</code>' + `)</div>
          <div class="link-group">
            ${codeLinkPill('py', 'generate_samples.py', 'data/generate_samples.py')}
            ${codeLinkPill('doc', 'data/README.md', 'data/README.md')}
          </div>
        </div>
        <div class="table-wrapper" tabindex="0" role="region" aria-label="합성 샘플 산출물 표">
          <table class="tbl tbl-sm">
            <thead><tr><th scope="col">파일명</th><th scope="col">특징</th><th scope="col">사용 챕터</th></tr></thead>
            <tbody>
              <tr><th scope="row">part_lowlight.png</th><td>불균일 조명 · 반사 · 4색 마커 · 스크래치</td><td>Ch.01 · 03 · 04 · 06</td></tr>
              <tr><th scope="row">batch_parts/part_01..04</th><td>일괄 색공간 변환 · 증강 테스트 4장</td><td>Ch.01 · Ch.06</td></tr>
              <tr><th scope="row">tilted_gauge.png</th><td>원근 왜곡 계기판 + 4꼭짓점 JSON</td><td>Ch.02</td></tr>
              <tr><th scope="row">roi_targets.json</th><td>Letterbox 배치 크롭용 ROI 좌표 목록</td><td>Ch.02</td></tr>
              <tr><th scope="row">conveyor_3s.mp4</th><td>3초(15fps) 이동 부품 합성 영상</td><td>Ch.04</td></tr>
              <tr><th scope="row">annotations/*</th><td>VOC XML · COCO JSON · YOLO TXT</td><td>Ch.05 · Ch.06</td></tr>
            </tbody>
          </table>
        </div>`;
      A(right, 'up', 0.18, { dur: 0.42 });

      const kc = h('div', 'key-callout', el, `<span class="kc-badge">다음 단계</span><span>우측 상단 <b>Home</b> 또는 <code>lecture.html</code>로 이동해 Part 1부터 32장 본편 강의를 시작하세요.</span>`);
      A(kc, 'up', 0.28, { dur: 0.4 });

      abbr(el, [['ROI', 'Region of Interest (관심 영역)'], ['VOC', 'Visual Object Classes'], ['COCO', 'Common Objects in Context']]);
    },
  });
})();
