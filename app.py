
import streamlit as st
import pickle
import pandas as pd
import os

st.set_page_config(page_title='Used Car Price Predictor', page_icon='🚗', layout='wide')

# Styling for a modern look
st.markdown(
    """
    <style>
    .app-header {text-align:center; padding: 10px 0}
    .big-title {font-size:32px; font-weight:700; margin-bottom:4px}
    .sub {color: #666; margin-top:0}
    .card {background: linear-gradient(90deg,#ffffffcc,#f7f7f9); padding:16px; border-radius:10px; box-shadow: 0 6px 18px rgba(0,0,0,0.06)}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="app-header"><div class="big-title">🚗 Used Car Price Predictor</div><div class="sub">Quick estimate using the trained model</div></div>', unsafe_allow_html=True)

# Additional styling to resemble a car-listings dashboard (cards, accents)
st.markdown(
    """
    <style>
    :root{--accent:#0b66c2;--muted:#6b7280}
    .search-row {display:flex; gap:8px; align-items:center; margin:14px 0}
    .search-input {padding:10px 12px; border-radius:8px; border:1px solid #e5e7eb; width:100%}
    .listing-card{display:flex; gap:12px; background: #fff; padding:12px; border-radius:8px; box-shadow:0 4px 12px rgba(11,102,194,0.06); border:1px solid #eef2ff}
    .listing-img{width:140px; height:88px; background:#f3f4f6; border-radius:6px; display:flex; align-items:center; justify-content:center; color:#9ca3af}
    .listing-title{font-weight:700; color:var(--accent); margin-bottom:4px}
    .listing-sub{color:var(--muted); font-size:13px}
    .metrics-card{background:linear-gradient(90deg,#ffffff,#fbfdff); padding:12px; border-radius:8px; border:1px solid #eef2ff}
    .filters-row {display:flex; gap:8px}
    .small-pill{background:#eef2ff; color:var(--accent); padding:6px 8px; border-radius:6px; font-size:13px}
    </style>
    """,
    unsafe_allow_html=True,
)

# top search / quick filters
top_col1, top_col2 = st.columns([3,1])
with top_col1:
    # Provide a dropdown of known car models (from dataset if available, otherwise from saved model columns)
    data_df = globals().get('df', None)
    if data_df is not None and 'Car_Name' in data_df.columns:
        search_options = sorted(data_df['Car_Name'].dropna().unique().tolist())
    elif globals().get('car_name_options'):
        search_options = sorted(globals().get('car_name_options'))
    else:
        search_options = []

    # keep all search options from dataset / saved columns

    if search_options:
        q = st.selectbox('Search car model or keywords', options=[''] + search_options, index=0)
    else:
        # fallback to empty selectbox-like text input when no options available
        q = st.text_input('Search car model or keywords', value='')
with top_col2:
    sort_by = st.selectbox('Sort', ['Relevance', 'Price: High to Low', 'Price: Low to High', 'Newest'])
    fetch = st.button('Fetch')

# When Fetch is clicked, store the selected model in session state so charts/filters use it
if fetch:
    if q:
        st.session_state['search_selected_models'] = [q]
    else:
        st.session_state['search_selected_models'] = []

# Load model
model = None
model_path = 'car_price_model.pkl'
if os.path.exists(model_path):
    try:
        model = pickle.load(open(model_path, 'rb'))
    except Exception as e:
        st.sidebar.error(f'Failed to load model: {e}')
else:
    st.sidebar.warning(f'Model file `{model_path}` not found in app folder. UI will still be shown; loading model later if available.')

# show quick status in sidebar
if model is not None:
    st.sidebar.success('Model loaded')
else:
    st.sidebar.info('Model not loaded')

# Load saved columns (used to construct one-hot Car_Name columns)
cols_path = 'model_columns.pkl'
model_columns = None
if os.path.exists(cols_path):
    try:
        model_columns = pickle.load(open(cols_path, 'rb'))
    except Exception:
        model_columns = None

# Derive car name options from saved columns if present
car_name_options = None
if model_columns:
    car_cols = [c for c in model_columns if c.startswith('Car_Name_')]
    if car_cols:
        car_name_options = [c.replace('Car_Name_', '') for c in car_cols]

if car_name_options:
    car_name_options = [n for n in car_name_options]

# --- Dashboard data & interactive charts ---
# Cached loader for dataset so charts are responsive
@st.cache_data
def load_dataset(path: str):
    if not os.path.exists(path):
        return None
    df_ = pd.read_csv(path)
    df_ = df_.copy()
    # basic cleaning and types
    df_.dropna(inplace=True)
    if 'Year' in df_.columns:
        df_['Car_Age'] = 2025 - df_['Year']
        df_.drop('Year', axis=1, inplace=True)
    # ensure numeric types where expected
    for col in ['Selling_Price', 'Kms_Driven', 'Present_Price']:
        if col in df_.columns:
            df_[col] = pd.to_numeric(df_[col], errors='coerce')
    df_.dropna(subset=['Selling_Price'], inplace=True)
    return df_

csv_path = 'car data.csv'
df = load_dataset(csv_path)
if df is None:
    st.sidebar.info('No `car data.csv` found — dashboard charts are disabled')

# Dashboard filters
with st.sidebar.expander('Dashboard filters', expanded=True):
    show_charts = st.checkbox('Show dashboard charts', value=True)
    top_n = st.slider('Top N models (by avg price)', min_value=3, max_value=30, value=8)
    if df is not None:
        # derive dynamic ranges and choices
        min_price, max_price = int(df['Selling_Price'].min()), int(df['Selling_Price'].max())
        price_range = st.slider('Price range (Lakhs)', min_value=min_price, max_value=max_price, value=(min_price, max_price))
        min_km, max_km = int(df['Kms_Driven'].min()), int(df['Kms_Driven'].max())
        kms_range = st.slider('Kilometers driven', min_value=min_km, max_value=max_km, value=(min_km, min(max_km, min_km+100000)))
        age_min, age_max = int(df['Car_Age'].min()) if 'Car_Age' in df.columns else 0, int(df['Car_Age'].max()) if 'Car_Age' in df.columns else 20
        age_range = st.slider('Car age (years)', min_value=age_min, max_value=age_max, value=(age_min, min(age_min+10, age_max)))

        fuel_choices = sorted(df['Fuel_Type'].dropna().unique().tolist()) if 'Fuel_Type' in df.columns else []
        selected_fuel = st.multiselect('Fuel types', options=fuel_choices, default=fuel_choices)
        seller_choices = sorted(df['Seller_Type'].dropna().unique().tolist()) if 'Seller_Type' in df.columns else []
        selected_sellers = st.multiselect('Seller types', options=seller_choices, default=seller_choices)
        trans_choices = sorted(df['Transmission'].dropna().unique().tolist()) if 'Transmission' in df.columns else []
        selected_trans = st.multiselect('Transmission', options=trans_choices, default=trans_choices)

        # top models selector
        if 'Car_Name' in df.columns:
            top_models = df.groupby('Car_Name')['Selling_Price'].mean().sort_values(ascending=False).head(50).index.tolist()
            selected_models = st.multiselect('Car models (top)', options=top_models, default=top_models[:12])
        else:
            selected_models = []

    # If user used the top 'Fetch' search, prefer that selection for charts
    if 'search_selected_models' in st.session_state and st.session_state.get('search_selected_models'):
        selected_models = st.session_state.get('search_selected_models')
    else:
        price_range = None
        kms_range = None
        age_range = None
        selected_fuel = []
        selected_sellers = []
        selected_trans = []
        selected_models = []

if df is not None and show_charts:
    # Apply filters
    ddf = df.copy()
    # price filter
    if price_range is not None:
        ddf = ddf[(ddf['Selling_Price'] >= price_range[0]) & (ddf['Selling_Price'] <= price_range[1])]
    # kms filter
    if kms_range is not None:
        ddf = ddf[(ddf['Kms_Driven'] >= kms_range[0]) & (ddf['Kms_Driven'] <= kms_range[1])]
    # age filter
    if age_range is not None and 'Car_Age' in ddf.columns:
        ddf = ddf[(ddf['Car_Age'] >= age_range[0]) & (ddf['Car_Age'] <= age_range[1])]
    # categorical filters
    if selected_fuel:
        if 'Fuel_Type' in ddf.columns:
            ddf = ddf[ddf['Fuel_Type'].isin(selected_fuel)]
    if selected_sellers:
        if 'Seller_Type' in ddf.columns:
            ddf = ddf[ddf['Seller_Type'].isin(selected_sellers)]
    if selected_trans:
        if 'Transmission' in ddf.columns:
            ddf = ddf[ddf['Transmission'].isin(selected_trans)]
    if selected_models:
        if 'Car_Name' in ddf.columns:
            ddf = ddf[ddf['Car_Name'].isin(selected_models)]

    # Summary metrics
    avg_price = ddf['Selling_Price'].mean()
    median_price = ddf['Selling_Price'].median()
    total_listings = len(ddf)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric('Average Selling Price (Lakhs)', f"{avg_price:.2f}")
    with c2:
        st.metric('Median Selling Price (Lakhs)', f"{median_price:.2f}")
    with c3:
        st.metric('Listings', f"{total_listings}")

    # Build interactive Plotly charts (preferred)
    try:
        import plotly.express as px

        st.markdown('### Price distribution')
        fig_hist = px.histogram(ddf, x='Selling_Price', nbins=40, title='Selling Price Distribution', labels={'Selling_Price':'Selling Price (Lakhs)'})
        st.plotly_chart(fig_hist, use_container_width=True)

        st.markdown('### Price vs Kilometers Driven')
        color = 'Fuel_Type' if 'Fuel_Type' in ddf.columns else None
        fig_scatter = px.scatter(ddf, x='Kms_Driven', y='Selling_Price', color=color, hover_data=['Car_Name'] if 'Car_Name' in ddf.columns else None, title='Price vs Kms Driven', height=450)
        st.plotly_chart(fig_scatter, use_container_width=True)

        st.markdown(f'### Top {top_n} Models by Average Price')
        if 'Car_Name' in ddf.columns:
            grp = ddf.groupby('Car_Name')['Selling_Price'].mean().sort_values(ascending=False).head(top_n).reset_index()
            fig_bar = px.bar(grp, x='Car_Name', y='Selling_Price', title=f'Top {top_n} Models (Avg Price)', labels={'Selling_Price':'Avg Selling Price'})
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown('### Price by Model (box plots)')
        if 'Car_Name' in ddf.columns:
            # show box plots for selected models or top_n
            models_for_box = selected_models if selected_models else grp['Car_Name'].tolist()
            df_box = ddf[ddf['Car_Name'].isin(models_for_box)] if len(models_for_box) else ddf
            fig_box = px.box(df_box, x='Car_Name', y='Selling_Price', title='Price variation by Model')
            st.plotly_chart(fig_box, use_container_width=True)
    except Exception as e:
        st.info('Plotly not available or error creating charts — falling back to static charts')
        try:
            st.markdown('**Price distribution**')
            st.bar_chart(ddf['Selling_Price'].value_counts().sort_index())
        except Exception:
            st.info('Price distribution unavailable')

    # Sample listings removed — UI focuses on charts and prediction form


# Sidebar form for inputs (always render)
with st.sidebar.form('input_form'):
    st.subheader('Car details')
    if car_name_options:
        # Show only the known car names from training (no free-text 'Other')
        selected_car = st.selectbox('Car Name', car_name_options)
    else:
        # Fallback to text input when no saved car names are available
        selected_car = st.text_input('Car Name', 'Maruti Swift Dzire VDI')

    present_price = st.number_input('Present Price (Lakhs)', min_value=0.0, max_value=100.0, value=5.0, step=0.1)
    kms_driven = st.number_input('Kilometers Driven', min_value=0, max_value=500000, value=50000, step=1000)
    owner = st.selectbox('Number of Owners', [0, 1, 2, 3])
    car_age = st.number_input('Car Age (Years)', min_value=0, max_value=25, value=5, step=1)
    fuel_type = st.selectbox('Fuel Type', ['Petrol', 'Diesel', 'CNG'])
    seller_type = st.selectbox('Seller Type', ['Dealer', 'Individual'])
    transmission = st.selectbox('Transmission Type', ['Manual', 'Automatic'])
    submit = st.form_submit_button('Predict Price')

output = st.container()

def build_features_dict():
    d = {
        'Present_Price': present_price,
        'Kms_Driven': kms_driven,
        'Owner': owner,
        'Car_Age': car_age,
        'Fuel_Type_Diesel': 1 if fuel_type == 'Diesel' else 0,
        'Fuel_Type_Petrol': 1 if fuel_type == 'Petrol' else 0,
        'Seller_Type_Individual': 1 if seller_type == 'Individual' else 0,
        'Transmission_Manual': 1 if transmission == 'Manual' else 0,
    }
    # Car name dummy
    if selected_car and model_columns:
        col_name = f'Car_Name_{selected_car}'
        if col_name in model_columns:
            d[col_name] = 1
    return d

if submit:
    if model is None:
        st.error('Model not loaded; cannot predict. If you have just trained the model, re-run the app after ensuring `car_price_model.pkl` is in the app folder.')
    else:
        user_features = build_features_dict()

        # Determine feature order
        try:
            feature_list = list(model.feature_names_in_)
        except Exception:
            feature_list = model_columns if model_columns is not None else None

        if feature_list is None:
            feature_list = ['Present_Price', 'Kms_Driven', 'Owner', 'Car_Age',
                            'Fuel_Type_Diesel', 'Fuel_Type_Petrol',
                            'Seller_Type_Individual', 'Transmission_Manual']

        final = {c: user_features.get(c, 0) for c in feature_list}

        try:
            df_in = pd.DataFrame([final])
            pred = model.predict(df_in)[0]
            with output:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.metric('Predicted Selling Price (Lakhs)', f'{pred:.2f}')
                st.markdown('</div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f'Prediction error: {e}')
            with st.expander('Debug info'):
                st.write('Expected features (sample):')
                st.write(feature_list[:50])
                st.write('Prepared input (sample):')
                st.write({k: final.get(k) for k in list(final)[:50]})

