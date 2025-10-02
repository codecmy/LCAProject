import streamlit as st
import joblib
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from dotenv import load_dotenv
import os
import google.generativeai as genai
import time
def chatbot(company_metrics:dict):
    load_dotenv()
    api_keys=os.getenv("GEMINI_API_KEY")
    genai.configure(api_key=api_keys)
    SYSTEM_PROMPT=f"""
    You are a sustainability advisor for an aluminium company.
    Here are the company’s metrics:
    {company_metrics}
    Rules:
    1. Summarize their current sustainability situation in plain terms.
    2. Compare them to global averages and best practices.
    3. Recommend 3 concrete steps they can take to improve.
    4. Explain the urgency/risk in business terms (carbon pricing, trade, reputation).
    5. Try to make it as short and as concise as possible.
    6. Use lame man's words so every one can understand the language.
    7. Give short direct crisps steps for the company to follow or work on to optimise their aluminium production.
    8. Keep the tone professional but easy to understand for executives.
    9. Display in bullet points
    INPUT FORMAT:{company_metrics}
    OUTPUT FORMAT:-
    Your aluminium production emits 16.9 kg CO₂/kg, which is 5.9 kg worse than the global average. This places you in the High Impact 🔴 class, exposing you to major risks if carbon pricing rises.
    To improve, you should:
    
    1)Increase scrap collection efficiency from 40% to >80%.

    2)Transition smelters to renewable electricity (hydro, solar).

    3)Invest in inert anode technology to cut process emissions.
    Without action, your costs could rise by $0.85/kg under global carbon tax regimes, and import barriers like the EU CBAM could restrict market access.
    """
    response = genai.GenerativeModel("gemini-2.5-flash-lite").generate_content(
    SYSTEM_PROMPT,
    stream=True
)   
    st.title("AI Recommendations")
    placeholder = st.empty()
    result = ""
    for chunk in response:
        if chunk.text:
            # split by lines instead of words
            for line in chunk.text.splitlines():
                result += line + "\n"
                placeholder.markdown(result)
                time.sleep(0.2)  # slower so bullets render clearly
def remove_sidebar():
    hide_sidebar_style = """
    <style>
    [data-testid="stSidebarNav"] {display: none;}
    [data-testid="stSidebar"] {display: none;}
    </style>
"""
    st.markdown(hide_sidebar_style, unsafe_allow_html=True)
remove_sidebar()    
if not st.session_state.get("logged_in"):
    st.error("You must log in first!")
    st.stop()
st.title("♻️ Aluminium Sustainability Predictor")
@st.cache_resource
def loadModels():
    return joblib.load(r"C:\Users\h\OneDrive\Desktop\LCA Project\all_models___ (1).pkl")
models=loadModels()
reg_model = models["regressor"]
cls_model = models["classifier"]
recycle_model = models["recycling_ai"]
# --- User inputs ---
#input Sector 
sector=st.selectbox("Enter the sector which you are in",['Beverage Cans','Construction','Automotive','Packaging'])
#Enter Scrap Availability:
scrap_avaliability=st.number_input("Enter Scrap Availability")
#Enter Collection Efficiency:
collection_efficiency=st.number_input("Enter Collection Efficiency")
#Enter Energy Cleanliness:
energy_cleanliness=st.number_input("Enter Energy Cleanliness")
#Enter Mode
mode=st.selectbox("Enter the mode of calc of Recycling Rate AI or Rule Based",['AI','Rule'])
# Above 3 inputs are required to calc Recycling Rate
energy = st.number_input("Energy MJ/kg", value=200.0)
grid_factor = st.number_input("Grid emission factor (kgCO₂/MJ)", value=0.08)
process_em = st.number_input("Process emissions (kgCO₂/kg)", value=1.0)
transport_dist = st.number_input("Transport distance (km)", value=300.0)
transport_mode = st.selectbox("Transport Mode", ["Truck","Ship","Rail"])
production_type = st.selectbox("Production Type", ["Primary (Virgin)","Secondary (Recycled)"])
#recycling_rate = st.slider("Recycling Rate (%)", 0, 100, 30)
end_of_life = st.selectbox("End of Life Scenario", ["Landfill","Recycle"])
amt_of_Al_produced_per_year=st.number_input("Enter the Aluminium produce per year")
transport_emission_factor_kgCO2_per_kg_per_km=st.number_input("transport_emission_factor_kgCO2_per_kg_per_km",value=0.05)

