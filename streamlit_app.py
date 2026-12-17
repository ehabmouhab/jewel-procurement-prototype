import io
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Jewel | Perishable Procurement Model", page_icon="💎", layout="wide")

NAVY = "#0B2D5C"
BLUE = "#1677B8"
GOLD = "#D9A521"
PALE = "#F2F7FC"

st.markdown(f"""
<style>
:root {{ --navy:{NAVY}; --blue:{BLUE}; --gold:{GOLD}; }}
.block-container {{padding-top:1.2rem; padding-bottom:2rem;}}
[data-testid="stSidebar"] {{background:linear-gradient(180deg,#09264e 0%,#123d70 100%);}}
[data-testid="stSidebar"] * {{color:white !important;}}
.hero {{background:linear-gradient(100deg,#09264e,#176da8); padding:1.0rem 1.35rem; border-radius:16px; color:white; margin-bottom:1rem;}}
.hero h1 {{font-size:1.65rem; margin:0; color:white;}}
.hero p {{margin:.3rem 0 0 0; color:#e7f1fb;}}
.section {{background:#fff; border:1px solid #d8e3ef; border-radius:14px; padding:1rem 1.1rem;}}
.kpi {{background:#fff; border:1px solid #d8e3ef; border-top:4px solid {GOLD}; border-radius:12px; padding:.75rem 1rem; min-height:105px;}}
.kpi-label {{font-size:.85rem; color:#52657a;}}
.kpi-value {{font-size:1.55rem; font-weight:750; color:{NAVY}; margin-top:.25rem;}}
.kpi-note {{font-size:.75rem; color:#6b7c8f;}}
.small-note {{color:#62758a; font-size:.85rem;}}
.stButton>button {{background:{NAVY}; color:white; border-radius:8px; border:0;}}
</style>
""", unsafe_allow_html=True)

# Synthetic demo data only. Replace with approved, audited hotel data before research use.
@st.cache_data
def demo_inventory():
    return pd.DataFrame([
        ["Chicken Breast", "Poultry", "kg", 145, 310, 2, 4, 185, 500, 20],
        ["Beef", "Meat", "kg", 90, 155, 3, 5, 420, 260, 10],
        ["White Fish", "Seafood", "kg", 55, 95, 2, 3, 290, 180, 10],
        ["Tomatoes", "Produce", "kg", 210, 260, 1, 5, 38, 400, 25],
        ["Lettuce", "Produce", "kg", 65, 90, 1, 3, 52, 160, 10],
        ["Milk", "Dairy", "L", 120, 180, 1, 7, 32, 300, 20],
        ["Mozzarella", "Dairy", "kg", 48, 70, 2, 10, 235, 140, 5],
    ], columns=["item","category","unit","current_stock","forecast_demand","lead_time_days","shelf_life_days","unit_cost","storage_capacity","safety_stock"])

@st.cache_data
def demo_history():
    dates = pd.date_range(end=pd.Timestamp.today().normalize()-pd.Timedelta(days=1), periods=42, freq="D")
    rows=[]
    profiles={"Chicken Breast":(42,7),"Beef":(22,5),"White Fish":(14,6),"Tomatoes":(35,9),"Lettuce":(12,4),"Milk":(26,5),"Mozzarella":(10,3)}
    for item,(base,amp) in profiles.items():
        for i,d in enumerate(dates):
            weekly = 1.0 + 0.12*np.sin(2*np.pi*(i%7)/7)
            event = 1.25 if d.dayofweek in [3,4] else 1.0
            noise = 1 + 0.08*np.sin(i*1.7) + 0.04*np.cos(i*.7)
            rows.append([d,item,max(0,round(base*weekly*event*noise,1))])
    return pd.DataFrame(rows,columns=["date","item","demand"])

logo_path = Path(__file__).with_name("jewel_hotels_resorts.png")
if logo_path.exists():
    st.sidebar.image(str(logo_path), width=180)
else:
    st.sidebar.markdown("# 💎 JEWEL")
