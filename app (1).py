import streamlit as st
import pandas as pd
import io

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Menu Allergen Tagger",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ Menu Allergen Tagger")
st.write(
    "A rule-based system for diet classification "
    "and potential allergen detection."
)

st.info(
    "Upload a restaurant menu CSV file to classify dishes "
    "and identify items requiring human review."
)

# ---------------- CLASSIFICATION FUNCTIONS ----------------

def classify_diet(text):

    text = str(text).lower()

    nonveg_words = [
        "chicken", "mutton", "fish", "prawn",
        "shrimp", "beef", "pork", "meat"
    ]

    egg_words = [
        "egg", "omelette", "omelet"
    ]

    veg_words = [
        "paneer", "vegetable", "aloo", "potato",
        "dal", "rice", "upma", "idli", "dosa",
        "chole", "rajma"
    ]

    if any(word in text for word in nonveg_words):
        return "non-veg"

    elif any(word in text for word in egg_words):
        return "egg"

    elif any(word in text for word in veg_words):
        return "veg"

    else:
        return "review"


def detect_allergens(text):

    text = str(text).lower()

    nuts_words = [
        "peanut", "almond", "cashew",
        "walnut", "pistachio", "hazelnut", "nuts"
    ]

    dairy_words = [
        "milk", "cheese", "butter",
        "cream", "paneer", "curd",
        "yogurt", "ghee"
    ]

    gluten_words = [
        "wheat", "maida", "bread",
        "noodles", "pasta", "barley",
        "semolina"
    ]

    return pd.Series({
        "nuts": "yes" if any(w in text for w in nuts_words) else "",
        "dairy": "yes" if any(w in text for w in dairy_words) else "",
        "gluten": "yes" if any(w in text for w in gluten_words) else ""
    })


# ---------------- CSV UPLOAD ----------------

uploaded_file = st.file_uploader(
    "Upload Menu CSV",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

        required_columns = [
            "id", "restaurant", "dish_name", "description"
        ]

        missing = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing:
            st.error(f"Missing columns: {missing}")
            st.stop()

        # ---------------- DATA CLEANING ----------------

        df["description"] = df["description"].fillna("")
        df["dish_name"] = df["dish_name"].fillna("")

        df["combined_text"] = (
            df["dish_name"].astype(str) + " " +
            df["description"].astype(str)
        ).str.lower()

        # ---------------- DIET CLASSIFICATION ----------------

        df["diet_prediction"] = df["combined_text"].apply(
            classify_diet
        )

        # ---------------- ALLERGEN DETECTION ----------------

        allergen_results = df["combined_text"].apply(
            detect_allergens
        )

        df[["nuts", "dairy", "gluten"]] = allergen_results

        # ---------------- HUMAN REVIEW ----------------

        def needs_human_review(row):

            if len(row["combined_text"].split()) < 4:
                return "yes"

            if row["diet_prediction"] == "review":
                return "yes"

            if (
                row["nuts"] == "" or
                row["dairy"] == "" or
                row["gluten"] == ""
            ):
                return "yes"

            return "no"

        df["needs_review"] = df.apply(
            needs_human_review,
            axis=1
        )

        # ---------------- DASHBOARD ----------------

        st.success("Menu processed successfully!")

        st.subheader("📊 Dashboard")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Dishes", len(df))

        col2.metric(
            "Vegetarian",
            (df["diet_prediction"] == "veg").sum()
        )

        col3.metric(
            "Non-Vegetarian",
            (df["diet_prediction"] == "non-veg").sum()
        )

        col4.metric(
            "Human Review",
            (df["needs_review"] == "yes").sum()
        )

        # ---------------- DIET RESULTS ----------------

        st.subheader("🥗 Diet Classification")

        st.bar_chart(
            df["diet_prediction"].value_counts()
        )

        # ---------------- ALLERGEN RESULTS ----------------

        st.subheader("⚠️ Allergen Detection")

        allergen_counts = pd.Series({
            "Nuts": (df["nuts"] == "yes").sum(),
            "Dairy": (df["dairy"] == "yes").sum(),
            "Gluten": (df["gluten"] == "yes").sum()
        })

        st.bar_chart(allergen_counts)

        st.caption(
            "Blank allergen values mean no keyword was detected. "
            "They do NOT confirm that the dish is allergen-free."
        )

        # ---------------- TAGS TABLE ----------------

        st.subheader("📋 Final Tagging Results")

        tags_df = df[
            [
                "id", "diet_prediction",
                "nuts", "dairy", "gluten", "needs_review"
            ]
        ].copy()

        tags_df.rename(
            columns={"diet_prediction": "diet"},
            inplace=True
        )

        st.dataframe(tags_df, use_container_width=True)

        # ---------------- HUMAN REVIEW TABLE ----------------

        st.subheader("👨‍💻 Human Review Required")

        review_df = df[
            df["needs_review"] == "yes"
        ][
            [
                "id", "restaurant", "dish_name",
                "description", "diet_prediction",
                "nuts", "dairy", "gluten"
            ]
        ].copy()

        st.write(
            f"Total dishes requiring review: {len(review_df)}"
        )

        st.dataframe(
            review_df,
            use_container_width=True
        )

        # ---------------- DOWNLOAD FILES ----------------

        st.subheader("📥 Download Results")

        tags_csv = tags_df.to_csv(index=False).encode("utf-8")

        review_csv = review_df.to_csv(index=False).encode("utf-8")

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                "Download tags.csv",
                data=tags_csv,
                file_name="tags.csv",
                mime="text/csv"
            )

        with col2:
            st.download_button(
                "Download review.csv",
                data=review_csv,
                file_name="review.csv",
                mime="text/csv"
            )

        st.success("Processing completed!")

    except Exception as e:
        st.error(f"Error processing CSV: {e}")

else:
    st.warning("Please upload your menu CSV file to start.")