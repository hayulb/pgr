import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. 페이지 설정
st.set_page_config(
    page_title="LoL 챔피언 스탯 분석기",
    page_icon="⚔️",
    layout="wide"
)

# 2. 데이터 로드 함수 (인코딩 대응)
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("LoL_챔피언.csv", encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv("LoL_챔피언.csv", encoding="cp949")
    return df

try:
    df = load_data()

    # 3. 사이드바 컨트롤러
    st.sidebar.header("⚙️ 대시보드 필터")
    
    # 레벨 설정 (레벨에 따른 스탯 변화 계산용)
    level = st.sidebar.slider("⚔️ 챔피언 레벨 설정", min_value=1, max_value=18, value=1)
    
    # 역할군 필터 (역할1 기준)
    all_roles = ["전체"] + list(df["역할1"].dropna().unique())
    selected_role = st.sidebar.selectbox("🛡️ 주 역할군 선택", all_roles)
    
    # 사거리 필터 (근거리 vs 원거리)
    range_type = st.sidebar.radio("🏹 공격 타입", ["전체", "근거리 (사거리 300 이하)", "원거리 (사거리 300 초과)"])

    # 4. 데이터 가공 (레벨별 성장 스탯 적용)
    # LoL 실제 성장 공식: 스탯 = 기본스탯 + 성장스탯 * (레벨 - 1) * (0.7025 + 0.0175 * (레벨 - 1))
    # 여기서는 직관적인 선형 계산식 또는 단순 가산으로 시각화 편의를 돕습니다.
    display_df = df.copy()
    if level > 1:
        display_df["체력"] = display_df["체력"] + (display_df["체력성장"] * (level - 1))
        display_df["마나"] = display_df["마나"] + (display_df["마나성장"] * (level - 1))
        display_df["공격력"] = display_df["공격력"] + (display_df["공격력성장"] * (level - 1))

    # 필터링 적용
    if selected_role != "전체":
        display_df = display_df[display_df["역할1"] == selected_role]
        
    if range_type == "근거리 (사거리 300 이하)":
        display_df = display_df[display_df["공격사거리"] <= 300]
    elif range_type == "원거리 (사거리 300 초과)":
        display_df = display_df[display_df["공격사거리"] > 300]

    # 5. 메인 화면 레이아웃
    st.title("⚔️ 리그 오브 레전드 챔피언 분석 대시보드")
    st.markdown(f"현재 설정된 챔피언 레벨: **{level}레벨** | 조건에 맞는 챔피언: **{len(display_df)}명**")
    
    # 챔피언 다중 선택 비교
    selected_champs = st.multiselect(
        "🔎 상세 비교할 챔피언을 선택하세요 (선택 시 해당 챔피언들만 집중 비교)",
        options=display_df["챔피언"].unique()
    )
    
    if selected_champs:
        display_df = display_df[display_df["챔피언"].isin(selected_champs)]

    st.markdown("---")

    # 탭 구성
    tab1, tab2, tab3 = st.tabs(["📊 스탯 데이터 트래커", "📈 2차원 분포도 분석", "👑 스탯별 랭킹 TOP 10"])

    # Tab 1: 데이터 테이블
    with tab1:
        st.subheader(f"Level {level} 챔피언 스탯 리스트")
        st.dataframe(
            display_df[["챔피언", "영문이름", "역할1", "역할2", "체력", "마나", "이동속도", "방어력", "공격사거리", "공격력"]], 
            use_container_width=True, 
            hide_index=True
        )

    # Tab 2: 분포도 분석 (Scatter Plot)
    with tab2:
        st.subheader("🎯 내 맘대로 스탯 매트릭스")
        st.write("X축과 Y축의 스탯을 변경하여 챔피언들의 스탯 분포를 확인하세요.")
        
        numeric_cols = ["체력", "마나", "이동속도", "방어력", "마법저항력", "공격사거리", "공격력"]
        
        col_x, col_y = st.columns(2)
        with col_x:
            x_stat = st.selectbox("X축 능력치 선택", numeric_cols, index=0) # 체력
        with col_y:
            y_stat = st.selectbox("Y축 능력치 선택", numeric_cols, index=5) # 공격사거리
            
        fig = px.scatter(
            display_df,
            x=x_stat,
            y=y_stat,
            color="역할1",
            text="챔피언",
            hover_data=["영문이름", "이동속도"],
            title=f"Level {level} - {x_stat} vs {y_stat} 분포도"
        )
        fig.update_traces(textposition='top center')
        fig.update_layout(height=650)
        st.plotly_chart(fig, use_container_width=True)

    # Tab 3: 스탯별 랭킹
    with tab3:
        st.subheader("🏆 조건 내 능력치 최강자 TOP 10")
        rank_stat = st.selectbox("순위를 매길 능력치를 선택하세요", numeric_cols, index=0)
        
        top10 = display_df.sort_values(by=rank_stat, ascending=False).head(10)
        
        fig_bar = px.bar(
            top10,
            x="챔피언",
            y=rank_stat,
            color=rank_stat,
            text=rank_stat,
            color_continuous_scale="Viridis",
            title=f"Level {level} {rank_stat} 상위 10명"
        )
        fig_bar.update_layout(height=500)
        st.plotly_chart(fig_bar, use_container_width=True)

except Exception as e:
    st.error(f"오류가 발생했습니다: {e}")
    st.info("💡 파일 이름이 'LoL_챔피언.csv'로 정확히 인식되는지 확인해 주세요.")