st.sidebar.caption("Sport City & Aqua | New Cairo")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation", ["Home Dashboard","Demand Forecasting","Inventory Optimization","Procurement Plan","Inventory & Stock","Reports & KPIs","Data Management"])
st.sidebar.markdown("---")
st.sidebar.caption("Research prototype | Demonstration mode")

if "inventory" not in st.session_state: st.session_state.inventory = demo_inventory()
if "history" not in st.session_state: st.session_state.history = demo_history()

inv = st.session_state.inventory.copy()
hist = st.session_state.history.copy()

# Basic schema validation and recommendation calculation for prototype demonstration.
required_inv = ["item","category","unit","current_stock","forecast_demand","lead_time_days","shelf_life_days","unit_cost","storage_capacity","safety_stock"]
required_hist = ["date","item","demand"]

def calc_recs(data):
    d=data.copy()
    d["net_requirement"] = (d["forecast_demand"] + d["safety_stock"] - d["current_stock"]).clip(lower=0)
    d["recommended_order"] = np.minimum(d["net_requirement"], (d["storage_capacity"]-d["current_stock"]).clip(lower=0))
    d["estimated_order_value"] = d["recommended_order"]*d["unit_cost"]
    d["reorder_status"] = np.where(d["net_requirement"]>0,"Review / Reorder","No order indicated")
    d["shelf_life_flag"] = np.where(d["shelf_life_days"]<=3,"Short shelf life","Normal review")
    return d

recs = calc_recs(inv)
total_value = float(recs["estimated_order_value"].sum())

st.markdown(f"""<div class="hero"><h1>Perishable Food Procurement & Inventory Optimization Model</h1><p>Jewel Sports City Resort · From demand information to replenishment decisions</p></div>""", unsafe_allow_html=True)
st.warning("DEMO MODE — all displayed figures and item records are synthetic examples. They are not Jewel hotel results and must not be cited as research findings.")

if page == "Home Dashboard":
    st.subheader("Home — Decision Dashboard")
    c1,c2,c3,c4 = st.columns(4)
    kpis=[("Selected SKUs",f"{len(inv)}","Demo item set"),("Forecast demand",f"{inv.forecast_demand.sum():,.0f} {inv.unit.iloc[0]}","Across illustrative items"),("Indicative order value",f"EGP {total_value:,.0f}","Rule-based prototype estimate"),("Items to review",f"{(recs.net_requirement>0).sum()}","Positive net requirement")]
    for c,(lab,val,note) in zip([c1,c2,c3,c4],kpis):
        c.markdown(f'<div class="kpi"><div class="kpi-label">{lab}</div><div class="kpi-value">{val}</div><div class="kpi-note">{note}</div></div>',unsafe_allow_html=True)
    st.markdown("### Demand trend — illustrative selected item")
    item=st.selectbox("Select item",inv.item.tolist())
    sub=hist[hist.item==item].sort_values("date")
    fig=px.line(sub,x="date",y="demand",markers=True,title=f"Historical consumption proxy: {item}")
    fig.update_layout(height=300,margin=dict(l=10,r=10,t=45,b=10),paper_bgcolor="white",plot_bgcolor="white")
    st.plotly_chart(fig,use_container_width=True)
    st.markdown("### Replenishment items requiring review")
    show=recs[recs.net_requirement>0][["item","forecast_demand","current_stock","safety_stock","recommended_order","unit","lead_time_days","shelf_life_days","estimated_order_value"]]
    st.dataframe(show,use_container_width=True,hide_index=True)
    st.caption("Prototype logic only: recommended order = forecast demand + safety stock − current stock, capped by the illustrative storage capacity. It is not yet the final research optimization model.")

