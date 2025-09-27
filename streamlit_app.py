import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, date
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Import our custom modules
from src.analysis.data_enrichment import get_enriched_admissions
from src.data_extraction.extract import extract_admissions
from src.data_processing.feature_engineering import extract_features
from config.connect_sqlite import execute_sqlite_query

# Page configuration
st.set_page_config(
    page_title=" Hospital Readmission Analysis",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #1f77b4;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# Main title
st.markdown('<h1 class="main-header"> Hospital Readmission Analysis Dashboard</h1>', unsafe_allow_html=True)

# Sidebar
st.sidebar.title(" Dashboard Controls")

# Load data with caching
@st.cache_data
def load_data():
    """Load and cache the enriched admissions data."""
    try:
        df = get_enriched_admissions()
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

@st.cache_data
def load_features():
    """Load and cache the features data."""
    try:
        df = extract_features()
        return df
    except Exception as e:
        st.error(f"Error loading features: {e}")
        return pd.DataFrame()

# Load data
df = load_data()
features_df = load_features()

if df.empty:
    st.error(" No data available. Please check your database connection.")
    st.stop()

# Sidebar filters
st.sidebar.header(" Filters")

# Date range filter
if 'admission_date' in df.columns:
    df['admission_date'] = pd.to_datetime(df['admission_date'])
    min_date = df['admission_date'].min().date()
    max_date = df['admission_date'].max().date()
    
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        df = df[(df['admission_date'].dt.date >= start_date) & 
                (df['admission_date'].dt.date <= end_date)]

# Gender filter
if 'gender' in df.columns:
    gender_options = ['All'] + list(df['gender'].unique())
    selected_gender = st.sidebar.selectbox("Gender", gender_options)
    if selected_gender != 'All':
        df = df[df['gender'] == selected_gender]

# Specialty filter
if 'specialty' in df.columns:
    specialty_options = ['All'] + list(df['specialty'].dropna().unique())
    selected_specialty = st.sidebar.selectbox("Medical Specialty", specialty_options)
    if selected_specialty != 'All':
        df = df[df['specialty'] == selected_specialty]

# Readmission status filter
if 'readmitted' in df.columns:
    readmission_options = ['All', 'Readmitted', 'Not Readmitted']
    selected_readmission = st.sidebar.selectbox("Readmission Status", readmission_options)
    if selected_readmission == 'Readmitted':
        df = df[df['readmitted'] == 1]
    elif selected_readmission == 'Not Readmitted':
        df = df[df['readmitted'] == 0]

# Main dashboard content
st.header(" Key Metrics")

# Calculate key metrics
total_admissions = len(df)
total_patients = df['patient_id'].nunique()
readmission_rate = (df['readmitted'].sum() / len(df) * 100) if len(df) > 0 else 0
avg_length_of_stay = df['length_of_stay'].mean() if len(df) > 0 else 0

# Display metrics in columns
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Total Admissions",
        value=total_admissions,
        delta=None
    )

with col2:
    st.metric(
        label="Unique Patients",
        value=total_patients,
        delta=None
    )

with col3:
    st.metric(
        label="Readmission Rate",
        value=f"{readmission_rate:.1f}%",
        delta=None
    )

with col4:
    st.metric(
        label="Avg Length of Stay",
        value=f"{avg_length_of_stay:.1f} days",
        delta=None
    )

# Charts section
st.header(" Visualizations")

# Create tabs for different chart types
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    " Temporal Analysis", 
    " Demographics", 
    " Clinical Factors", 
    " Data Explorer", 
    " Insights"
])

