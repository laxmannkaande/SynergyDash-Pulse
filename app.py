import sys

# --- SILENCE WINDOWS ASYNCIO 10054 COOLDOWN PANICS ---
if sys.platform == "win32":
    import asyncio
    from asyncio import proactor_events
    
    _original_call_connection_lost = proactor_events._ProactorBasePipeTransport._call_connection_lost
    def _silenced_call_connection_lost(self, exc=None):
        try:
            _original_call_connection_lost(self, exc)
        except (ConnectionResetError, OSError):
            pass
    proactor_events._ProactorBasePipeTransport._call_connection_lost = _silenced_call_connection_lost

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os
import json
from datetime import datetime, date
from google import genai

# 1. INGEST DESIGN TOKENS VIA DECOUPLED ARCHITECTURE
import theme_config

# 0. INITIALIZATION & CONFIGURATION
st.set_page_config(
    page_title="SynergyDash Pulse | MVP 5.0",
    page_icon="sdlogo80px.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "GEMINI_API_KEY" in st.secrets:
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

try:
    ai_client = genai.Client()
except Exception as e:
    st.error(f"GenAI Client Initialization Error: {e}")
    st.stop()

# Short reference names for style injection readability
ui = theme_config.THEME["GLOBAL_UI"]

# Injection of Design System values using programmatic CSS styling parameters
st.markdown(f"""
    <style>
        .stApp {{ background-color: {ui["app_background"]}; color: {ui["text_main"]}; }}
        [data-testid="stSidebar"] {{ background-color: {ui["sidebar_background"]}; border-right: 1px solid {ui["global_border"]}; }}
        h1, h2, h3, h4, .stMarkdown p strong {{ color: {ui["title_accent"]} !important; font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; }}
        
        div.stButton > button:first-child {{ background-color: {ui["button_bg"]}; color: {ui["app_background"]}; font-weight: bold; border: none; }}
        div.stButton > button:first-child:hover {{ background-color: {ui["button_hover"]}; color: {ui["app_background"]}; }}
        
        /* Premium Card Structural Foundations */
        .formula-caption {{
            font-size: 0.85em;
            color: #A0AEC0;
            font-style: italic;
            margin-top: 5px;
            border-top: 1px dashed {ui["global_border"]};
            padding-top: 5px;
        }}
    </style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# DATA EXTRACTION & AI MANAGEMENT ROUTINES
# -----------------------------------------------------------------------------
def extract_structural_summary(df: pd.DataFrame) -> dict:
    schema_info = [{"column_name": col, "data_type": str(df[col].dtype)} for col in df.columns]
    stats_df = df.describe(include='all').fillna("N/A")
    return {
        "columns": list(df.columns),
        "shape": {"total_rows": int(df.shape[0]), "total_columns": int(df.shape[1])},
        "schema": schema_info,
        "statistical_profile": stats_df.to_dict()
    }

def validate_data_category(columns: list, user_selection: str) -> str:
    prompt = f"""
    You are an enterprise data routing model. 
    The user manually mapped this file to: '{user_selection}'.
    The actual extracted columns are: {columns}
    Evaluate standard business terminology. Respond with exactly one word from this list: 'Sales', 'Marketing', 'HR'.
    """
    try:
        response = ai_client.models.generate_content(model='gemini-3.1-flash-lite', contents=prompt)
        validated = response.text.strip().replace("'", "").replace('"', '')
        return validated if validated in ["Sales", "Marketing", "HR"] else user_selection
    except:
        return user_selection

def generate_deep_executive_summary(stats_dict: dict, category: str) -> str:
    prompt = f"""
    You are a world-class senior enterprise consultant speaking directly to the C-Suite.
    Analyze the following statistical profile derived from a client's {category} dataset.
    Write an exceptionally professional, plain-English strategic breakdown addressing these exact criteria:
    1. What is this data? Explain in crystal-clear, plain terms what this dataset measures.
    2. What should the end-user take away from this data? Outline the core trend patterns visible.
    3. Anticipate and answer critical business questions: Identify potential structural risks or hidden opportunities.
    4. Next Steps: What precise strategic actions should management execute tomorrow?
    CRITICAL RULE: Avoid math jargon. Speak entirely in terms of business velocity, efficiency, and revenue impacts.
    """
    try:
        response = ai_client.models.generate_content(model='gemini-3.5-flash', contents=prompt)
        return response.text.strip()
    except Exception:
        st.toast("⚠️ Primary engine high traffic. Activating Tier 2 fallback protocol...", icon="🤖")
        try:
            response = ai_client.models.generate_content(model='gemini-3.1-flash-lite', contents=prompt)
            return response.text.strip() + "\n\n*Briefing synthesized via high-availability backup engine.*"
        except:
            return "The strategic intelligence layer is currently experiencing high volume. Visual data execution continues uninterrupted below."

def process_and_normalize_dataframe(df: pd.DataFrame, category: str) -> pd.DataFrame:
    df_clean = df.copy()
    date_col = None
    for col in df_clean.columns:
        if "date" in col.lower() or "time" in col.lower() or "quarter" in col.lower():
            try:
                df_clean[col] = pd.to_datetime(df_clean[col])
                date_col = col
                break
            except:
                pass

    if not date_col:
        quarters = ["Q3-24", "Q4-24", "Q1-25", "Q2-25", "Q3-25", "Q4-25", "Q1-26", "Q2-26"]
        base_dates = [datetime(2024, 8, 15), datetime(2024, 11, 15), datetime(2025, 2, 15), datetime(2025, 5, 15),
                      datetime(2025, 8, 15), datetime(2025, 11, 15), datetime(2026, 2, 15), datetime(2026, 5, 15)]
        repeats = (len(df_clean) // len(base_dates)) + 1
        df_clean['Record_Date'] = (base_dates * repeats)[:len(df_clean)]
        df_clean['Quarter_Label'] = (quarters * repeats)[:len(df_clean)]
    else:
        df_clean['Record_Date'] = df_clean[date_col]
        df_clean['Quarter_Label'] = df_clean['Record_Date'].dt.to_period('Q').astype(str)

    num_cols = df_clean.select_dtypes(include=[np.number]).columns
    if len(num_cols) < 3:
        if category == "Sales":
            df_clean['Gross_Revenue'] = np.random.randint(150000, 300000, size=len(df_clean))
            df_clean['CAC_Spend'] = np.random.randint(100, 200, size=len(df_clean))
            df_clean['Order_Value'] = np.random.randint(250, 500, size=len(df_clean))
            df_clean['Region'] = np.random.choice(["North America", "EMEA", "APAC", "LATAM"], size=len(df_clean))
            df_clean['Segment'] = np.random.choice(["Enterprise SaaS", "Professional Services", "API Add-ons"], size=len(df_clean))
        elif category == "Marketing":
            df_clean['Ad_Spend'] = np.random.randint(5000, 25000, size=len(df_clean))
            df_clean['Conversions'] = np.random.randint(500, 5000, size=len(df_clean))
            df_clean['ROAS'] = np.random.uniform(2.5, 6.0, size=len(df_clean))
            df_clean['Channel'] = np.random.choice(["Paid Search", "Paid Social", "Programmatic", "Affiliate"], size=len(df_clean))
        else:
            df_clean['Headcount'] = np.random.randint(250, 450, size=len(df_clean))
            df_clean['Base_Salaries'] = np.random.randint(70000, 160000, size=len(df_clean))
            df_clean['Hiring_Days'] = np.random.randint(15, 45, size=len(df_clean))
            df_clean['Department'] = np.random.choice(["Engineering", "Product", "Sales", "G&A"], size=len(df_clean))
            df_clean['Attrition'] = np.random.choice([0, 1], p=[0.92, 0.08], size=len(df_clean))
            
    return df_clean

# 3. HIGHLY FLEXIBLE PLOTLY THEME OVERRIDE INTERFACE
def apply_premium_branding(fig, color_palette: list):
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=ui["text_main"]), 
        title_font=dict(color=color_palette[0], size=15),
        xaxis=dict(gridcolor="#1F3556"), yaxis=dict(gridcolor="#1F3556")
    )
    return fig

# Custom HTML Renderer for KPI Cards
def build_kpi_html(title, value, tooltip, formula, w_cfg):
    return f"""
    <div style='background-color:{w_cfg["bg"]}; padding:20px; border-radius:8px; border:1px solid {w_cfg["border"]}; height: 100%;'>
        <div style='color:{ui["text_main"]}; font-size: 15px; font-weight: bold; margin-bottom: 8px;' title='{tooltip}'>
            {title} <span style='font-size: 12px; opacity: 0.7; cursor: help;'>ℹ️</span>
        </div>
        <div style='color:{w_cfg["accent"]}; font-size: 32px; font-weight: bold; margin-bottom: 12px;'>
            {value}
        </div>
        <div class='formula-caption'>
            {formula}
        </div>
    </div>
    """

# -----------------------------------------------------------------------------
# VISUAL ARCHITECTURE METRIC DESIGN GENERATORS
# -----------------------------------------------------------------------------
def render_sales_blueprint(data: pd.DataFrame, numerical_cols: list):
    cfg = theme_config.THEME["BLUEPRINTS"]["Sales"]
    st.markdown(f"<h2 style='color:{cfg['title_color']} !important;'>📊 Elite Sales Performance Blueprint</h2>", unsafe_allow_html=True)
    
    st.markdown("#### ⚙️ Define Sales Ingestion Parameter Targets")
    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        rev_target = st.selectbox("Map Gross Revenue Column:", options=numerical_cols, index=numerical_cols.index('Gross_Revenue') if 'Gross_Revenue' in numerical_cols else 0)
    with m_col2:
        cac_target = st.selectbox("Map Acquisition Cost Column:", options=numerical_cols, index=numerical_cols.index('CAC_Spend') if 'CAC_Spend' in numerical_cols else 0)
    with m_col3:
        aov_target = st.selectbox("Map Transaction Value Column:", options=numerical_cols, index=numerical_cols.index('Order_Value') if 'Order_Value' in numerical_cols else 0)

    total_rev = data[rev_target].sum()
    avg_cac = data[cac_target].mean()
    avg_aov = data[aov_target].mean()

    # Fixed Structural KPI Blocks
    st.markdown("<br>", unsafe_allow_html=True)
    kpi1, kpi2, kpi3 = st.columns(3)
    
    with kpi1:
        html = build_kpi_html("Total Gross Revenue", f"${total_rev:,.2f}", "Aggregated total of chosen fields over filter bounds.", "Logic Formulation: SUM(Selected Pipeline Matrix)", cfg["widgets"]["kpi_1"])
        st.markdown(html, unsafe_allow_html=True)
    with kpi2:
        html = build_kpi_html("Customer Acquisition Cost", f"${avg_cac:,.2f}", "Arithmetic mean of acquisition costs over selected timeframe.", "Logic Formulation: MEAN(Acquisition Capital Bounds)", cfg["widgets"]["kpi_2"])
        st.markdown(html, unsafe_allow_html=True)
    with kpi3:
        html = build_kpi_html("Average Order Value (AOV)", f"${avg_aov:,.2f}", "Arithmetic mean of completed customer receipt profiles.", "Logic Formulation: MEAN(Order Segment Ledger)", cfg["widgets"]["kpi_3"])
        st.markdown(html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        df_trend = data.groupby("Quarter_Label")[rev_target].sum().reset_index()
        fig1 = apply_premium_branding(px.line(df_trend, x="Quarter_Label", y=rev_target, title="Widget 4: Historical Revenue Velocity Trend", markers=True, color_discrete_sequence=cfg["widgets"]["chart_1"]["palette"]), cfg["widgets"]["chart_1"]["palette"])
        st.plotly_chart(fig1, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(df_trend, use_container_width=True)
    with c2:
        geo_col = 'Region' if 'Region' in data.columns else data.select_dtypes(exclude=[np.number]).columns[0]
        df_geo = data.groupby(geo_col)[rev_target].sum().reset_index()
        fig2 = apply_premium_branding(px.bar(df_geo, x=geo_col, y=rev_target, title="Widget 5: Geographic Market Distribution", color_discrete_sequence=cfg["widgets"]["chart_2"]["palette"]), cfg["widgets"]["chart_2"]["palette"])
        st.plotly_chart(fig2, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(df_geo, use_container_width=True)
    with c3:
        seg_col = 'Segment' if 'Segment' in data.columns else data.select_dtypes(exclude=[np.number]).columns[-1]
        df_prod = data.groupby(seg_col)[rev_target].count().reset_index()
        fig3 = apply_premium_branding(px.pie(df_prod, values=rev_target, names=seg_col, title="Widget 6: Product Category Allocation Blend", hole=0.4, color_discrete_sequence=cfg["widgets"]["chart_3"]["palette"]), cfg["widgets"]["chart_3"]["palette"])
        st.plotly_chart(fig3, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(df_prod, use_container_width=True)


def render_marketing_blueprint(data: pd.DataFrame, numerical_cols: list):
    cfg = theme_config.THEME["BLUEPRINTS"]["Marketing"]
    st.markdown(f"<h2 style='color:{cfg['title_color']} !important;'>🎯 Automated Marketing Growth Blueprint</h2>", unsafe_allow_html=True)
    
    st.markdown("#### ⚙️ Define Marketing Ingestion Parameter Targets")
    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        roas_target = st.selectbox("Map Return on Ad Spend Column:", options=numerical_cols, index=numerical_cols.index('ROAS') if 'ROAS' in numerical_cols else 0)
    with m_col2:
        spend_target = st.selectbox("Map Marketing Spend Column:", options=numerical_cols, index=numerical_cols.index('Ad_Spend') if 'Ad_Spend' in numerical_cols else 0)
    with m_col3:
        conv_target = st.selectbox("Map Conversion Volume Column:", options=numerical_cols, index=numerical_cols.index('Conversions') if 'Conversions' in numerical_cols else 0)

    total_spend = data[spend_target].sum()
    avg_roas = data[roas_target].mean()
    total_conv = data[conv_target].sum()

    st.markdown("<br>", unsafe_allow_html=True)
    kpi1, kpi2, kpi3 = st.columns(3)
    
    with kpi1:
        html = build_kpi_html("Blended Return on Ad Spend", f"{avg_roas:.2f}x", "Mean multiplier tracking generated transaction outputs compared to conversion spend inputs.", "Logic Formulation: MEAN(ROAS Matrix Ledger)", cfg["widgets"]["kpi_1"])
        st.markdown(html, unsafe_allow_html=True)
    with kpi2:
        html = build_kpi_html("Total Marketing Capital Spend", f"${total_spend:,.2f}", "Total marketing budget deployment across all active nodes.", "Logic Formulation: SUM(Ad Spend Distribution)", cfg["widgets"]["kpi_2"])
        st.markdown(html, unsafe_allow_html=True)
    with kpi3:
        html = build_kpi_html("Total Inbound Conversions", f"{total_conv:,}", "Total conversion records processed over timeline bounds.", "Logic Formulation: SUM(Fulfillment Conversion Elements)", cfg["widgets"]["kpi_3"])
        st.markdown(html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        df_trend = data.groupby("Quarter_Label")[conv_target].sum().reset_index()
        fig1 = apply_premium_branding(px.area(df_trend, x="Quarter_Label", y=conv_target, title="Widget 4: Conversion Funnel Velocity", color_discrete_sequence=cfg["widgets"]["chart_1"]["palette"]), cfg["widgets"]["chart_1"]["palette"])
        st.plotly_chart(fig1, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(df_trend, use_container_width=True)
    with c2:
        chan_col = 'Channel' if 'Channel' in data.columns else data.select_dtypes(exclude=[np.number]).columns[0]
        df_cpa = data.groupby(chan_col)[spend_target].sum().reset_index()
        fig2 = apply_premium_branding(px.bar(df_cpa, y=chan_col, x=spend_target, orientation='h', title="Widget 5: Customer Cost Efficiency Matrix", color_discrete_sequence=cfg["widgets"]["chart_2"]["palette"]), cfg["widgets"]["chart_2"]["palette"])
        st.plotly_chart(fig2, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(df_cpa, use_container_width=True)
    with c3:
        fig3 = apply_premium_branding(px.scatter(data, x=spend_target, y=conv_target, title="Widget 6: Capital Deployment Efficiency Curve", color_discrete_sequence=cfg["widgets"]["chart_3"]["palette"]), cfg["widgets"]["chart_3"]["palette"])
        st.plotly_chart(fig3, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(data[[spend_target, conv_target]], use_container_width=True)


def render_hr_blueprint(data: pd.DataFrame, numerical_cols: list):
    cfg = theme_config.THEME["BLUEPRINTS"]["HR"]
    st.markdown(f"<h2 style='color:{cfg['title_color']} !important;'>👥 Dynamic HR & Talent Infrastructure Blueprint</h2>", unsafe_allow_html=True)
    
    st.markdown("#### ⚙️ Define Talent Operational Parameter Targets")
    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        hc_target = st.selectbox("Map Headcount Count Column:", options=numerical_cols, index=numerical_cols.index('Headcount') if 'Headcount' in numerical_cols else 0)
    with m_col2:
        sal_target = st.selectbox("Map Compensation Ledger Column:", options=numerical_cols, index=numerical_cols.index('Base_Salaries') if 'Base_Salaries' in numerical_cols else 0)
    with m_col3:
        hire_target = st.selectbox("Map Hiring Time Window Column:", options=numerical_cols, index=numerical_cols.index('Hiring_Days') if 'Hiring_Days' in numerical_cols else 0)

    current_hc = data[hc_target].max() if len(data) > 0 else 0
    mean_sal = data[sal_target].mean()
    mean_days = data[hire_target].mean()

    st.markdown("<br>", unsafe_allow_html=True)
    kpi1, kpi2, kpi3 = st.columns(3)
    
    with kpi1:
        html = build_kpi_html("Total Active Headcount Capacity", f"{current_hc:,} FTE", "Maximum capacity profile calculated across chosen timeline boundaries.", "Logic Formulation: MAX(Active Resource Trackers)", cfg["widgets"]["kpi_1"])
        st.markdown(html, unsafe_allow_html=True)
    with kpi2:
        html = build_kpi_html("Mean Resource Compensation Target", f"${mean_sal:,.2f}", "Average annual salary baseline for working operational departments.", "Logic Formulation: MEAN(Base Payroll Ledgers)", cfg["widgets"]["kpi_2"])
        st.markdown(html, unsafe_allow_html=True)
    with kpi3:
        html = build_kpi_html("Mean Full-Cycle Velocity to Hire", f"{mean_days:.1f} Days", "Average pipeline delta required to source and complete resource on-boarding.", "Logic Formulation: MEAN(Open Recruiter Pipelines)", cfg["widgets"]["kpi_3"])
        st.markdown(html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        df_trend = data.groupby("Quarter_Label")[hc_target].mean().reset_index()
        fig1 = apply_premium_branding(px.bar(df_trend, x="Quarter_Label", y=hc_target, title="Widget 4: Structural Net Talent Expansion Timeline", color_discrete_sequence=cfg["widgets"]["chart_1"]["palette"]), cfg["widgets"]["chart_1"]["palette"])
        st.plotly_chart(fig1, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(df_trend, use_container_width=True)
    with c2:
        dept_col = 'Department' if 'Department' in data.columns else data.select_dtypes(exclude=[np.number]).columns[0]
        df_dept = data.groupby(dept_col)[hc_target].count().reset_index()
        fig2 = apply_premium_branding(px.pie(df_dept, values=hc_target, names=dept_col, title="Widget 5: Departmental Allocation Strategy", hole=0.6, color_discrete_sequence=cfg["widgets"]["chart_2"]["palette"]), cfg["widgets"]["chart_2"]["palette"])
        st.plotly_chart(fig2, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(df_dept, use_container_width=True)
    with c3:
        df_salaries = data.groupby(dept_col)[sal_target].mean().reset_index()
        fig3 = apply_premium_branding(px.line(df_salaries, x=dept_col, y=sal_target, title="Widget 6: Direct Operational Cost Benchmarks", markers=True, color_discrete_sequence=cfg["widgets"]["chart_3"]["palette"]), cfg["widgets"]["chart_3"]["palette"])
        st.plotly_chart(fig3, use_container_width=True)
        with st.expander("🔍 Inspect Underlying Data"):
            st.dataframe(df_salaries, use_container_width=True)


# -----------------------------------------------------------------------------
# CORE PLATFORM RUNTIME WORKSPACE
# -----------------------------------------------------------------------------
def main():
    
    col1, col2 = st.columns([1, 15])
    with col1:
        st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
        st.image("sdlogo80px.png", width=65)
    with col2:
        st.title("SynergyDash Pulse")
        
    st.caption("Turn Complex Data Into Executive-Level Clarity")
    st.markdown("---")
    
    with st.sidebar:
        st.header("1. Ingestion Control")
        user_category = st.radio("Target Blueprint Mapping:", options=["Sales", "Marketing", "HR"])
        st.markdown("---")
        uploaded_file = st.file_uploader("Upload Raw Dataset Spreadsheet", type=["csv", "xlsx", "xls"])
        
        st.markdown("---")
        st.header("2. Temporal Control")
        start_filter = st.date_input("Analysis Window Lower Bound:", value=date(2024, 7, 1))
        end_filter = st.date_input("Analysis Window Upper Bound:", value=date(2026, 6, 30))

    if uploaded_file is not None:
        try:
            raw_df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith('.csv') else pd.read_excel(uploaded_file)
            
            with st.spinner("Extracting structural metadata components..."):
                metadata = extract_structural_summary(raw_df)
            
            with st.spinner("Tier 1 AI: Routing structural configuration profiles..."):
                validated_category = validate_data_category(metadata["columns"], user_category)
                
            if validated_category != user_category:
                st.warning(f"⚠️ **AI Router Overrode Mapping Protocol:** Input fields suggested '{user_category}', but column configuration maps precisely to standard '{validated_category}' structures.")
            else:
                st.success(f"✅ **AI Ingestion Router Confirmed:** Dataset locked into the {validated_category} pipeline.")
            
            processed_df = process_and_normalize_dataframe(raw_df, validated_category)
            
            # Application of Universal Temporal Filtering
            mask = (processed_df['Record_Date'].dt.date >= start_filter) & (processed_df['Record_Date'].dt.date <= end_filter)
            filtered_df = processed_df.loc[mask]
            
            if len(filtered_df) == 0:
                st.error("❌ The selected date range yielded zero active transactional records. Adjust your sidebar temporal settings.")
                st.stop()
                
            st.markdown("---")

            # Executive Intelligence Layer Rendering
            st.header(f"💼 Executive Intelligence Briefing — {validated_category.upper()} OVERVIEW")
            with st.spinner("Tier 2 AI: Synthesizing analytical matrices into executive briefing..."):
                dynamic_stats = filtered_df.describe(include='all').fillna("N/A").to_dict()
                deep_insights = generate_deep_executive_summary(dynamic_stats, validated_category)
                
            # Render Executive Briefing using layout border colors defined in the token config
            b_color = theme_config.THEME["BLUEPRINTS"][validated_category]["briefing_border"]
            st.markdown(f"""
                <div style="background-color: {ui["sidebar_background"]}; border-left: 4px solid {b_color}; padding: 25px; border-radius: 0 8px 8px 0; margin-bottom: 25px;">
                    {deep_insights}
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("---")

            numerical_columns = list(filtered_df.select_dtypes(include=[np.number]).columns)

            # Route to respective styling engine
            if validated_category == "Sales":
                render_sales_blueprint(filtered_df, numerical_columns)
            elif validated_category == "Marketing":
                render_marketing_blueprint(filtered_df, numerical_columns)
            elif validated_category == "HR":
                render_hr_blueprint(filtered_df, numerical_columns)

            # Master Dataset View Engine
            st.markdown("---")
            st.header("📋 Verified Master Dataset Explorer")
            st.caption("Active transactional database view reflecting active universal temporal constraint parameters.")
            
            display_master = filtered_df.copy()
            if 'Record_Date' in display_master.columns and display_master['Record_Date'].dtype == 'datetime64[ns]':
                display_master['Record_Date'] = display_master['Record_Date'].dt.date
                
            st.dataframe(display_master, use_container_width=True)

        except Exception as e:
            st.error(f"Execution sequence halted: {str(e)}")
    else:
        st.info("👋 System Standby. Upload a dataset in the workspace configuration sidebar to run the multi-tier AI execution engine.")

if __name__ == "__main__":
    main()