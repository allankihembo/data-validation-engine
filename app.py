import streamlit as st
import pandas as pd
from datetime import datetime
import re

st.set_page_config(page_title="gnuGrid Ingestion Sentry", layout="wide")

# Custom CSS for a professional "FinTech" look
st.markdown("""
    <style>
    .reportview-container { background: #f0f2f6; }
    .main { padding: 2rem; }
    </style>
    """, unsafe_allow_html=True)

st.title("🛡️ Data Validation Engine")
st.subheader("Automated Pre-Ingestion Quality Audit")

# 1. Sidebar for Configuration
st.sidebar.header("Audit Settings")
expected_columns = ['NIN', 'Customer_Name', 'Loan_Amount', 'Disbursement_Date', 'Repayment_Status']

# 2. File Uploader
uploaded_file = st.file_uploader("Upload Bank Batch File (CSV)", type="csv")

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    
    # --- STAGE 1: SCHEMA VALIDATION ---
    st.info("🔍 Running Schema Validation...")
    missing_cols = [col for col in expected_columns if col not in df.columns]
    
    if missing_cols:
        st.error(f"FATAL ERROR: Missing required columns: {missing_cols}")
    else:
        st.success("✅ Schema Match Confirmed.")
        
        # --- STAGE 2: DATA INTEGRITY AUDIT ---
        # Convert date column for checking
        df['Disbursement_Date'] = pd.to_datetime(df['Disbursement_Date'], errors='coerce')
        
        # Create empty DataFrames for errors
        invalid_nin = df[~df['NIN'].str.contains(r'^[CF|CM].{12}$', na=False)]
        neg_loans = df[df['Loan_Amount'] <= 0]
        future_loans = df[df['Disbursement_Date'] > datetime.now()]
        duplicates = df[df.duplicated(subset=['NIN'], keep=False)]

        # --- STAGE 3: DASHBOARD VISUALIZATION ---
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Records", len(df))
        col2.metric("NIN Errors", len(invalid_nin))
        col3.metric("Financial Flags", len(neg_loans))
        col4.metric("Date Errors", len(future_loans))

        # --- STAGE 4: DETAILED ERROR REPORT ---
        st.divider()
        tab1, tab2, tab3 = st.tabs(["Valid Records", "Error Logs", "Rejection Summary"])

        with tab1:
            # Show only clean data (not in any error set)
            error_indices = set(invalid_nin.index) | set(neg_loans.index) | set(future_loans.index) | set(duplicates.index)
            clean_df = df.drop(index=error_indices)
            st.write(f"Showing {len(clean_df)} valid records ready for MySQL ingestion.")
            st.dataframe(clean_df)

        with tab2:
            st.write("### Records Requiring Correction")
            if len(error_indices) > 0:
                # Combine all errors for a "Correction List"
                error_df = df.iloc[list(error_indices)].copy()
                # Add a column explaining the error
                error_df['Issue'] = ""
                error_df.loc[invalid_nin.index, 'Issue'] += "Invalid NIN Format; "
                error_df.loc[neg_loans.index, 'Issue'] += "Non-Positive Amount; "
                error_df.loc[future_loans.index, 'Issue'] += "Future Date; "
                error_df.loc[duplicates.index, 'Issue'] += "Duplicate Entry; "
                
                st.dataframe(error_df[['NIN', 'Customer_Name', 'Issue']])
            else:
                st.write("No errors found in this batch!")

        with tab3:
            st.write("### Ingestion Decision")
            if len(error_indices) > 0:
                rejection_rate = (len(error_indices) / len(df)) * 100
                st.warning(f"Batch Rejection Rate: {rejection_rate:.1f}%")
                if rejection_rate > 5:
                    st.error("❌ BATCH REJECTED: Error rate exceeds the 5% governance threshold.")
                else:
                    st.info("⚠️ BATCH HELD: Minor errors found. Please resolve manually or re-upload.")
            else:
                st.balloons()
                st.success("✅ BATCH APPROVED: Proceed to 'Commit to Database'.")
                if st.button("Push to MySQL Production"):
                    st.write("Connecting to gnuGrid Master DB...")
                    # Future Step: Add sqlalchemy logic here