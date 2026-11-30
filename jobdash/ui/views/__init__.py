"""탭별 화면.

화면을 함수로 만들지 클래스로 만들지는 아래 기준으로 정했다.
- 함수 (overview, district_detail, comparison):
    분석기(DistrictAnalyzer, ComparisonAnalyzer)가 계산한 결과를 받아 그래프·표로 그리기만 한다.
    화면 자체가 가진 설정이나 기능이 없어서 render() 함수 하나로 충분하다.
- 클래스 (search의 JobSearch):
    정렬 기준(SORT_OPTIONS)·표 열 목록(TABLE_COLUMNS) 같은 자기 설정을 클래스 변수로 갖고,
    검색어 나누기·정렬·지도에서 고른 구 따라가기 같은 기능을 메서드로 가진다.
    이 기능들은 화면과 분리해 따로 테스트한다(tests/test_ui.py).

조립은 MainDashboard(ui/dashboard.py)가 맡는다.
"""
from . import comparison, district_detail, overview
from .search import JobSearch

__all__ = ["overview", "district_detail", "comparison", "JobSearch"]