elif page == "Demand Forecasting":
    st.subheader("Demand Forecasting")
    item=st.selectbox("Select item",inv.item.tolist())
    sub=hist[hist.item==item].sort_values("date")
    window=st.slider("Moving-average window (days)",3,21,7)
    forecast=float(sub.demand.tail(window).mean())
    st.metric("Illustrative next-day baseline forecast",f"{forecast:,.1f} {inv.loc[inv.item==item,'unit'].iloc[0]}")
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=sub.date,y=sub.demand,mode="lines+markers",name="Historical proxy"))
    next_date=(sub.date.max()+pd.Timedelta(days=1))
    fig.add_trace(go.Scatter(x=[sub.date.max(),next_date],y=[sub.demand.iloc[-1],forecast],mode="lines+markers",name="Moving-average baseline",line=dict(dash="dash")))
    fig.update_layout(height=380,xaxis_title="Date",yaxis_title="Demand / consumption proxy",margin=dict(l=10,r=10,t=30,b=10))
    st.plotly_chart(fig,use_container_width=True)
    st.info("The current demo uses a simple moving-average baseline. The research version will compare suitable naïve, seasonal, statistical and explanatory models using chronological out-of-sample validation.")

elif page == "Inventory Optimization":
    st.subheader("Inventory Optimization — Demonstration")
    st.write("Select an item and test how stock, forecast and safety stock affect its indicative replenishment quantity.")
    item=st.selectbox("Item",inv.item.tolist())
    row=inv[inv.item==item].iloc[0]
    a,b=st.columns(2)
    with a:
        stock=st.number_input(f"Current stock ({row.unit})",min_value=0.0,value=float(row.current_stock),step=1.0)
        demand=st.number_input(f"Forecast demand ({row.unit})",min_value=0.0,value=float(row.forecast_demand),step=1.0)
        safety=st.number_input(f"Safety stock ({row.unit})",min_value=0.0,value=float(row.safety_stock),step=1.0)
    with b:
        cap=st.number_input(f"Storage capacity ({row.unit})",min_value=0.0,value=float(row.storage_capacity),step=1.0)
        lead=st.number_input("Supplier lead time (days)",min_value=0,value=int(row.lead_time_days),step=1)
        shelf=st.number_input("Shelf life (days)",min_value=1,value=int(row.shelf_life_days),step=1)
    net=max(0,demand+safety-stock)
    order=min(net,max(0,cap-stock))
    st.markdown("#### Indicative result")
    x,y,z=st.columns(3)
    x.metric("Net requirement",f"{net:,.1f} {row.unit}")
    y.metric("Indicative order",f"{order:,.1f} {row.unit}")
    z.metric("Indicative order value",f"EGP {order*row.unit_cost:,.0f}")
    if shelf <= lead: st.warning("Shelf-life period is not longer than supplier lead time. This item requires a more careful feasibility review; this simple demo does not resolve the constraint.")
    st.caption("This is a transparent illustrative calculation, not an optimized solution. A research model must define the objective function, review period, service target, expiry handling, supplier constraints and measurable costs from audited data.")

elif page == "Procurement Plan":
    st.subheader("Procurement Plan")
    out=recs[["item","category","recommended_order","unit","unit_cost","estimated_order_value","lead_time_days","shelf_life_days","reorder_status"]].copy()
    out=out.rename(columns={"item":"Item","category":"Category","recommended_order":"Recommended Order","unit":"Unit","unit_cost":"Unit Cost (EGP)","estimated_order_value":"Estimated Value (EGP)","lead_time_days":"Lead Time (days)","shelf_life_days":"Shelf Life (days)","reorder_status":"Status"})
    st.dataframe(out,use_container_width=True,hide_index=True)
    csv=out.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Download illustrative procurement plan (CSV)",csv,"demo_procurement_plan.csv","text/csv")
    st.caption("Any order quantity is a prototype recommendation for demonstration only; it is not a purchase instruction.")

elif page == "Inventory & Stock":
    st.subheader("Inventory & Stock")
    view=inv[["item","category","current_stock","unit","forecast_demand","shelf_life_days","storage_capacity","lead_time_days"]].copy()
    view["stock_vs_forecast"] = view.current_stock - view.forecast_demand
    st.dataframe(view,use_container_width=True,hide_index=True)
    fig=px.bar(inv,x="item",y=["current_stock","forecast_demand"],barmode="group",title="Current stock vs forecast demand (demo)")
    fig.update_layout(height=370,xaxis_title="Item",yaxis_title="Quantity")
    st.plotly_chart(fig,use_container_width=True)

