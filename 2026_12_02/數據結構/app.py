import io
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Feature 與 Label 比較分析",
    page_icon=":material/analytics:",
    layout="wide",
)

DEFAULT_DATA_PATH = Path(__file__).parent / "房產資料集.csv"


@st.cache_data
def load_default_csv(path: str) -> pd.DataFrame:
    """讀取預設的 CSV 資料集。"""
    return pd.read_csv(path)


@st.cache_data
def load_uploaded_csv(file_bytes: bytes) -> pd.DataFrame:
    """讀取使用者上傳的 CSV 位元組資料，依序嘗試常見編碼。"""
    for encoding in ("utf-8", "utf-8-sig", "cp950", "big5"):
        try:
            return pd.read_csv(io.BytesIO(file_bytes), encoding=encoding)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(io.BytesIO(file_bytes), encoding="latin1")


def get_column_types(df: pd.DataFrame, columns: list[str]) -> tuple[list[str], list[str]]:
    """將指定欄位區分為數值型與類別型。"""
    numeric_cols = [c for c in columns if pd.api.types.is_numeric_dtype(df[c])]
    categorical_cols = [c for c in columns if c not in numeric_cols]
    return numeric_cols, categorical_cols


def build_feature_vs_label_chart(
    df: pd.DataFrame,
    feature: str,
    label: str,
    color_col: str | None = None,
    show_trendline: bool = False,
    cat_chart_mode: str = "箱型圖",
    height: int = 460,
) -> tuple[go.Figure, dict[str, Any]]:
    """依據 Feature 與 Label 的資料型態建立對應的 Plotly 比較圖表與統計摘要。"""
    is_feat_num = pd.api.types.is_numeric_dtype(df[feature])
    is_label_num = pd.api.types.is_numeric_dtype(df[label])
    hover_cols = [c for c in df.columns if c not in (feature, label)]
    stats: dict[str, Any] = {}

    if is_feat_num and is_label_num:
        fig = px.scatter(
            df,
            x=feature,
            y=label,
            color=color_col,
            hover_data=hover_cols,
            title=f"{feature} vs {label}",
        )
        fig.update_traces(marker={"size": 12, "opacity": 0.88, "line": {"width": 1, "color": "white"}})

        valid = df[[feature, label]].dropna()
        if len(valid) >= 2 and valid[feature].nunique() > 1:
            corr = float(valid[feature].corr(valid[label]))
            slope, intercept = np.polyfit(valid[feature].to_numpy(), valid[label].to_numpy(), 1)
            r_squared = corr**2
            stats["corr"] = corr
            stats["r2"] = r_squared
            stats["slope"] = float(slope)
            stats["intercept"] = float(intercept)

            if show_trendline:
                x_line = np.linspace(valid[feature].min(), valid[feature].max(), 100)
                y_line = slope * x_line + intercept
                fig.add_trace(
                    go.Scatter(
                        x=x_line,
                        y=y_line,
                        mode="lines",
                        name=f"線性趨勢線 (R²={r_squared:.3f})",
                        line={"dash": "dash", "width": 2},
                    )
                )
    elif not is_feat_num and is_label_num:
        if cat_chart_mode == "平均值長條圖":
            grouped = (
                df.groupby(feature, dropna=False)[label]
                .agg(["mean", "count"])
                .reset_index()
                .rename(columns={"mean": f"{label}_平均", "count": "樣本數"})
            )
            fig = px.bar(
                grouped,
                x=feature,
                y=f"{label}_平均",
                color=feature,
                hover_data=["樣本數"],
                text_auto=".1f",
                title=f"各「{feature}」之「{label}」平均值比較",
            )
        else:
            fig = px.box(
                df,
                x=feature,
                y=label,
                color=feature,
                points="all",
                hover_data=hover_cols,
                title=f"各「{feature}」之「{label}」分佈箱型圖",
            )
        group_means = df.groupby(feature, dropna=False)[label].mean()
        if not group_means.empty:
            stats["top_group"] = str(group_means.idxmax())
            stats["top_mean"] = float(group_means.max())
            stats["low_group"] = str(group_means.idxmin())
            stats["low_mean"] = float(group_means.min())
    elif is_feat_num and not is_label_num:
        fig = px.box(
            df,
            x=label,
            y=feature,
            color=label,
            points="all",
            hover_data=hover_cols,
            title=f"不同「{label}」類別下的「{feature}」分佈",
        )
    else:
        ct = pd.crosstab(df[feature], df[label]).reset_index()
        melted = ct.melt(id_vars=feature, var_name=label, value_name="筆數")
        fig = px.bar(
            melted,
            x=feature,
            y="筆數",
            color=label,
            barmode="group",
            text_auto=True,
            title=f"「{feature}」與「{label}」交叉筆數比較",
        )

    fig.update_layout(
        height=height,
        margin={"l": 20, "r": 20, "t": 55, "b": 20},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
    )
    return fig, stats


