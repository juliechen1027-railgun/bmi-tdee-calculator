import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="個人健康 BMI 與 TDEE 熱量計算器",
    layout="wide",
)

# 強制亮色白底、隱藏標題錨點，並強制手機版維持多欄並排
st.markdown(
    """
    <style>
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        section[data-testid="stSidebar"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
            color-scheme: light !important;
        }
        p, span, label, div, h1, h2, h3, .stMarkdown {
            color: #0f172a;
        }
        .hero-card {
            background: linear-gradient(135deg, #eef6ff 0%, #f4fbf8 100%);
            border: 1px solid #d5e6f3;
            border-radius: 16px;
            padding: 20px 24px;
            margin-bottom: 14px;
        }
        .hero-badge {
            display: inline-block;
            background-color: #e0effa;
            color: #155e75 !important;
            font-size: 0.85rem;
            font-weight: 600;
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .hero-title {
            margin: 0;
            color: #0f172a !important;
            font-size: 1.8rem;
            font-weight: 700;
        }
        .hero-subtitle {
            margin: 6px 0 0 0;
            color: #475569 !important;
            font-size: 0.96rem;
        }
        .summary-box {
            background-color: #f8fafc;
            border-left: 4px solid #0284c7;
            border-radius: 8px;
            padding: 12px 14px;
            margin: 8px 0 12px 0;
            white-space: pre-line;
            font-size: 0.9rem;
            line-height: 1.55;
            color: #1e293b !important;
        }
        [data-testid="stHeaderActionElements"] {
            display: none !important;
        }
        /* 手機版強制維持兩欄與三欄橫向並排，不自動堆疊成單欄 */
        [data-testid="stHorizontalBlock"] {
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            gap: 0.5rem !important;
        }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            min-width: 0 !important;
            flex: 1 1 0% !important;
            width: auto !important;
        }
        @media (max-width: 640px) {
            [data-testid="stMetricValue"] {
                font-size: 1.35rem !important;
            }
            [data-testid="stMetricLabel"] p {
                font-size: 0.8rem !important;
            }
            .hero-title {
                font-size: 1.4rem !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# 頂部專題橫幅
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">AI-Assisted 專題實作</div>
        <h1 class="hero-title">個人健康 BMI 與 TDEE 熱量計算器</h1>
        <p class="hero-subtitle">整合身體質量指數（BMI）、基礎代謝率（BMR）、每日總消耗熱量（TDEE）與健康目標建議的互動式評估工具</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 1. 基本資料與活動量設定（手機版與電腦版皆維持兩個一組並排）
st.subheader("1. 基本資料與活動量設定")

row1_col1, row1_col2 = st.columns(2, gap="small")
with row1_col1:
    gender = st.radio("生理性別", ["男性", "女性"], horizontal=True)
with row1_col2:
    age = st.number_input("年齡（歲，1–120）", min_value=1, max_value=120, value=22, step=1)

row2_col1, row2_col2 = st.columns(2, gap="small")
with row2_col1:
    height_cm = st.number_input("身高（cm，50–250）", min_value=50.0, max_value=250.0, value=170.0, step=0.5)
with row2_col2:
    weight_kg = st.number_input("體重（kg，10–300）", min_value=10.0, max_value=300.0, value=65.0, step=0.5)

activity_options = {
    "久坐／幾乎不運動": 1.2,
    "輕度活動／每週運動 1–3 天": 1.375,
    "中度活動／每週運動 3–5 天": 1.55,
    "高度活動／每週高強度運動 6–7 天": 1.725,
}

row3_col1, row3_col2 = st.columns(2, gap="small")
with row3_col1:
    activity_label = st.selectbox("日常活動量", list(activity_options.keys()))
    activity_factor = activity_options[activity_label]
with row3_col2:
    goal_mode = st.selectbox(
        "健康管理目標",
        ["維持體重", "溫和減脂（每日少攝取約 400 大卡）", "健康增肌（每日多攝取約 300 大卡）"],
    )

has_input_error = (
    age is None or pd.isna(age) or age < 1 or age > 120
    or height_cm is None or pd.isna(height_cm) or height_cm < 50.0 or height_cm > 250.0
    or weight_kg is None or pd.isna(weight_kg) or weight_kg < 10.0 or weight_kg > 300.0
)

st.divider()

# 2. 評估結果與熱量分析
st.subheader("2. 評估結果與熱量分析")

if not has_input_error:
    height_m = height_cm / 100.0
    bmi = round(weight_kg / (height_m ** 2), 1)

    if bmi < 18.5:
        bmi_status = "體重過輕"
        bmi_advice = "建議適度增加均衡營養與阻力訓練，逐步提升至健康體位。"
    elif bmi < 24.0:
        bmi_status = "健康體位"
        bmi_advice = "目前體位落在健康範圍，請繼續保持規律作息與均衡飲食。"
    elif bmi < 27.0:
        bmi_status = "過重"
        bmi_advice = "建議適度控制精緻醣類與高熱量食物攝取，並增加每週運動量。"
    else:
        bmi_status = "肥胖"
        bmi_advice = "建議循序漸進調整飲食與運動習慣，必要時可諮詢醫師或營養師。"

    # BMR 與 TDEE 計算（Mifflin-St Jeor 公式，BMR 保底 500 kcal）
    if gender == "男性":
        raw_bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        raw_bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

    bmr = max(500.0, raw_bmr)
    tdee = bmr * activity_factor

    warnings_list = []
    if goal_mode.startswith("維持體重"):
        target_calories = tdee
    elif goal_mode.startswith("溫和減脂"):
        raw_target = tdee - 400
        target_calories = max(bmr, raw_target)
        if raw_target < bmr:
            warnings_list.append(
                "扣除 400 大卡後已低於基礎代謝率（BMR），系統已自動以 BMR 作為下限保護，避免過度節食。"
            )
    else:
        target_calories = tdee + 300
        if bmi >= 24.0:
            warnings_list.append(
                "目前 BMI 已達過重或肥胖範圍（≥ 24.0），直接增加 300 大卡未必適合，建議先與醫師或營養師評估目標。"
            )

    if age < 18:
        warnings_list.append(
            "使用者年齡未滿 18 歲，成人公式（Mifflin-St Jeor 與一般 BMI 分級）僅供參考，青少年成長期建議諮詢專業人員。"
        )

    chart_df = pd.DataFrame(
        {
            "活動等級": ["久坐", "輕度", "中度", "高度"],
            "預估每日消耗 (kcal)": [
                max(500, round(bmr * 1.2)),
                max(500, round(bmr * 1.375)),
                max(500, round(bmr * 1.55)),
                max(500, round(bmr * 1.725)),
            ],
        }
    )

    summary_text = (
        f"【個人健康評估摘要】\n"
        f"性別：{gender}｜年齡：{age} 歲\n"
        f"身高：{height_cm} cm｜體重：{weight_kg} kg\n"
        f"活動量：{activity_label}\n"
        f"BMI：{bmi:.1f}（{bmi_status}）\n"
        f"BMR：{bmr:.0f} 大卡/日\n"
        f"TDEE：{tdee:.0f} 大卡/日\n"
        f"目標：{goal_mode} → 建議攝取約 {target_calories:.0f} 大卡/日\n"
        f"健康建議：{bmi_advice}\n"
        f"※ 註：本工具僅供健康管理與學習參考，非醫療診斷依據。"
    )

    st.session_state["last_report"] = {
        "bmi": bmi,
        "bmi_status": bmi_status,
        "bmi_advice": bmi_advice,
        "bmr": bmr,
        "tdee": tdee,
        "goal_short": goal_mode.split("（")[0],
        "target_calories": target_calories,
        "warnings_list": warnings_list,
        "chart_df": chart_df,
        "summary_text": summary_text,
    }

report = st.session_state.get("last_report")
if report:
    # 1. 核心指標（手機版與電腦版皆橫向三欄並排）
    m1, m2, m3 = st.columns(3, gap="small")
    m1.metric("BMI 指數", f"{report['bmi']:.1f}", report["bmi_status"])
    m2.metric("基礎代謝率 BMR", f"{report['bmr']:.0f} kcal")
    m3.metric("每日總消耗 TDEE", f"{report['tdee']:.0f} kcal")

    # 2. 建議每日攝取熱量
    st.success(f"**建議每日攝取熱量（{report['goal_short']}）：約 {report['target_calories']:.0f} 大卡**")

    # 3. 體位建議與提醒
    st.info(f"**體位建議**：{report['bmi_advice']}")
    for w in report["warnings_list"]:
        st.warning(f"**提醒**：{w}")

    # 4. 長條圖
    st.markdown("**各活動強度每日消耗熱量（TDEE）比較**")
    bar_chart = (
        alt.Chart(report["chart_df"])
        .mark_bar(color="#1d70b8", size=26, cornerRadiusTopLeft=4, cornerRadiusTopRight=4, tooltip=None)
        .encode(
            x=alt.X(
                "活動等級:N",
                sort=["久坐", "輕度", "中度", "高度"],
                title="活動等級",
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y(
                "預估每日消耗 (kcal):Q",
                title="預估每日消耗 (kcal)",
                axis=alt.Axis(tickCount=5, tickMinStep=500, format="d"),
            ),
        )
        .properties(height=250)
    )
    st.altair_chart(bar_chart, use_container_width=True)

    # 5. 評估摘要預覽與下載按鈕
    st.markdown("**評估摘要預覽**")
    st.markdown(f'<div class="summary-box">{report["summary_text"]}</div>', unsafe_allow_html=True)

    st.download_button(
        label="下載本次健康評估摘要（TXT）",
        data=report["summary_text"],
        file_name="health_summary.txt",
        mime="text/plain",
        use_container_width=True,
    )

st.divider()
with st.expander("查看 BMI 體位參考標準與免責聲明"):
    ref_df = pd.DataFrame(
        {
            "體位分級": ["體重過輕", "健康體位", "過重", "肥胖"],
            "BMI 範圍": ["BMI < 18.5", "18.5 ≤ BMI < 24.0", "24.0 ≤ BMI < 27.0", "BMI ≥ 27.0"],
        }
    )
    st.table(ref_df)
    st.caption("免責聲明：本系統為醫學資訊自主學習專題實作成果，計算公式與健康建議僅供日常參考，不取代專業醫師或營養師之臨床診斷與建議。")