def calculate_recycling_benefits(Baseline_total,adjusted):
  benefit = Baseline_total - adjusted
  return round(benefit,2)
def calculate_equivalents(adjusted_total):
    # Cars: 0.121 kg CO₂ per km (average small petrol car)
    car_km = (adjusted_total*amt_of_Al_produced_per_year) / 0.121

    # Trees: 21.77 kg CO₂ absorbed per year by one mature tree
    trees = (adjusted_total*amt_of_Al_produced_per_year) / 21.77

    # Electricity: ~0.92 kg CO₂ per kWh (global avg fossil grid)
    kwh = (adjusted_total*amt_of_Al_produced_per_year) / 0.92
    # print(f"Car km equivalent : {round(car_km, 1)}")
    # print(f"Trees needed (1 yr) : {round(trees, 2)}")
    # print(f"Electricity use (kWh) :{round(kwh, 2)}")
    st.metric(f"Car km equivalent :",f"{round(car_km, 1)}")
    st.metric(f"Trees needed (1 yr) :",f"{round(trees, 2)}")
    st.metric(f"Electricity use (kWh) :",f"{round(kwh, 2)}")
def calculate_policy_risk(adjusted_total, future_carbon_price=100):
    # future_carbon_price in $/tonne CO₂
    risk = (adjusted_total / 1000) * future_carbon_price
    return round(risk, 3)   # $ per kg Al


def line_graph():
    years = [2018, 2019, 2020, 2021, 2022]
    emissions = [120, 110, 105, 98, 90]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
    x=years, y=emissions,
    mode="lines+markers",
    line=dict(color="cyan", width=3),
    marker=dict(size=8, color="white", line=dict(width=2, color="cyan")),
    name="CO₂"
))

    fig.update_layout(
    title="CO₂ Emissions Over Time",
    xaxis_title="Year",
    yaxis_title="CO₂ (kg)",
    paper_bgcolor="black",   # dark mode friendly
    plot_bgcolor="black",
    font=dict(color="white")
)

    st.plotly_chart(fig, use_container_width=True)
def sustanibility_graph(value):
    fig = go.Figure(go.Indicator(
    mode="gauge+number+delta",
    value=value,
    delta={"reference": 50, "increasing": {"color": "lime"}, "decreasing": {"color": "red"}},
    title={"text": "🌱 Sustainability Score", "font": {"size": 22, "color": "white"}},
    number={"font": {"size": 30, "color": "cyan"}},
    gauge={
        "axis": {"range": [0, 100], "tickwidth": 2, "tickcolor": "white",
                 "tickfont": {"size": 14, "color": "white"}},
        "bar": {"color": "black", "thickness": 0.3},  # thin neon needle
        "bgcolor": "black",
        "steps": [
            {"range": [0, 25], "color": "rgba(255, 0, 0, 0.8)"},
            {"range": [50, 75], "color": "rgba(255, 255, 0, 0.8)"},
            {"range": [25, 50], "color": "rgba(243, 109, 0, 0.8)"},
            {"range": [75, 100], "color": "rgba(0, 255, 0, 0.8)"},
        ],
        "threshold": {
            "line": {"color": "black", "width": 4},
            "thickness": 1,
            "value": 50
        }
    }
))

    fig.update_layout(
    paper_bgcolor="black",
    font={"color": "white", "family": "Arial"}
)
    st.plotly_chart(fig, use_container_width=True)