st.title("Feature 與 Label 比較分析儀表板", icon=":material/analytics:")
st.caption("對應 features_labels.ipynb 的資料結構概念，透過互動式圖表比較特徵矩陣 X 與標籤向量 y 的關聯。")

# --- 側邊欄：資料來源與欄位設定 ---
with st.sidebar:
    st.header("資料與欄位設定", icon=":material/tune:")
    uploaded_file = st.file_uploader(
        "上傳自訂 CSV 資料集",
        type=["csv"],
        help="若未上傳，系統將預設載入「房產資料集.csv」。",
    )

    if uploaded_file is not None:
        df_raw = load_uploaded_csv(uploaded_file.getvalue())
        data_source_name = uploaded_file.name
    else:
        if not DEFAULT_DATA_PATH.exists():
            st.error(f"找不到預設資料集：{DEFAULT_DATA_PATH}")
            st.stop()
        df_raw = load_default_csv(str(DEFAULT_DATA_PATH))
        data_source_name = DEFAULT_DATA_PATH.name

    st.caption(f"目前資料來源：`{data_source_name}`")

    all_columns = df_raw.columns.tolist()
    if len(all_columns) < 2:
        st.error("資料集至少需要 2 個欄位（1 個 Feature 與 1 個 Label）。")
        st.stop()

    numeric_all, categorical_all = get_column_types(df_raw, all_columns)
    default_label = (
        "房屋總價_萬元"
        if "房屋總價_萬元" in all_columns
        else (numeric_all[-1] if numeric_all else all_columns[-1])
    )
    label_col = st.selectbox(
        "選擇標籤欄位 (Label y)",
        options=all_columns,
        index=all_columns.index(default_label),
    )

    candidate_features = [c for c in all_columns if c != label_col]
    feature_cols = st.multiselect(
        "選擇特徵欄位 (Features X)",
        options=candidate_features,
        default=candidate_features,
    )

    if not feature_cols:
        st.warning("請至少選擇 1 個特徵欄位 (Feature)。", icon=":material/warning:")
        st.stop()

    # 類別篩選器
    filter_cat_cols = [c for c in categorical_all if df_raw[c].nunique() <= 20]
    df_filtered = df_raw.copy()
    if filter_cat_cols:
        st.divider()
        st.subheader("資料篩選", icon=":material/filter_alt:")
        for col in filter_cat_cols:
            unique_vals = df_raw[col].dropna().unique().tolist()
            if 1 < len(unique_vals) <= 5:
                selected_vals = st.pills(
                    f"篩選 {col}",
                    options=unique_vals,
                    default=unique_vals,
                    selection_mode="multi",
                    key=f"filter_{col}",
                )
            else:
                selected_vals = st.multiselect(
                    f"篩選 {col}",
                    options=unique_vals,
                    default=unique_vals,
                    key=f"filter_{col}",
                )
            if selected_vals:
                df_filtered = df_filtered[df_filtered[col].isin(selected_vals)]
            else:
                df_filtered = df_filtered.iloc[0:0]

if df_filtered.empty:
    st.warning("目前的篩選條件下沒有任何資料，請調整側邊欄的篩選選項。", icon=":material/info:")
    st.stop()

X = df_filtered[feature_cols]
y = df_filtered[label_col]
num_features, cat_features = get_column_types(df_filtered, feature_cols)

# --- 頂部 KPI 摘要區 ---
kpi_cols = st.columns(4)
kpi_cols[0].metric("樣本數 (Rows)", f"{len(df_filtered)} 筆")
kpi_cols[1].metric("特徵矩陣 X 形狀", f"{X.shape}")
kpi_cols[2].metric("標籤向量 y 形狀", f"{y.shape}")
if pd.api.types.is_numeric_dtype(y):
    kpi_cols[3].metric(f"{label_col} 平均值", f"{y.mean():,.1f}")
