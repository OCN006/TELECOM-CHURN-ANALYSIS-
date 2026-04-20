import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title='Telecom Churn Dashboard', layout='wide')

@st.cache_data
def load_data():
    return pd.read_csv('data/raw.csv')

df = load_data()

# Sidebar navigation
st.sidebar.title('📂 Navigation')
page = st.sidebar.radio('Go to', ['Overview','Customer Analysis','Revenue Analysis','Retention Insights'])

st.sidebar.markdown('---')
st.sidebar.subheader('🔍 Filters')
gender = st.sidebar.multiselect('Gender', df['gender'].unique())
contract = st.sidebar.multiselect('Contract', df['Contract'].unique())
service = st.sidebar.multiselect('Internet Service', df['InternetService'].unique())

f = df.copy()
if gender:
    f = f[f['gender'].isin(gender)]
if contract:
    f = f[f['Contract'].isin(contract)]
if service:
    f = f[f['InternetService'].isin(service)]

customers=len(f)
churned=(f['Churn']=='Yes').sum()
rate=round(churned/customers*100,2) if customers else 0
avg=round(f['MonthlyCharges'].mean(),2) if customers else 0

# shared style
st.markdown('''
<style>
.block-container {padding-top: 1rem;}
[data-testid="stMetric"] {background:#ffffff;padding:14px;border-radius:14px;border:1px solid #d9e2f2;box-shadow:0 2px 8px rgba(0,0,0,0.05);}
[data-testid="stMetricValue"] {color:#0f172a;font-weight:700;}
[data-testid="stMetricLabel"] {color:#334155;}
h1,h2,h3 {letter-spacing:0.2px;}
.small-note {font-size:14px;color:#475569;}
</style>
''', unsafe_allow_html=True)

if page=='Overview':
    st.title('📊 Telecom Customer Churn Dashboard')
    c1,c2,c3,c4=st.columns(4)
    c1.metric('Customers', customers)
    c2.metric('Churned', churned)
    c3.metric('Churn Rate %', rate)
    c4.metric('Avg Monthly ₹', avg)
    a,b=st.columns(2)
    with a:
        st.plotly_chart(px.histogram(f,x='Churn',color='Churn',title='Churn Distribution'), use_container_width=True)
        st.caption('Explanation: This chart compares retained vs churned customers. A larger Yes bar means more customers are leaving in the selected segment.')
    with b:
        st.plotly_chart(px.histogram(f,x='Contract',color='Churn',barmode='group',title='Contract vs Churn'), use_container_width=True)
        st.caption('Explanation: This chart compares churn across contract types. Month-to-month users usually churn more, while long-term contracts improve retention.')

elif page=='Customer Analysis':
    st.title('👥 Customer Analysis')
    a,b=st.columns(2)
    with a:
        st.plotly_chart(px.histogram(f,x='gender',color='Churn',barmode='group',title='Gender vs Churn'), use_container_width=True)
    with b:
        st.plotly_chart(px.box(f,x='Churn',y='tenure',color='Churn',title='Tenure vs Churn'), use_container_width=True)
    st.info('Explanation: Lower tenure means newer customers. If they churn more, the business should improve onboarding, first-month support, and early engagement.')

elif page=='Revenue Analysis':
    st.title('💰 Revenue Analysis')
    a,b=st.columns(2)
    with a:
        st.plotly_chart(px.box(f,x='Churn',y='MonthlyCharges',color='Churn',title='Monthly Charges vs Churn'), use_container_width=True)
    with b:
        temp=f.copy(); temp['TotalCharges']=pd.to_numeric(temp['TotalCharges'],errors='coerce')
        st.plotly_chart(px.box(temp,x='Churn',y='TotalCharges',color='Churn',title='Total Charges vs Churn'), use_container_width=True)
    st.warning('Explanation: If churned customers pay higher monthly charges, customers may feel the service is not worth the cost. Review pricing and bundled offers.')

else:
    st.title('🛡️ Retention Insights')
    if rate>40:
        st.error('High churn segment detected.')
    elif rate>25:
        st.warning('Moderate churn segment.')
    else:
        st.success('Low churn segment.')
    st.markdown('### Why these actions?\nThese recommendations are based on churn patterns in the selected segment.\n\n- Promote long-term contracts to reduce switching\n- Improve support quality to reduce dissatisfaction\n- Reward loyal customers to increase retention\n- Reach high-risk segments proactively before they leave')

st.sidebar.markdown('---')
if st.sidebar.checkbox('Show Data Table'):
    st.dataframe(f, use_container_width=True)