with tab1:
    st.subheader("Admissions Over Time")
    
    if 'admission_date' in df.columns and len(df) > 0:
        # Monthly admissions
        df['month'] = df['admission_date'].dt.to_period('M')
        monthly_admissions = df.groupby('month').size().reset_index(name='count')
        monthly_admissions['month_str'] = monthly_admissions['month'].astype(str)
        
        fig = px.line(monthly_admissions, x='month_str', y='count')
        fig.update_layout(
            title="Monthly Admissions Trend",
            xaxis_title="Month",
            yaxis_title="Number of Admissions",
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
        
        # Readmission rate by month
        monthly_readmission = df.groupby('month').agg({
            'readmitted': ['sum', 'count']
        }).reset_index()
        monthly_readmission.columns = ['month', 'readmitted_count', 'total_count']
        monthly_readmission['readmission_rate'] = (
            monthly_readmission['readmitted_count'] / monthly_readmission['total_count'] * 100
        )
        monthly_readmission['month_str'] = monthly_readmission['month'].astype(str)
        
        fig2 = px.bar(monthly_readmission, x='month_str', y='readmission_rate')
        fig2.update_layout(
            title="Readmission Rate by Month",
            xaxis_title="Month",
            yaxis_title="Readmission Rate (%)",
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig2, use_container_width=True, config={'displayModeBar': False})

with tab2:
    st.subheader("Demographic Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Age distribution
        if 'age' in df.columns and len(df) > 0:
            fig = px.histogram(df, x='age', nbins=10)
            fig.update_layout(
                title="Age Distribution",
                xaxis_title="Age (years)",
                yaxis_title="Number of Patients"
            )
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    
    with col2:
        # Gender distribution
        if 'gender' in df.columns and len(df) > 0:
            gender_counts = df['gender'].value_counts()
            fig = px.bar(x=gender_counts.index, y=gender_counts.values)
            fig.update_layout(
                title="Gender Distribution",
                xaxis_title="Gender",
                yaxis_title="Number of Patients"
            )
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    
    # Readmission rate by age group
    if 'age' in df.columns and 'readmitted' in df.columns and len(df) > 0:
        df['age_group'] = pd.cut(df['age'], bins=[0, 30, 50, 70, 100], labels=['<30', '30-50', '50-70', '70+'])
        age_readmission = df.groupby('age_group', observed=True)['readmitted'].agg(['sum', 'count']).reset_index()
        age_readmission['readmission_rate'] = age_readmission['sum'] / age_readmission['count'] * 100
        
        fig = px.bar(age_readmission, x='age_group', y='readmission_rate')
        fig.update_layout(
            title="Readmission Rate by Age Group",
            xaxis_title="Age Group",
            yaxis_title="Readmission Rate (%)"
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

with tab3:
    st.subheader("Clinical Factors Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Length of stay vs readmission
        if 'length_of_stay' in df.columns and 'readmitted' in df.columns and len(df) > 0:
            fig = px.box(df, x='readmitted', y='length_of_stay')
            fig.update_layout(
                title="Length of Stay vs Readmission Status",
                xaxis_title="Readmitted",
                yaxis_title="Length of Stay (days)"
            )
            fig.update_xaxes(tickvals=[0, 1], ticktext=['Not Readmitted', 'Readmitted'])
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    
    with col2:
        # Specialty analysis
        if 'specialty' in df.columns and len(df) > 0:
            specialty_counts = df['specialty'].value_counts().head(10)
            fig = px.bar(x=specialty_counts.index, y=specialty_counts.values)
            fig.update_layout(
                title="Top 10 Medical Specialties",
                xaxis_title="Specialty",
                yaxis_title="Number of Admissions"
            )
            fig.update_xaxes(tickangle=-45)
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    
    # Readmission rate by specialty
    if 'specialty' in df.columns and 'readmitted' in df.columns and len(df) > 0:
        specialty_readmission = df.groupby('specialty')['readmitted'].agg(['sum', 'count']).reset_index()
        specialty_readmission['readmission_rate'] = specialty_readmission['sum'] / specialty_readmission['count'] * 100
        specialty_readmission = specialty_readmission[specialty_readmission['count'] >= 2]  # Filter specialties with at least 2 cases
        
        if len(specialty_readmission) > 0:
            fig = px.bar(specialty_readmission, x='specialty', y='readmission_rate')
            fig.update_layout(
                title="Readmission Rate by Medical Specialty",
                xaxis_title="Specialty",
                yaxis_title="Readmission Rate (%)"
            )
            fig.update_xaxes(tickangle=-45)
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

with tab4:
    st.subheader("Data Explorer")
    
    # Display raw data
    st.write("**Raw Data Preview:**")
    st.dataframe(df.head(100), use_container_width=True)
    
    # Download button
    csv = df.to_csv(index=False)
    st.download_button(
        label=" Download Data as CSV",
        data=csv,
        file_name=f"hospital_readmission_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
    
    # Summary statistics
    st.write("**Summary Statistics:**")
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        st.dataframe(df[numeric_cols].describe(), use_container_width=True)

with tab5:
    st.subheader(" Key Insights")
    
    insights = []
    
    if len(df) > 0:
        # Calculate insights
        readmission_rate = (df['readmitted'].sum() / len(df) * 100)
        avg_los = df['length_of_stay'].mean()
        
        insights.append(f" **Overall Readmission Rate**: {readmission_rate:.1f}% ({df['readmitted'].sum()} out of {len(df)} admissions)")
        insights.append(f" **Average Length of Stay**: {avg_los:.1f} days")
        
        if 'age' in df.columns:
            avg_age = df['age'].mean()
            insights.append(f" **Average Patient Age**: {avg_age:.1f} years")
        
        if 'gender' in df.columns:
            gender_dist = df['gender'].value_counts()
            dominant_gender = gender_dist.index[0]
            insights.append(f" **Most Common Gender**: {dominant_gender} ({gender_dist.iloc[0]} patients)")
        
        if 'specialty' in df.columns:
            specialty_dist = df['specialty'].value_counts()
            if len(specialty_dist) > 0:
                top_specialty = specialty_dist.index[0]
                insights.append(f" **Most Common Specialty**: {top_specialty} ({specialty_dist.iloc[0]} cases)")
        
        # Readmission insights
        if 'readmitted' in df.columns and df['readmitted'].sum() > 0:
            readmitted_df = df[df['readmitted'] == 1]
            if 'age' in readmitted_df.columns:
                avg_age_readmitted = readmitted_df['age'].mean()
                insights.append(f" **Average Age of Readmitted Patients**: {avg_age_readmitted:.1f} years")
            
            if 'length_of_stay' in readmitted_df.columns:
                avg_los_readmitted = readmitted_df['length_of_stay'].mean()
                insights.append(f" **Average LOS of Readmitted Patients**: {avg_los_readmitted:.1f} days")
    
    # Display insights
    for insight in insights:
        st.markdown(insight)
    
    # Recommendations
    st.subheader(" Recommendations")
    recommendations = [
        "- **Focus on High-Risk Demographics**: Monitor patients in higher age groups more closely",
        "- **Length of Stay Management**: Consider discharge planning for patients with longer stays",
        "- **Specialty-Specific Protocols**: Develop readmission prevention protocols for high-risk specialties",
        "- **Continuous Monitoring**: Implement regular readmission rate tracking and reporting",
        "- **Care Coordination**: Enhance post-discharge follow-up for at-risk patients"
    ]
    
    for rec in recommendations:
        st.markdown(rec)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        <p> Hospital Readmission Analysis Dashboard | Built with Streamlit</p>
        <p>Data Source: SQLite Database | Last Updated: {}</p>
    </div>
    """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    unsafe_allow_html=True
)
