import streamlit as st
import pandas as pd
import joblib
import os

# --- Page Configuration ---
st.set_page_config(
    page_title="House Price Prediction",
    page_icon="🏠",
    layout="wide"
)


# ── KagglePro: Competition Banner
st.html(
    """<div style="background:linear-gradient(90deg,#0f3460,#16213e);border-left:4px solid #4fc3f7;color:#e0e0e0;padding:0.4rem 1rem;border-radius:4px;margin-bottom:0.6rem;font-size:0.85rem;">
    🏆 <a href="https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques" target="_blank" style="color:#4fc3f7;text-decoration:none;">House Prices - Advanced Regression Techniques</a>
    &nbsp;|&nbsp; 📊 Regression
    &nbsp;|&nbsp; Metric: <b>RMSLE</b>
    </div>"""
)

# --- Flexible Path Handling ---
def get_model_path(filename):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    potential_paths = [
        os.path.join(script_dir, "..", "models", filename),
        os.path.join(os.getcwd(), "models", filename),
        os.path.join(script_dir, "models", filename),
        os.path.join(script_dir, filename)
    ]
    for path in potential_paths:
        if os.path.exists(path):
            return path
    return os.path.join("models", filename)

# --- Load Model ---
@st.cache_resource
def load_model():
    model_path = get_model_path("model.joblib")
    if not os.path.exists(model_path):
        st.error(f"❌ Model file not found at: {model_path}")
        return None
    try:
        model = joblib.load(model_path)
        return model
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None