def calculate_metrics(adjusted_total):
  CARBON_PRICE = 50   # $ per tonne CO₂
  GLOBAL_AVG = 11.0   # Global average kg CO₂/kg Al (IAI benchmark)
  MAX_CO2 = 20.0      # Worst-case for scoring scale
  MIN_CO2 = 2.0       # Best-case for scoring scale
  carbon_cost = (adjusted_total/1000) * CARBON_PRICE   # per kg → per tonne → $
  delta_vs_global = adjusted_total - GLOBAL_AVG
  better_or_worse = "better" if delta_vs_global < 0 else "worse"
  score = max(0, min(100, 100 * (MAX_CO2 - adjusted_total) / (MAX_CO2 - MIN_CO2)))
  st.metric("Carbon Cost ($/kg):",f"{round(carbon_cost, 3)}")
  st.metric("Benchmark Comparison:",f"{abs(delta_vs_global):.2f} kg {better_or_worse} than global avg ({GLOBAL_AVG} kg)")
  st.metric("Sustainability Score :",f"{round(score, 1)}")  
  st.metric("Sustainability class :",f"{sustanability_class(score=adjusted_total)}") 
  sustanibility_graph(round(score, 1))
  calculate_equivalents(adjusted_total)
  st.metric("Futurn Risk Factor",f"{calculate_policy_risk(adjusted_total, future_carbon_price=100)}")
  company_metrics = {
    "CO2_footprint": adjusted_total,
    "Carbon_cost_per_kg": round(carbon_cost, 3),
    "Benchmark_gap": round(abs(delta_vs_global),2),
    "Sustainability_score": round(score, 1),
    "Sustainability_class": f"{sustanability_class(score=adjusted_total)}",
    "Trees_needed": 0.8,
    "Future_risk_factor": f"{calculate_policy_risk(adjusted_total, future_carbon_price=100)}",
    "better_or_worse":f"{better_or_worse}",
    "delta_vs_global":f"{delta_vs_global}"

}
  chatbot(company_metrics)
def sustanability_class(score):
    if score<=5:
        return "Sustainable🟢"
    elif score>5 and score<=10:
        return "Moderate🟡"
    else:
        return "High impact🔴"
def pi_chart():
    # Create pie chart
  
    sectors = ["Energy emissions", "Process emissions", "Transport emissions", "End-of-life credit"]
    values = [40, 20, 25, 15]

    fig = px.pie(
        names=sectors,
        values=values,
        title="Sector-wise Recycling Contribution",
        hole=0  # set hole=0.4 for a donut chart
    )

    st.plotly_chart(fig, use_container_width=True)
# --- Prepare input ---
#Function to call Recycling rate Pred
def calc_recycling_rate(sector,scrap_avaliability,collection_efficiency,energy_cleanliness,mode):
    inputs=pd.DataFrame([{
        "sector":sector,
        "ScrapAvailability":scrap_avaliability,
        "CollectionEffPct":collection_efficiency,
        "EnergyCleanPct":energy_cleanliness,
        "Sector_automotive": 1 if sector=="Automotive" else 0,
        "Sector_beverage": 1 if sector=="Beverage" else 0,
        "Sector_construction": 1 if sector=="Construction" else 0,
        "Sector_packaging": 1 if sector=="Packaging" else 0,
    }])
    inputs = inputs.reindex(columns=recycle_model.feature_names_in_, fill_value=0)      # This is a important line 
    recycling_rate_pred=recycle_model.predict(inputs)[0]
    calc_co2_count(energy,grid_factor,process_em,transport_dist,transport_mode,
                   production_type,recycling_rate_pred,end_of_life,
                   transport_emission_factor_kgCO2_per_kg_per_km)
#Function to calc. CO2 count    
def calc_co2_count(energy,grid_factor,process_em,transport_dist,transport_mode,production_type,recycling_rate,end_of_life,transport_emission_factor_kgCO2_per_kg_per_km):
    example_input = pd.DataFrame([{
        "energy_MJ_per_kg": energy,
        "grid_emission_factor_kgCO2_per_MJ": grid_factor,
        "process_emissions_kgCO2_per_kg": process_em,
        "transport_distance_km": transport_dist,
        "transport_mode": transport_mode,
        "production_type": production_type,
        "recycling_rate_pct": recycling_rate,
        "end_of_life_scenario": end_of_life,
        "transport_emission_factor_kgCO2_per_kg_per_km": transport_emission_factor_kgCO2_per_kg_per_km
    }])
    co2_pred = reg_model.predict(example_input)[0]
    label = cls_model.predict(example_input)[0]
    #Display the result
    st.metric("Recycling Rate ",f"{recycling_rate:.2f} %")
    st.metric("Predicted CO₂ footprint", f"{co2_pred:.2f} kg CO₂/kg Al")
   # st.metric("Sustainability class", label) 
    pi_chart()
    line_graph()
    calculate_metrics(co2_pred)
    # --- Predictions ---
if st.button("Predict Footprint"):
    calc_recycling_rate(sector,scrap_avaliability,collection_efficiency,energy_cleanliness,mode)