else:
    kpi_cols[3].metric(f"{label_col} 類別數", f"{y.nunique()} 種")

# --- 主要分頁 ---
tab_single, tab_corr, tab_overview, tab_structure = st.tabs(
    [
        ":material/scatter_plot: 單一特徵比較",
        ":material/grid_on: 相關性分析",
        ":material/view_comfy: 多特徵總覽",
        ":material/table_view: X / y 資料結構",
    ]
)

# === 分頁 1：單一特徵 vs 標籤互動圖 ===
with tab_single:
    ctrl_cols = st.columns([2, 1.5, 1.5], vertical_alignment="bottom")
    with ctrl_cols[0]:
        if len(feature_cols) <= 5:
            selected_feature = st.segmented_control(
                "選擇要比較的特徵 (X)",
                options=feature_cols,
                default=feature_cols[0],
                key="single_feature_seg",
            )
            if selected_feature is None:
                selected_feature = feature_cols[0]
        else:
            selected_feature = st.selectbox(
                "選擇要比較的特徵 (X)",
                options=feature_cols,
                index=0,
                key="single_feature_sel",
            )

    color_options = ["無分色"] + [c for c in feature_cols if c != selected_feature]
    default_color_idx = color_options.index("行政區域") if "行政區域" in color_options else 0
    with ctrl_cols[1]:
        color_choice = st.selectbox("點位分色欄位 (Hue)", options=color_options, index=default_color_idx)
    active_color = None if color_choice == "無分色" else color_choice

    is_feat_num = pd.api.types.is_numeric_dtype(df_filtered[selected_feature])
    is_label_num = pd.api.types.is_numeric_dtype(y)

    show_trendline = False
    cat_mode = "箱型圖"
    with ctrl_cols[2]:
        if is_feat_num and is_label_num:
            show_trendline = st.toggle("顯示線性趨勢線", value=True)
        elif not is_feat_num and is_label_num:
            cat_mode = st.segmented_control(
                "類別圖表類型",
                options=["箱型圖", "平均值長條圖"],
                default="箱型圖",
            ) or "箱型圖"

    fig_single, stats = build_feature_vs_label_chart(
        df_filtered,
        feature=selected_feature,
        label=label_col,
        color_col=active_color,
        show_trendline=show_trendline,
        cat_chart_mode=cat_mode,
        height=480,
    )
    st.plotly_chart(fig_single, alt=f"{selected_feature} 與 {label_col} 的關係比較圖")

    if "corr" in stats:
        stat_cols = st.columns(3)
        stat_cols[0].metric("Pearson 相關係數 (r)", f"{stats['corr']:.3f}")
        stat_cols[1].metric("判定係數 (R²)", f"{stats['r2']:.3f}")
        stat_cols[2].metric("線性斜率", f"{stats['slope']:.2f}")
    elif "top_group" in stats:
        stat_cols = st.columns(2)
        stat_cols[0].metric(f"平均 {label_col} 最高類別", stats["top_group"], f"{stats['top_mean']:,.1f}")
        stat_cols[1].metric(f"平均 {label_col} 最低類別", stats["low_group"], f"{stats['low_mean']:,.1f}")

# === 分頁 2：特徵與標籤相關性分析 ===
with tab_corr:
    if not pd.api.types.is_numeric_dtype(y):
        st.info(
            f"目前的標籤 `{label_col}` 為類別型欄位，相關係數計算僅適用於數值型標籤與數值型特徵。",
            icon=":material/info:",
        )
    elif not num_features:
        st.info("目前選定的特徵中沒有數值型欄位，無法計算相關係數。", icon=":material/info:")
    else:
        corr_cols = num_features + [label_col]
        corr_matrix = df_filtered[corr_cols].corr(numeric_only=True)
        label_corr = (
            corr_matrix[label_col]
            .drop(index=label_col)
            .sort_values(key=lambda s: s.abs(), ascending=True)
        )

        corr_df = pd.DataFrame(
            {
                "特徵": label_corr.index,
                "相關係數": label_corr.values,
                "方向": ["正相關" if v >= 0 else "負相關" for v in label_corr.values],
            }
        )

        col_left, col_right = st.columns(2, gap="medium")
        with col_left:
            fig_bar = px.bar(
                corr_df,
                x="相關係數",
                y="特徵",
                orientation="h",
                color="方向",
                color_discrete_map={"正相關": "#2563eb", "負相關": "#ea580c"},
                text_auto=".3f",
                title=f"各數值特徵對「{label_col}」的相關係數",
            )
            fig_bar.update_layout(height=420, xaxis_range=[-1.05, 1.05])
            st.plotly_chart(fig_bar, alt=f"各數值特徵與 {label_col} 的相關係數長條圖")

        with col_right:
            fig_heat = px.imshow(
                corr_matrix,
                text_auto=".2f",
                color_continuous_scale="RdBu_r",
                zmin=-1,
                zmax=1,
                aspect="auto",
                title="數值特徵與標籤相關係數熱力圖",
            )
            fig_heat.update_layout(height=420)
            st.plotly_chart(fig_heat, alt="數值特徵與標籤相關係數熱力圖")