# --- Main Application ---
def main():
    st.title("🏠 House Price Prediction App")
    # ── KagglePro: About Expander
    with st.expander("ℹ️ About this Competition"):
        st.markdown(
            """
            **Competition:** [House Prices - Advanced Regression Techniques](https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques)  \n
            **Type:** Regression &nbsp;|&nbsp; **Metric:** RMSLE  \n

            Konut fiyatlarını; alan, kalite ve konum gibi 79 değişken kullanarak tahmin ediyoruz.

            > *Submission bu uygulama üzerinden değil; `outputs/` klasöründeki CSV dosyasıyla yapılmaktadır.*
            """
        )

    st.markdown("Enter house details below. (Unlisted features will use average/default values)")

    model = load_model()
    if model is None: return

    with st.form("prediction_form"):
        st.subheader("Key House Features")
        
        c1, c2, c3 = st.columns(3)
        
        with c1:
            overall_qual = st.slider("Overall Quality (1-10)", 1, 10, 5)
            gr_liv_area = st.number_input("GrLivArea (Above Grade Living Area)", 500, 5000, 1500)
            garage_cars = st.selectbox("Garage Cars", [0, 1, 2, 3, 4], index=2)
            
        with c2:
            year_built = st.number_input("Year Built", 1800, 2025, 2000)
            total_bsmt_sf = st.number_input("Total Basement SF", 0, 3000, 1000)
            full_bath = st.selectbox("Full Bathrooms", [1, 2, 3, 4], index=1)

        with c3:
            first_flr_sf = st.number_input("1st Floor SF", 500, 4000, 1200)
            garage_area = st.number_input("Garage Area", 0, 1500, 500)
            tot_rms = st.number_input("Total Rooms", 2, 15, 6)

        submit_btn = st.form_submit_button("Predict Price")

    if submit_btn:
        # 1. Kullanıcıdan alınan veriler
        user_data = {
            'OverallQual': overall_qual,
            'GrLivArea': gr_liv_area,
            'GarageCars': garage_cars,
            'GarageArea': garage_area,
            'TotalBsmtSF': total_bsmt_sf,
            '1stFlrSF': first_flr_sf,
            'FullBath': full_bath,
            'TotRmsAbvGrd': tot_rms,
            'YearBuilt': year_built,
            'YearRemodAdd': year_built  # Default to built year if not asked
        }

        # 2. Eksik sütunlar için varsayılan (Default) değerler sözlüğü
        # Hata mesajındaki eksik kolon listesine göre doldurulmuştur.
        defaults = {
            # Categorical Defaults (Mode/Most Common)
            'MSZoning': 'RL', 'Street': 'Pave', 'Alley': 'None', 'LotShape': 'Reg',
            'LandContour': 'Lvl', 'Utilities': 'AllPub', 'LotConfig': 'Inside',
            'LandSlope': 'Gtl', 'Neighborhood': 'NAmes', 'Condition1': 'Norm',
            'Condition2': 'Norm', 'BldgType': '1Fam', 'HouseStyle': '1Story',
            'RoofStyle': 'Gable', 'RoofMatl': 'CompShg', 'Exterior1st': 'VinylSd',
            'Exterior2nd': 'VinylSd', 'MasVnrType': 'None', 'ExterQual': 'TA',
            'ExterCond': 'TA', 'Foundation': 'PConc', 'BsmtQual': 'TA',
            'BsmtCond': 'TA', 'BsmtExposure': 'No', 'BsmtFinType1': 'Unf',
            'BsmtFinType2': 'Unf', 'Heating': 'GasA', 'HeatingQC': 'Ex',
            'CentralAir': 'Y', 'Electrical': 'SBrkr', 'KitchenQual': 'TA',
            'Functional': 'Typ', 'FireplaceQu': 'Gd', 'GarageType': 'Attchd',
            'GarageFinish': 'Unf', 'GarageQual': 'TA', 'GarageCond': 'TA',
            'PavedDrive': 'Y', 'PoolQC': 'None', 'Fence': 'None',
            'MiscFeature': 'None', 'SaleType': 'WD', 'SaleCondition': 'Normal',
            
            # Numerical Defaults (Mean/Zero)
            'MSSubClass': 20, 'LotFrontage': 60.0, 'LotArea': 10000,
            'OverallCond': 5, 'MasVnrArea': 0.0, 'BsmtFinSF1': 0.0,
            'BsmtFinSF2': 0.0, 'BsmtUnfSF': 0.0, '2ndFlrSF': 0.0,
            'LowQualFinSF': 0.0, 'BsmtFullBath': 0.0, 'BsmtHalfBath': 0.0,
            'HalfBath': 0.0, 'BedroomAbvGr': 3, 'KitchenAbvGr': 1,
            'Fireplaces': 1, 'GarageYrBlt': 2000.0, 'WoodDeckSF': 0.0,
            'OpenPorchSF': 0.0, 'EnclosedPorch': 0.0, '3SsnPorch': 0.0,
            'ScreenPorch': 0.0, 'PoolArea': 0.0, 'MiscVal': 0.0,
            'MoSold': 6, 'YrSold': 2008
        }

        # 3. Verileri Birleştir
        full_data = {**defaults, **user_data}
        
        # 4. Feature Engineering (Eğer eğitimde yapıldıysa burada da yapılmalı)
        # Hata mesajında 'TotalSF' eksik dediği için bu feature'ı burada hesaplıyoruz.
        # Genellikle: TotalBsmtSF + 1stFlrSF + 2ndFlrSF
        full_data['TotalSF'] = full_data['TotalBsmtSF'] + full_data['1stFlrSF'] + full_data['2ndFlrSF']

        # DataFrame oluştur
        input_df = pd.DataFrame([full_data])

        try:
            prediction = model.predict(input_df)[0]
            st.success(f"💰 Estimated Price: ${prediction:,.2f}")
        except Exception as e:
            st.error(f"Prediction Failed: {e}")
            st.write("Debug - Missing Cols:", set(defaults.keys()) - set(input_df.columns))

if __name__ == "__main__":
    main()

# ── KagglePro: Footer
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:gray;font-size:0.75rem;padding:0.3rem;'>"
    "📁 <code>01_HousePrices_REG</code> &nbsp;|&nbsp; "
    "<a href='https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques' target='_blank' style='color:#4fc3f7;'>"
    "Kaggle Competition</a> &nbsp;|&nbsp; "
    "Metric: RMSLE"
    "</div>",
    unsafe_allow_html=True,
)