elif page == "Reports & KPIs":
    st.subheader("Reports & KPIs")
    st.write("The research evaluation will compare the reconstructed current practice with the proposed model using measures supported by audited records.")
    left,right=st.columns(2)
    with left:
        st.markdown("**Forecast performance**")
        st.markdown("- WAPE\n- RMSE\n- Forecast bias\n- MAPE where meaningful")
    with right:
        st.markdown("**Inventory and procurement performance**")
        st.markdown("- Estimated relevant cost\n- Fill rate / service level where measurable\n- Stock cover / excess quantity\n- Actual supplier lead time and emergency orders")
    st.info("No KPI result is calculated as a hotel finding in this demo. Actual KPI calculations require historical actuals, forecasts, and audited stock/transaction records.")

elif page == "Data Management":
    st.subheader("Data Management")
    st.write("Upload approved, anonymised files using the templates. For this demonstration, you can also download blank templates.")
    template_inv=pd.DataFrame(columns=required_inv)
    template_hist=pd.DataFrame(columns=required_hist)
    c1,c2=st.columns(2)
    c1.download_button("Download inventory template",template_inv.to_csv(index=False).encode("utf-8-sig"),"inventory_template.csv","text/csv")
    c2.download_button("Download demand-history template",template_hist.to_csv(index=False).encode("utf-8-sig"),"demand_history_template.csv","text/csv")
    inv_file=st.file_uploader("Upload inventory/master file (CSV or XLSX)",type=["csv","xlsx"],key="inv_upload")
    hist_file=st.file_uploader("Upload historical demand file (CSV or XLSX)",type=["csv","xlsx"],key="hist_upload")
    if st.button("Validate and load uploaded files"):
        try:
            if inv_file is None or hist_file is None: st.error("Upload both files before loading.")
            else:
                new_inv=pd.read_csv(inv_file) if inv_file.name.lower().endswith(".csv") else pd.read_excel(inv_file)
                new_hist=pd.read_csv(hist_file) if hist_file.name.lower().endswith(".csv") else pd.read_excel(hist_file)
                missing_i=[c for c in required_inv if c not in new_inv.columns]
                missing_h=[c for c in required_hist if c not in new_hist.columns]
                if missing_i or missing_h:
                    st.error(f"Missing inventory columns: {missing_i}. Missing history columns: {missing_h}.")
                else:
                    for col in ["current_stock","forecast_demand","lead_time_days","shelf_life_days","unit_cost","storage_capacity","safety_stock"]:
                        new_inv[col]=pd.to_numeric(new_inv[col],errors="coerce")
                    new_hist["date"]=pd.to_datetime(new_hist["date"],errors="coerce")
                    new_hist["demand"]=pd.to_numeric(new_hist["demand"],errors="coerce")
                    if new_inv[required_inv].isna().any().any() or new_hist[required_hist].isna().any().any():
                        st.error("Files contain missing or invalid values in required columns. Correct them and upload again.")
                    else:
                        st.session_state.inventory=new_inv
                        st.session_state.history=new_hist
                        st.success("Files loaded for this session. Review the records before using any output.")
        except Exception as e:
            st.error(f"Could not read the uploaded files: {e}")
    st.markdown("#### Current data in session")
    st.caption(f"Inventory rows: {len(inv)} · Historical rows: {len(hist)}")
    st.dataframe(inv.head(10),use_container_width=True,hide_index=True)
    st.caption("Security: this public-cloud demo is for synthetic or anonymised test data only. Do not upload confidential hotel, supplier, employee or negotiated-price records without written organisational approval and an approved hosting arrangement.")

st.markdown("---")
st.caption("Jewel Sports City Resort | Academic Research Prototype | Demonstration data only")