# === 分頁 3：多特徵並列總覽 ===
with tab_overview:
    ov_color_options = ["無分色"] + cat_features + [c for c in num_features]
    ov_default_idx = ov_color_options.index("行政區域") if "行政區域" in ov_color_options else 0
    ov_color_choice = st.selectbox(
        "總覽統一分色欄位 (數值特徵散佈圖適用)",
        options=ov_color_options,
        index=ov_default_idx,
        key="overview_color",
    )
    ov_trendline = st.toggle("所有數值特徵顯示趨勢線", value=True, key="overview_trendline")

    grid_cols = st.columns(2, gap="medium")
    for idx, feat in enumerate(feature_cols):
        active_ov_color = None if (ov_color_choice == "無分色" or ov_color_choice == feat) else ov_color_choice
        with grid_cols[idx % 2]:
            with st.container(border=True):
                fig_mini, _ = build_feature_vs_label_chart(
                    df_filtered,
                    feature=feat,
                    label=label_col,
                    color_col=active_ov_color,
                    show_trendline=ov_trendline,
                    height=350,
                )
                st.plotly_chart(fig_mini, alt=f"{feat} 與 {label_col} 關係總覽圖")

# === 分頁 4：資料結構 (X 與 y) 與預覽 ===
with tab_structure:
    struct_left, struct_right = st.columns([1.4, 1], gap="medium")
    with struct_left:
        with st.container(border=True):
            st.subheader("特徵矩陣 X (2D DataFrame)", icon=":material/table_chart:")
            st.caption(f"形狀 (樣本數, 特徵數)：`{X.shape}`｜數值型 {len(num_features)} 個、類別型 {len(cat_features)} 個")
            dtypes_df = pd.DataFrame(
                {
                    "特徵名稱": X.columns,
                    "Pandas 型態": [str(t) for t in X.dtypes],
                    "欄位分類": ["數值型" if c in num_features else "類別型" for c in X.columns],
                    "不重複值數": [int(X[c].nunique()) for c in X.columns],
                }
            )
            st.dataframe(dtypes_df, hide_index=True, alt="特徵矩陣 X 的欄位名稱與資料型態摘要")

    with struct_right:
        with st.container(border=True):
            st.subheader("標籤向量 y (1D Series)", icon=":material/target:")
            st.caption(f"目標欄位：`{label_col}`｜形狀 (樣本數,)：`{y.shape}`｜型態：`{y.dtype}`")
            if pd.api.types.is_numeric_dtype(y):
                y_summary = pd.DataFrame(
                    {
                        "統計量": ["最小值", "中位數", "平均值", "最大值", "標準差"],
                        "數值": [
                            f"{y.min():,.2f}",
                            f"{y.median():,.2f}",
                            f"{y.mean():,.2f}",
                            f"{y.max():,.2f}",
                            f"{y.std():,.2f}" if len(y) > 1 else "0.00",
                        ],
                    }
                )
                st.dataframe(y_summary, hide_index=True, alt="標籤向量 y 的數值統計摘要")
            else:
                vc_df = y.value_counts().reset_index()
                vc_df.columns = [label_col, "筆數"]
                st.dataframe(vc_df, hide_index=True, alt="標籤向量 y 的類別分佈")

    st.subheader("完整資料集預覽", icon=":material/dataset:")
    st.dataframe(df_filtered, hide_index=True, alt=f"{data_source_name} 篩選後的資料預覽")

    with st.expander("檢視數值欄位描述性統計 (df.describe())"):
        st.dataframe(df_filtered.describe().T, alt="數值欄位描述性統計表")
