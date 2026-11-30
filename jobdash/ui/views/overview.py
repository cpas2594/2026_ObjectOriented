"""서울 전체 현황 화면: 자치구별 지도와 상위 자치구.

담당: 김규린
"""
from typing import Optional

import pandas as pd
import streamlit as st

from ...analysis import DistrictAnalyzer
from .. import state
from ..charts import MAP_METRICS, district_map, metric_row


def render(filtered_jobs: list, districts: list[str]) -> Optional[str]:
    """지도를 그리고, 이번에 새로 클릭한 자치구를 돌려준다(없으면 None).

    선택된 자치구를 바꾸는 일은 MainDashboard가 한다.
    """
    overview = DistrictAnalyzer(filtered_jobs, districts).analyze()
    metric_row(st, overview["summary"])

    metric = st.radio("지도 기준", list(MAP_METRICS), horizontal=True)
    map_df = pd.DataFrame([{"자치구": d, **s} for d, s in overview["by_district"].items()])

    event = st.plotly_chart(district_map(map_df, metric), width="stretch",
                            on_select="rerun", key=f"seoul_map_{metric}")
    clicked = _new_map_click(event, map_df, districts)
    st.caption("자치구를 클릭하면 '자치구 상세' 탭에 그 구가 선택됩니다.")

    top = map_df.sort_values(metric, ascending=False).head(5)
    unit = MAP_METRICS[metric][1]
    ranking = " / ".join(f"{row['자치구']} {row[metric]:,g}{unit}" for _, row in top.iterrows())
    st.write(f"**{metric} 상위 5개 자치구**: {ranking}")
    return clicked


def _new_map_click(event, map_df: pd.DataFrame, districts: list[str]) -> Optional[str]:
    """지도에서 새로 클릭한 자치구. 이미 처리한 클릭이거나 클릭이 없으면 None.

    Plotly 차트는 선택을 계속 기억하므로, 새로 클릭했을 때만 돌려준다.
    (안 그러면 자치구 상세에서 구를 바꿔도 지도 선택으로 되돌아간다)
    """
    points = event.get("selection", {}).get("points", []) if event else []
    if not points:
        st.session_state.pop(state.MAP_LAST_CLICK, None)   # 선택이 해제되면 기록도 지움
        return None
    clicked = points[0].get("location")
    if clicked is None and "point_index" in points[0]:
        clicked = map_df.iloc[points[0]["point_index"]]["자치구"]
    if clicked not in districts or clicked == st.session_state.get(state.MAP_LAST_CLICK):
        return None                                         # 이미 처리한 클릭
    st.session_state[state.MAP_LAST_CLICK] = clicked
    return clicked
