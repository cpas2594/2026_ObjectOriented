"""대시보드 전체를 조립하는 MainDashboard.

담당: 한예승 (Streamlit UI 통합)
"""
import streamlit as st

from ..config import SEOUL_DISTRICTS
from . import state
from .sidebar import render_data_source, render_filters
from .views import JobSearch, comparison, district_detail, overview


class MainDashboard:
    """사이드바(데이터·필터)와 탭 4개를 하나의 화면으로 조립하는 객체.

    흐름: run() → 데이터 불러오기 → 필터 적용 → 탭별 화면 그리기
    각 탭의 내용은 담당 모듈/클래스에 맡기고, 이 클래스는 순서와 공유 상태만 관리한다.
    """

    TITLE = "서울시 자치구별 채용 현황"
    TABS = ("서울 전체 현황", "자치구 상세", "자치구 비교", "채용공고 검색")
    DEFAULT_DISTRICT = "강남구"

    def __init__(self):
        self.manager = None        # JobDataManager
        self.filters: dict = {}    # 사이드바에서 고른 조건
        self.filtered: list = []   # 필터가 적용된 JobPosting 목록
        self.districts = list(SEOUL_DISTRICTS)

    def run(self) -> None:
        st.set_page_config(page_title="서울시 채용 현황", page_icon="🗺️", layout="wide")
        self._load_data()
        self._init_state()
        self._render_header()
        self._render_tabs()

    def _load_data(self) -> None:
        """사이드바에서 데이터를 고르고 필터를 적용한다."""
        self.manager = render_data_source()
        self.filters = render_filters(self.manager).as_dict()
        self.filtered = self.manager.filter_jobs(**self.filters)

    # ---------- 탭끼리 공유하는 상태: 선택된 자치구 ----------
    def _init_state(self) -> None:
        """선택된 자치구를 여러 탭이 함께 쓰도록 session_state에 둔다. (키 이름: ui/state.py)"""
        st.session_state.setdefault(state.DISTRICT, self.DEFAULT_DISTRICT)

    @property
    def selected_district(self) -> str:
        return st.session_state[state.DISTRICT]

    def select_district(self, district: str) -> bool:
        """선택된 자치구를 바꾼다. 실제로 바뀌었으면 True."""
        if district not in self.districts or district == self.selected_district:
            return False
        st.session_state[state.DISTRICT] = district
        return True

    def _render_header(self) -> None:
        st.title(self.TITLE)

    def _render_tabs(self) -> None:
        """탭 순서가 중요하다: 지도 클릭을 반영한 뒤에 자치구 상세의 선택 상자를 그려야 한다."""
        tab_map, tab_detail, tab_compare, tab_search = st.tabs(list(self.TABS))
        with tab_map:
            clicked = overview.render(self.filtered, self.districts)
            if clicked and self.select_district(clicked):
                st.toast(f"{clicked}를 선택했습니다. '자치구 상세' 탭에서 확인하세요.")
        with tab_detail:
            district_detail.render(self.manager, self.filtered, self.districts, district_key=state.DISTRICT)
        with tab_compare:
            comparison.render(self.manager, self.filtered, self.districts, selected=self.selected_district)
        with tab_search:
            JobSearch(self.manager, self.districts).render(self.filters)
