"""
Streamlit UI (thin layer)
Supports multi-bank, multi-PDF ingestion
Multi-user with per-user vector stores
"""

import streamlit as st
import pandas as pd
import tempfile
import datetime

from auth.auth import authenticate_user, create_user
from ingestion.pdf_loader import extract_text_pdf
from ingestion.ocr import extract_text_ocr
from parsing.transaction_parser import TransactionParser

from rag.embeddings import embed
from rag.vector_store import UserVectorStore
from rag.chat import finance_chat

from analytics.aggregations import (
    daily_spend,
    daily_spend_by_category,
    total_spend_by_category,
)

from visualization.charts import (
    daily_time_series,
    daily_time_series_by_category,
    spend_by_category,
    balance_over_time,
)

# -----------------------
# Page setup
# -----------------------
st.set_page_config(layout="wide")
st.title("AI Bank Spend Analyzer")

# -----------------------
# Session state init
# -----------------------
if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"

# -----------------------
# Authentication
# -----------------------
if st.session_state.user_id is None:
    st.subheader("Authentication")

    mode = st.radio(
        "Choose action",
        ["Login", "Sign Up"],
        index=0 if st.session_state.auth_mode == "login" else 1,
    )

    st.session_state.auth_mode = "login" if mode == "Login" else "signup"

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.session_state.auth_mode == "login":
        if st.button("Login"):
            user_id = authenticate_user(email, password)
            if user_id:
                st.session_state.user_id = user_id
                st.rerun()
            else:
                st.error("Invalid email or password")

    else:
        if st.button("Create Account"):
            user_id = create_user(email, password)
            if user_id:
                st.success("Account created successfully. You are now logged in.")
                st.session_state.user_id = user_id
                st.rerun()
            else:
                st.error("Email already exists")

    current_year = datetime.datetime.now().year
    st.markdown(
        f"""\n© {current_year}  AI Bank Spend Analyzer by Lorenzo""",
        unsafe_allow_html=True,
    )
    st.stop()


# -----------------------
# Logged-in user
# -----------------------
user_id = st.session_state.user_id
st.subheader(f"Welcome, User {user_id}")

# -----------------------
# Logout button
# -----------------------
col1, col2 = st.columns([8, 1])
with col2:
    if st.button("Logout"):
        st.session_state.user_id = None
        st.session_state.auth_mode = "login"
        st.rerun()

vector_store = UserVectorStore(user_id)

uploaded_files = st.file_uploader(
    "Upload one or more bank statement PDFs",
    type="pdf",
    accept_multiple_files=True,
)

if uploaded_files:
    all_transactions = []
    all_opening_balances = 0.00
    all_closing_balances = 0.00
    errors = []

    with st.spinner("Processing bank statements..."):
        for uploaded_file in uploaded_files:
            try:
                # Save PDF to temp file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded_file.read())
                    pdf_path = tmp.name

                # Extract text
                raw_text = extract_text_pdf(pdf_path)
                if not raw_text.strip():
                    raw_text = extract_text_ocr(pdf_path)

                # -----------------------
                # Store raw text in user's vector store
                # -----------------------
                embedding = embed([raw_text])[0].embedding
                vector_store.add(
                    embeddings=[embedding],
                    metadatas=[
                        {
                            "source_file": uploaded_file.name,
                            "text": raw_text,
                        }
                    ],
                )

                # -----------------------
                # Parse transactions
                # -----------------------
                parser = TransactionParser(raw_text)
                df = parser.parse()

                opening_balance = parser.opening_balance
                closing_balance = parser.closing_balance

                all_opening_balances += opening_balance
                all_closing_balances += closing_balance

                df["source_file"] = uploaded_file.name
                all_transactions.append(df)

            except Exception as e:
                errors.append(f"{uploaded_file.name}: {str(e)}")

    if errors:
        st.warning("Some files could not be processed:")
        for err in errors:
            st.write(f"- {err}")

    if not all_transactions:
        st.error("No valid transactions found.")
        st.stop()

    # -----------------------
    # Combine data
    # -----------------------
    combined_df = pd.concat(all_transactions, ignore_index=True)

    st.success(
        f"Processed {len(uploaded_files)} files "
        f"with {len(combined_df)} total transactions"
    )

    # -----------------------
    # Analytics
    # -----------------------
    daily_df = daily_spend(combined_df)
    daily_cat_df = daily_spend_by_category(combined_df)
    total_cat_df = total_spend_by_category(combined_df)

    col1, col2, col3 = st.columns(3)
    col1.metric("Starting Balance", f"£{all_opening_balances:,.2f}")
    col2.metric("Ending Balance", f"£{all_closing_balances:,.2f}")
    col3.metric("Net Change", f"£{all_closing_balances - all_opening_balances:,.2f}")

    # -----------------------
    # Visualizations
    # -----------------------
    st.subheader("📅 Daily Spending")
    st.plotly_chart(daily_time_series(daily_df), width="stretch")

    st.subheader("📊 Daily Spending by Category")
    st.plotly_chart(
        daily_time_series_by_category(daily_cat_df),
        width="stretch",
    )

    st.subheader("🏷️ Total Spend by Category")
    st.plotly_chart(spend_by_category(total_cat_df), width="stretch")

    st.subheader("💰 Account Balance Over Time")
    st.plotly_chart(balance_over_time(combined_df), width="stretch")

    # -----------------------
    # Chat (User-scoped RAG)
    # -----------------------
    st.subheader("💬 Chat with Your Finances")

    question = st.text_input("Ask a question about your spending")

    if question:
        answer = finance_chat(question, user_id)
        st.write(answer)

current_year = datetime.datetime.now().year
st.markdown(
    f"""\n© {current_year}  AI Bank Spend Analyzer by Lorenzo""",
    unsafe_allow_html=True,
)
