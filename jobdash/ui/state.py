"""여러 탭이 함께 쓰는 화면 상태(st.session_state)의 키 이름.

키 문자열을 파일마다 따로 적지 않고 여기 한 곳에 모아 둔다.
- DISTRICT:           지금 선택된 자치구. MainDashboard가 관리한다.
                      (지도 클릭은 MainDashboard.select_district()로 반영, 자치구 상세의 선택 상자는 이 키에 연결,
                       비교 탭은 MainDashboard가 값을 넘겨 줌, 검색 탭은 JobSearch가 직접 읽음)
- MAP_LAST_CLICK:     지도에서 마지막으로 처리한 클릭 (같은 클릭을 두 번 반영하지 않기 위함)
- SEARCH_AREA:        검색 탭의 '지역' 선택 상자
- SEARCH_LAST_DISTRICT: 검색 탭이 마지막으로 본 DISTRICT 값 (바뀌었을 때만 검색 지역을 따라 바꿈)
"""

DISTRICT = "district"
MAP_LAST_CLICK = "map_last_click"
SEARCH_AREA = "search_area"
SEARCH_LAST_DISTRICT = "search_last_district"
