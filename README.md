# 서울시 일자리 포털 채용 정보 대시보드

서울시 일자리 포털 채용 정보 데이터를 활용해 서울시 25개 자치구의 채용 현황을 분석하고 시각화하는 Streamlit 대시보드입니다. (2026 객체지향프로그래밍 팀 프로젝트)

**웹사이트:** https://seoul-jobdash-2026.streamlit.app

## 실행 방법

```bash
git clone https://github.com/cpas2594/2026_ObjectOriented.git
cd 2026_ObjectOriented
pip install -r requirements.txt
streamlit run app.py
```

브라우저에서 `http://localhost:8501`이 열립니다.

실제 데이터 파일(`data/jobs.csv`)이 없으면 샘플 데이터(`data/sample_jobs.csv`)로 실행됩니다. 샘플 데이터는 `python scripts/make_sample_data.py`로 다시 만들 수 있습니다.

## 사용 데이터

- 데이터: 서울 일자리 포털 채용정보 CSV (`data/jobs.csv`, 39,752행, CP949 인코딩)
  - 특정 시점에 내려받은 고정 파일이며, 실시간으로 갱신되지 않습니다. 새 공고를 보려면 파일을 다시 내려받아 교체해야 합니다.
- 사용 열: 기업명, 채용제목, 경력, 마감일자, 근무지역, 최소학력, 모집직종, 직종코드, 직무내용, 고용형태, 모집인원, 임금조건
- 지도: [southkorea/seoul-maps](https://github.com/southkorea/seoul-maps)의 서울 자치구 경계 GeoJSON

### 전처리

| 단계 | 내용 | 결과 |
| --- | --- | --- |
| 지역 | `근무지역`이 서울인 공고만 사용 (원본에는 경기·인천 공고가 많이 섞여 있음) | 29,439건 제외 |
| 결측 | 회사명·채용제목이 없는 행 제외 | 0건 |
| 중복 | 회사명·채용제목·자치구·마감일이 같은 공고 제외 | 82건 제외 |
| 최종 | | **10,231건** |

- 직종: `직종코드` 앞 두 자리로 한국고용직업분류(KECO) 중분류(예: 55 → 돌봄 서비스직)를 붙여 필터에 사용. 직종명 뒤의 `(550102)` 코드 표기는 제거
- 고용형태: 정규직(기간의 정함이 없는 근로계약), 시간제(같은 계약의 시간(선택)제), 계약직(기간의 정함이 있는 근로계약)으로 분류
- 마감일자: `채용시까지  26-11-15` → `2026-11-15 (채용시까지)`
- 원본 파일에 깨진 글자가 26개 있어, 그 글자만 대체 문자로 바꾸고 읽음

다른 버전의 CSV를 쓰려면 `data/jobs.csv`를 교체하거나 대시보드 사이드바에서 업로드합니다. 열 이름이 다르면 `jobdash/data_processing/columns.py`의 `COLUMN_ALIASES`에 추가합니다.

## 프로젝트 구조

기능별로 폴더를 나누었습니다. `app.py`는 `MainDashboard`를 실행만 하고, 실제 내용은 각 폴더에 있습니다.

```
├── app.py                          # 실행 파일. MainDashboard().run()
├── jobdash/
│   ├── config.py                   # 경로, 서울 25개 자치구, 선택지, 색상
│   ├── models/                     # 채용공고 데이터 모델
│   │   ├── job_posting.py          #   JobPosting
│   │   └── job_codes.py            #   직종코드 → 직종 분류 표
│   ├── data_processing/            # CSV 읽기 → 정리 → 객체 목록 관리
│   │   ├── columns.py              #   CSV 열 이름 후보
│   │   ├── csv_loader.py           #   CSVDataLoader
│   │   ├── data_cleaner.py         #   DataCleaner
│   │   └── data_manager.py         #   JobDataManager (필터·검색)
│   ├── analysis/                   # 통계 계산
│   │   ├── base.py                 #   JobAnalyzer (추상 부모)
│   │   ├── district_analyzer.py    #   DistrictAnalyzer
│   │   └── comparison_analyzer.py  #   ComparisonAnalyzer
│   └── ui/                         # Streamlit 화면
│       ├── dashboard.py            #   MainDashboard (사이드바 + 탭 4개 조립)
│       ├── state.py                #   탭끼리 공유하는 session_state 키 이름
│       ├── resources.py            #   데이터·지도 캐시
│       ├── charts.py               #   공통 차트
│       ├── sidebar.py              #   데이터 선택·필터
│       └── views/                  #   탭별 화면
│           ├── overview.py         #     서울 전체 현황 (지도)
│           ├── district_detail.py  #     자치구 상세
│           ├── comparison.py       #     자치구 비교
│           └── search.py           #     채용공고 검색 (JobSearch)
├── data/                           # jobs.csv, sample_jobs.csv, 자치구 지도
├── scripts/make_sample_data.py
└── tests/                          # 폴더별 테스트 (models, data_processing, analysis, ui)
```

## 클래스 설계

| 클래스 | 역할 | 적용 개념 |
| --- | --- | --- |
| `JobPosting` | 채용공고 1건. 신입 가능·정규직·IT 직종 여부 판정, 필터·검색어 일치 확인 | 클래스와 객체, 생성자, 클래스 변수(`required_fields`), 클래스 메서드(`from_row`), 정적 메서드(`normalize_text`), 캡슐화(읽기 전용 property) |
| `CSVDataLoader` | CSV 파일 읽기, 인코딩 자동 판별 | 단일 책임 원칙 |
| `DataCleaner` | 열 이름 맞추기, 결측치 정리, 주소에서 자치구 추출 | 정적 메서드, 단일 책임 원칙 |
| `JobDataManager` | 로더·클리너를 이용해 객체 목록 생성, 필터링, 검색 | 컴포지션, 컬렉션(list·dict·set) |
| `JobAnalyzer` | 분석기의 추상 부모 클래스. 비율·빈도 계산 공통 메서드 제공 | 추상화, 리팩토링(공통 메서드 분리) |
| `DistrictAnalyzer` | 자치구별 공고 수·모집인원, 직종·경력·고용형태·학력 분포 | 상속, 다형성(`analyze()` 재정의) |
| `ComparisonAnalyzer` | 두 지역의 신입 가능률·정규직률·대졸 이상률·IT 직종률 비교 | 상속, 다형성(`analyze()` 재정의) |
| `JobSearch` | 검색 탭: 검색어·지역·정렬 입력, 결과 표, 클릭한 공고의 상세 정보 | 단일 책임(첫 검색어·필터·지역 검색은 `JobDataManager.search_jobs()`에 위임하고, 나머지 검색어 확인·정렬·화면 표시를 맡음), 클래스 변수(`TABLE_COLUMNS`, `SORT_OPTIONS`), 클래스 메서드(`sort_jobs`, `follow_map_selection`), 정적 메서드(`split_keywords`, `badges`) |
| `MainDashboard` | 사이드바와 탭 4개를 조립하고, 탭끼리 공유하는 선택 자치구 상태 관리 | 컴포지션, 단일 책임 |

탭 화면 중 '채용공고 검색'만 클래스(`JobSearch`)이고 나머지 세 탭은 `render()` 함수입니다. 정렬 기준·표 설정 같은 자기 설정과 화면과 분리해 테스트할 기능(검색어 나누기, 정렬, 지도 선택 따라가기)을 가진 화면은 클래스로, 분석기 결과를 그리기만 하는 화면은 함수로 만들었습니다.

## 객체 간 상호작용

1. **데이터 로딩**: `JobDataManager.load()`가 `CSVDataLoader`로 CSV를 읽고, 각 행을 `DataCleaner.clean_row()`로 정리한 뒤 `JobPosting.from_row()`로 객체를 만들어 list에 저장
2. **필터링**: 사이드바에서 조건을 고르면 `JobDataManager.filter_jobs()`가 `JobPosting.matches_filter()`로 맞는 객체만 추출
3. **자치구 분석**: `DistrictAnalyzer(필터 결과).analyze()`가 자치구별 통계와 분포 계산
4. **지역 비교**: `ComparisonAnalyzer(기준, 비교대상).analyze()`가 네 가지 비율 계산
5. **시각화**: `MainDashboard.run()`이 사이드바와 탭을 차례로 그리고, 분석 결과(dict)를 `ui/views/`의 각 화면이 받아 지도·막대그래프·표로 표시
6. **공고 검색**: `JobSearch.search()`가 검색어를 단어로 나눈 뒤, 첫 단어·필터·지역에 맞는 객체를 `JobDataManager.search_jobs()`로 받고, 나머지 단어도 모두 들어 있는 공고만 남겨 표로 보여줌. 클릭한 공고의 상세 정보 표시
7. **선택된 자치구 공유**: 지도에서 구를 클릭하면 `MainDashboard.select_district()`가 선택된 자치구를 바꾸고, 자치구 상세·비교·검색 탭이 그 구를 함께 사용

## 대시보드 기능

- **사이드바 필터**: 직종 분류·세부 직종·경력·고용형태. 고른 조건이 탭 4개에 모두 적용됨
- **서울 전체 현황**: 지도 기준 6개(공고 수, 모집인원, 공고당 평균 모집인원, 신입 가능 비율, 정규직 비율, 대졸 이상 요구 비율) 중 하나로 자치구를 색칠한 지도, 기준별 상위 5개 자치구. 지도에서 구를 클릭하면 '자치구 상세' 탭에 그 구가 선택됨
- **자치구 상세**: 지도에서 구를 클릭하거나 직접 선택하면 공고 수·모집인원·신입 가능 수와 직종 막대그래프, 경력·고용형태·학력 비율 표시
- **자치구 비교**: 선택한 구를 서울 전체 또는 다른 구와 비교하는 막대그래프와 표
- **채용공고 검색**: 회사명·채용제목·직무내용 검색, 필터·지역과 함께 적용, 공고 상세 정보 확인
  - 띄어쓰기로 여러 단어 검색 (예: `요양 야간` → 두 단어가 모두 들어 있는 공고)
  - 지도나 '자치구 상세' 탭에서 구를 고르면 검색 지역도 그 구로 바뀜
  - 정렬 기준 선택 (마감 임박순, 모집인원 많은순, 회사명순)
  - 결과 표는 핵심 열만 보여주고, 공고를 클릭하면 급여·학력·직무내용 등 상세 정보 표시
- **마감 공고 처리**: 사이드바의 "마감 지난 공고 제외"(기본 켜짐)로 마감일이 오늘 이전인 공고를 모든 화면에서 제외. 끄면 검색 결과에 `상태`(모집중/마감)가 표시되고 마감 공고는 목록 맨 뒤로 정렬
  - 데이터가 고정 파일이라 이 옵션을 켜 두면 날짜가 지날수록 화면에 남는 공고 수가 줄어듭니다. 위 전처리 표의 숫자(최종 10,231건)는 이 옵션을 끈 기준입니다.

## 테스트

```bash
pytest
```
