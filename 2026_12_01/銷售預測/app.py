"""廣告投放與銷售額預測 Streamlit 儀表板。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from ml_pipeline import MODEL_NAMES, TrainingResult, predict_single, train_and_evaluate

DEFAULT_CSV_PATH = Path(__file__).resolve().parent.parent / "advSale.csv"

DEFAULT_INPUT_VALUES: dict[str, float | str] = {
    "電視廣告": 50.0,
    "廣播廣告": 15.0,
    "社群媒體廣告": 3.0,
    "網紅廣告": "小於一萬",
}

st.set_page_config(
    page_title="廣告投放 → 銷售額預測",
    page_icon=":material/trending_up:",
    layout="wide",
)


@st.cache_data(ttl=3600)
def load_default_csv(path_str: str) -> pd.DataFrame:
    """讀取預設的 CSV 資料集並快取。"""
    return pd.read_csv(path_str)


@st.cache_data(ttl=3600)
def load_uploaded_csv(file_bytes: bytes) -> pd.DataFrame:
    """讀取使用者上傳的 CSV 位元組資料並快取。"""
    from io import BytesIO

    return pd.read_csv(BytesIO(file_bytes))


def _build_actual_vs_pred_chart(result: TrainingResult) -> go.Figure:
    """建立實際值 vs 預測值 Plotly 散佈圖與 y=x 基準虛線。"""
    pred_df = result.predictions_df
    actual_vals = pred_df["實際值"].to_numpy(dtype=float)
    pred_vals = pred_df["預測值"].to_numpy(dtype=float)
    min_val = float(min(actual_vals.min(), pred_vals.min()))
    max_val = float(max(actual_vals.max(), pred_vals.max()))

    fig = px.scatter(
        pred_df,
        x="實際值",
        y="預測值",
        opacity=0.65,
        color_discrete_sequence=["#2563EB"],
        hover_data={"實際值": ":.2f", "預測值": ":.2f", "殘差": ":.2f"},
    )
    fig.add_trace(
        go.Scatter(
            x=[min_val, max_val],
            y=[min_val, max_val],
            mode="lines",
            name="理想預測線 (y = x)",
            line={"color": "#64748B", "dash": "dash", "width": 1.5},
        )
    )
    fig.update_layout(
        margin={"l": 16, "r": 16, "t": 16, "b": 16},
        height=320,
        showlegend=True,
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
        xaxis_title=f"實際 {result.target_column}",
        yaxis_title=f"預測 {result.target_column}",
    )
    return fig


def _build_importance_chart(result: TrainingResult) -> go.Figure:
    """建立特徵重要性水平長條圖。"""
    imp_df = result.importance_df.sort_values("重要性", ascending=True)
    fig = px.bar(
        imp_df,
        x="重要性",
        y="特徵",
        orientation="h",
        color_discrete_sequence=["#2563EB"],
        text=imp_df["重要性"].map(lambda v: f"{v:.1f}%"),
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(
        margin={"l": 16, "r": 36, "t": 16, "b": 16},
        height=320,
        xaxis_title="相對重要性 (%)",
        yaxis_title="",
        xaxis={"range": [0, max(float(imp_df["重要性"].max()) * 1.18, 10.0)]},
    )
    return fig


def _render_prediction_form(
    df: pd.DataFrame,
    result: TrainingResult,
    key_prefix: str,
) -> None:
    """渲染預測新的廣告組合輸入表單與結果顯示。"""
    st.subheader("預測新的廣告組合")
    features = result.feature_columns
    cols_per_row = min(max(len(features), 1), 4)
    input_values: dict[str, float | str] = {}

    for row_start in range(0, len(features), cols_per_row):
        row_features = features[row_start : row_start + cols_per_row]
        cols = st.columns(len(row_features))
        for col_widget, feat in zip(cols, row_features):
            with col_widget:
                if feat in result.numeric_columns:
                    col_series = pd.to_numeric(df[feat], errors="coerce").dropna()
                    default_num = DEFAULT_INPUT_VALUES.get(
                        feat, float(col_series.median()) if not col_series.empty else 0.0
                    )
                    input_values[feat] = float(
                        st.number_input(
                            feat,
                            value=float(default_num),
                            step=1.0,
                            key=f"{key_prefix}_input_{feat}",
                        )
                    )
                else:
                    categories = sorted(df[feat].dropna().astype(str).unique().tolist())
                    default_cat = DEFAULT_INPUT_VALUES.get(feat)
                    default_idx = (
                        categories.index(str(default_cat))
                        if default_cat is not None and str(default_cat) in categories
                        else 0
                    )
                    input_values[feat] = str(
                        st.selectbox(
                            feat,
                            options=categories,
                            index=default_idx,
                            key=f"{key_prefix}_input_{feat}",
                        )
                    )

    if st.button("預測銷售額", type="primary", key=f"{key_prefix}_predict_btn"):
        pred_value = predict_single(result, input_values)
        st.session_state["last_prediction"] = pred_value
        history: list[dict[str, Any]] = st.session_state.get("prediction_history", [])
        record = {**input_values, f"預測{result.target_column}": round(pred_value, 2), "模型": result.model_name}
        st.session_state["prediction_history"] = [record, *history][:10]

    last_pred = st.session_state.get("last_prediction")
    if last_pred is not None:
        st.info(f"預測{result.target_column}：**{last_pred:,.2f}**")
    else:
        st.info(f"預測{result.target_column}：請點擊「預測銷售額」計算結果")


def _render_eda_tab(df: pd.DataFrame, target_col: str) -> None:
    """渲染資料探索分頁。"""
    with st.container(horizontal=True):
        st.metric("總資料筆數", f"{len(df):,}", border=True)
        st.metric("欄位數量", f"{df.shape[1]}", border=True)
        st.metric("缺失值總數", f"{int(df.isna().sum().sum()):,}", border=True)

    col_left, col_right = st.columns(2)
    numeric_cols = [c for c in df.select_dtypes(include="number").columns if c != target_col]

    with col_left:
        with st.container(border=True):
            st.subheader("特徵與銷售額關係")
            if numeric_cols:
                x_feat = st.selectbox("選擇數值特徵", options=numeric_cols, key="eda_scatter_x")
                color_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
                color_arg = color_cols[0] if color_cols else None
                fig_scatter = px.scatter(
                    df,
                    x=x_feat,
                    y=target_col,
                    color=color_arg,
                    opacity=0.6,
                )
                fig_scatter.update_layout(margin={"l": 16, "r": 16, "t": 16, "b": 16}, height=320)
                st.plotly_chart(fig_scatter, width="stretch")
            else:
                st.info("目前資料集沒有其他數值特徵可供繪圖。")

    with col_right:
        with st.container(border=True):
            st.subheader("目標欄位分布")
            fig_hist = px.histogram(
                df,
                x=target_col,
                nbins=30,
                color_discrete_sequence=["#2563EB"],
            )
            fig_hist.update_layout(
                margin={"l": 16, "r": 16, "t": 16, "b": 16},
                height=372,
                yaxis_title="筆數",
            )
            st.plotly_chart(fig_hist, width="stretch")

    with st.container(border=True):
        st.subheader("數值統計摘要")
        st.dataframe(df.describe().T, width="stretch", alt="資料集數值欄位統計摘要")

    with st.container(border=True):
        st.subheader("資料明細 (前 100 筆)")
        st.dataframe(df.head(100), hide_index=True, width="stretch", alt="資料集前 100 筆明細")


def _render_results_tab(df: pd.DataFrame, result: TrainingResult) -> None:
    """渲染模型結果分頁（對齊草圖版面配置）。"""
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("R²", f"{result.r2:.4f}", border=True, height="stretch")
    with k2:
        st.metric("RMSE", f"{result.rmse:.2f}", border=True, height="stretch")
    with k3:
        st.metric("MAE", f"{result.mae:.2f}", border=True, height="stretch")
    with k4:
        st.metric(
            "訓練 / 測試筆數",
            f"{result.train_count:,} / {result.test_count:,}",
            border=True,
            height="stretch",
        )

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.subheader("實際值 vs 預測值")
            st.plotly_chart(_build_actual_vs_pred_chart(result), width="stretch")
    with c2:
        with st.container(border=True):
            st.subheader("特徵重要性")
            st.plotly_chart(_build_importance_chart(result), width="stretch")

    with st.container(border=True):
        _render_prediction_form(df, result, key_prefix="main")

    with st.container(border=True):
        st.subheader("資料預覽 (前 3 筆)")
        st.dataframe(df.head(3), hide_index=True, width="stretch", alt="資料集前 3 筆預覽")


def _render_predict_tab(df: pd.DataFrame, result: TrainingResult) -> None:
    """渲染獨立的銷售額預測與歷史紀錄分頁。"""
    with st.container(border=True):
        _render_prediction_form(df, result, key_prefix="tab")

    history: list[dict[str, Any]] = st.session_state.get("prediction_history", [])
    with st.container(border=True):
        st.subheader("近期預測紀錄")
        if history:
            st.dataframe(
                pd.DataFrame(history),
                hide_index=True,
                width="stretch",
                alt="近期廣告組合銷售額預測紀錄",
            )
        else:
            st.caption("尚未產生預測紀錄，請在上方輸入廣告預算並點擊「預測銷售額」。")


def main() -> None:
    """應用程式主進入點。"""
    if "training_result" not in st.session_state:
        st.session_state["training_result"] = None
    if "last_prediction" not in st.session_state:
        st.session_state["last_prediction"] = None
    if "prediction_history" not in st.session_state:
        st.session_state["prediction_history"] = []

    with st.sidebar:
        st.header("ML 設定")
        uploaded_file = st.file_uploader("1. 上傳資料 (CSV)", type=["csv"], key="csv_uploader")

        if uploaded_file is not None:
            df = load_uploaded_csv(uploaded_file.getvalue())
            source_name = uploaded_file.name
        elif DEFAULT_CSV_PATH.exists():
            df = load_default_csv(str(DEFAULT_CSV_PATH))
            source_name = DEFAULT_CSV_PATH.name
        else:
            st.error("找不到預設資料檔 advSale.csv，請上傳 CSV 檔案。")
            st.stop()

        st.caption(f"目前資料：{source_name}（{len(df):,} 筆 · {df.shape[1]} 欄）")

        numeric_all = df.select_dtypes(include="number").columns.tolist()
        if not numeric_all:
            st.error("資料集中沒有可用的數值目標欄位。")
            st.stop()

        default_target_idx = numeric_all.index("銷售額") if "銷售額" in numeric_all else len(numeric_all) - 1
        target_col = st.selectbox(
            "2. 目標欄位",
            options=numeric_all,
            index=default_target_idx,
            key="target_col",
        )

        st.markdown("**3. 特徵欄位**")
        candidate_features = [c for c in df.columns if c != target_col]
        selected_features: list[str] = []
        for feat in candidate_features:
            is_numeric = pd.api.types.is_numeric_dtype(df[feat])
            label = feat if is_numeric else f"{feat} (類別，One-Hot)"
            if st.checkbox(label, value=True, key=f"feat_{feat}"):
                selected_features.append(feat)

        model_name = st.selectbox(
            "4. 模型",
            options=list(MODEL_NAMES),
            index=0,
            key="model_name",
        )

        test_pct = st.slider(
            "5. 測試集比例 (%)",
            min_value=10,
            max_value=40,
            value=20,
            step=5,
            key="test_pct",
        )

        train_clicked = st.button("開始訓練", type="primary", width="stretch", key="train_btn")

    if train_clicked or st.session_state["training_result"] is None:
        if not selected_features:
            st.warning("請在左側至少勾選一個特徵欄位再開始訓練。", title="未選擇特徵")
        else:
            try:
                result = train_and_evaluate(
                    df=df,
                    target_column=target_col,
                    feature_columns=selected_features,
                    model_name=model_name,
                    test_size=test_pct / 100.0,
                )
                st.session_state["training_result"] = result
                st.session_state["last_prediction"] = None
            except ValueError as exc:
                st.error(str(exc), title="訓練失敗")

    st.title("廣告投放 → 銷售額預測")
    active_tab = st.segmented_control(
        "功能分頁",
        options=["資料探索", "模型結果", "銷售額預測"],
        default="模型結果",
        label_visibility="collapsed",
        key="active_tab",
    )

    current_result: TrainingResult | None = st.session_state["training_result"]

    if active_tab == "資料探索":
        _render_eda_tab(df, target_col)
    elif active_tab == "模型結果":
        if current_result is None:
            st.info("請於左側設定參數並點擊「開始訓練」。")
        else:
            _render_results_tab(df, current_result)
    elif active_tab == "銷售額預測":
        if current_result is None:
            st.info("請先於左側完成模型訓練後再進行銷售額預測。")
        else:
            _render_predict_tab(df, current_result)


if __name__ == "__main__":
    main()
