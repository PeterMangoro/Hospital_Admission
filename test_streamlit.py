#!/usr/bin/env python3
"""
Test script to verify Streamlit app components work correctly
"""

import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def test_imports():
    """Test that all required modules can be imported."""
    print("🧪 Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import pandas as pd
        print("✅ Pandas imported successfully")
    except ImportError as e:
        print(f"❌ Pandas import failed: {e}")
        return False
    
    try:
        import matplotlib.pyplot as plt
        print("✅ Matplotlib imported successfully")
    except ImportError as e:
        print(f"❌ Matplotlib import failed: {e}")
        return False
    
    try:
        import seaborn as sns
        print("✅ Seaborn imported successfully")
    except ImportError as e:
        print(f"❌ Seaborn import failed: {e}")
        return False
    
    try:
        import plotly.express as px
        print("✅ Plotly imported successfully")
    except ImportError as e:
        print(f"❌ Plotly import failed: {e}")
        return False
    
    return True

def test_data_loading():
    """Test that data can be loaded from SQLite."""
    print("\n🧪 Testing data loading...")
    
    try:
        from src.analysis.data_enrichment import get_enriched_admissions
        df = get_enriched_admissions()
        print(f"✅ Enriched data loaded: {len(df)} records")
        
        if len(df) > 0:
            print(f"   Columns: {list(df.columns)}")
            return True
        else:
            print("❌ No data loaded")
            return False
            
    except Exception as e:
        print(f"❌ Data loading failed: {e}")
        return False

def test_basic_analysis():
    """Test basic data analysis functions."""
    print("\n🧪 Testing basic analysis...")
    
    try:
        from src.analysis.data_enrichment import get_enriched_admissions
        df = get_enriched_admissions()
        
        if len(df) > 0:
            # Test basic calculations
            total_admissions = len(df)
            readmission_rate = (df['readmitted'].sum() / len(df) * 100) if 'readmitted' in df.columns else 0
            avg_los = df['length_of_stay'].mean() if 'length_of_stay' in df.columns else 0
            
            print(f"✅ Analysis calculations successful:")
            print(f"   Total admissions: {total_admissions}")
            print(f"   Readmission rate: {readmission_rate:.1f}%")
            print(f"   Average LOS: {avg_los:.1f} days")
            
            return True
        else:
            print("❌ No data for analysis")
            return False
            
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🏥 Hospital Readmission - Streamlit App Test")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test data loading
    data_ok = test_data_loading()
    
    # Test analysis
    analysis_ok = test_basic_analysis()
    
    # Summary
    print("\n📊 Test Summary:")
    print(f"   Imports: {'✅ PASS' if imports_ok else '❌ FAIL'}")
    print(f"   Data Loading: {'✅ PASS' if data_ok else '❌ FAIL'}")
    print(f"   Analysis: {'✅ PASS' if analysis_ok else '❌ FAIL'}")
    
    if imports_ok and data_ok and analysis_ok:
        print("\n🎉 All tests passed! Streamlit app should work correctly.")
        print("\n🚀 To run the Streamlit app:")
        print("   streamlit run streamlit_app.py")
        return True
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
