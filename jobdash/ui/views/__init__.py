"""탭별 화면.

- overview, district_detail, comparison: 모듈마다 render() 함수 하나를 제공한다.
- search: 입력·결과 표·상세 정보를 함께 다루는 JobSearch 클래스를 제공한다.
조립은 MainDashboard(ui/dashboard.py)가 맡는다.
"""
from . import comparison, district_detail, overview
from .search import JobSearch

__all__ = ["overview", "district_detail", "comparison", "JobSearch"]
