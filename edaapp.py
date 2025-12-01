import warnings
warnings.filterwarnings("ignore")  # ignore warnings globally

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------------------------------------------------------------
# STREAMLIT PAGE CONFIG
# ---------------------------------------------------------------------
st.set_page_config(page_title="EDA App", layout="wide")

# ---------------------------------------------------------------------
# SINGLE DATASET STORAGE
# ---------------------------------------------------------------------
if "df" not in st.session_state:
    st.session_state.df = None
    st.session_state.filename = ""

# ---------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------------------
with st.sidebar:
    st.title("EDA App")
    page = st.radio("Navigation", ["Upload", "Preview", "EDA Stats", "Visualize", "Query"])

# ---------------------------------------------------------------------
# UPLOAD PAGE
# ---------------------------------------------------------------------
if page == "Upload":
    st.title("Upload Dataset")
    uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])

    if uploaded_file:
        try:
            if uploaded_file.name.endswith(".csv"):
                st.session_state.df = pd.read_csv(uploaded_file)
            else:
                st.session_state.df = pd.read_excel(uploaded_file)

            st.session_state.filename = uploaded_file.name
            st.success(f"Upload successful: {uploaded_file.name}")
            st.dataframe(st.session_state.df.head())

        except Exception as e:
            st.error(f"Error reading file: {e}")

# ---------------------------------------------------------------------
# PREVIEW PAGE
# ---------------------------------------------------------------------
elif page == "Preview":
    st.title("Dataset Preview")
    if st.session_state.df is None:
        st.warning("Upload a dataset first.")
    else:
        st.write("Shape:", st.session_state.df.shape)
        st.dataframe(st.session_state.df.head(100))

# ---------------------------------------------------------------------
# EDA STATS PAGE
# ---------------------------------------------------------------------
elif page == "EDA Stats":
    st.title("EDA Statistics")
    if st.session_state.df is None:
        st.warning("Upload a dataset first.")
    else:
        df = st.session_state.df

        st.subheader("Info")
        st.write({
            "shape": df.shape,
            "columns": list(df.columns),
            "dtypes": df.dtypes.astype(str).to_dict(),
        })

        st.subheader("Describe (Numeric)")
        try:
            st.write(df.describe())
        except:
            st.write("No numeric columns.")

        st.subheader("Missing Values")
        st.write(df.isna().sum())

        st.subheader("Duplicate Rows")
        st.write(int(df.duplicated().sum()))

# ---------------------------------------------------------------------
# VISUALIZE PAGE
# ---------------------------------------------------------------------
elif page == "Visualize":
    st.title("Visualizations")
    if st.session_state.df is None:
        st.warning("Upload a dataset first.")
    else:
        df = st.session_state.df

        graph_type = st.selectbox("Choose Graph Type", 
            ["Histogram", "Scatter", "Boxplot", "Correlation", "Bar", "Pie"]
        )

        columns = st.multiselect("Select Columns", df.columns)

        if st.button("Generate Graph"):
            try:
                fig, ax = plt.subplots(figsize=(10, 5))

                if graph_type == "Histogram":
                    for col in columns:
                        df[col].dropna().hist(alpha=0.6, bins=30)
                    plt.legend(columns)

                elif graph_type == "Scatter":
                    if len(columns) < 2:
                        st.error("Select 2 columns")
                        st.stop()
                    plt.scatter(df[columns[0]], df[columns[1]], alpha=0.6)
                    plt.xlabel(columns[0])
                    plt.ylabel(columns[1])

                elif graph_type == "Boxplot":
                    df[columns].boxplot()

                elif graph_type == "Correlation":
                    corr = df.select_dtypes(include=[np.number]).corr()
                    sns.heatmap(corr, annot=True, cmap="coolwarm", center=0)

                elif graph_type == "Bar":
                    col = columns[0]
                    df[col].value_counts().head(20).plot(kind="bar")

                elif graph_type == "Pie":
                    col = columns[0]
                    df[col].value_counts().head(10).plot(kind="pie", autopct="%1.1f%%")

                st.pyplot(fig)

            except Exception as e:
                st.error(f"Error generating graph: {e}")

# ---------------------------------------------------------------------
# QUERY PAGE
# ---------------------------------------------------------------------
elif page == "Query":
    st.title("Query Dataset")
    if st.session_state.df is None:
        st.warning("Upload a dataset first.")
    else:
        df = st.session_state.df

        query_type = st.selectbox("Query Type", ["Top N", "Filter Condition", "Value Counts"])

        if query_type == "Top N":
            column = st.selectbox("Column", df.columns)
            n = st.number_input("N", min_value=1, value=5)
            ascending = st.checkbox("Ascending")

            if st.button("Run Query"):
                st.dataframe(df.sort_values(column, ascending=ascending).head(n))

        elif query_type == "Filter Condition":
            column = st.selectbox("Column", df.columns)
            operator = st.selectbox("Operator", [">", "<", ">=", "<=", "==", "!="])
            value = st.text_input("Value")

            if st.button("Run Query"):
                try:
                    expr = f"`{column}` {operator} {value}"
                    result = df.query(expr)
                    st.dataframe(result)
                except Exception as e:
                    st.error(f"Query error: {e}")

        elif query_type == "Value Counts":
            column = st.selectbox("Column", df.columns)
            n = st.number_input("Top N", min_value=1, value=10)

            if st.button("Run Query"):
                vc = df[column].value_counts().head(n)
                st.write(vc)

