import streamlit as st

# --- Constants ---
CHANNEL_LENGTH_MM = 12 * 304.8  # 12 feet in mm = 3657.6 mm
VERTICALS_PER_UNIT = 2
HORIZONTALS_PER_UNIT = 3

# --- Unit conversion to mm ---
def to_mm(value, unit):
    conversions = {
        "mm": 1,
        "cm": 10,
        "inches": 25.4,
        "feet": 304.8,
    }
    return value * conversions[unit]

# --- Channel cutting logic ---
def calculate_cuts(length_mm, channel_length_mm):
    """How many pieces can be cut from one 12ft channel, and how many channels needed for N pieces."""
    pieces_per_channel = int(channel_length_mm // length_mm)
    return pieces_per_channel

def calculate_channels_needed(pieces_needed, pieces_per_channel):
    import math
    if pieces_per_channel == 0:
        return None  # measurement exceeds channel length
    return math.ceil(pieces_needed / pieces_per_channel)

# --- UI ---
st.set_page_config(page_title="Mosquito Net Channel Calculator", layout="centered")

st.title("🪟 Mosquito Net Channel Calculator")
st.caption("Indoor door mosquito net — channel cutting estimator")

# --- Stock Section ---
st.header("📦 Current Stock")
stock_channels = st.number_input(
    "Number of 12ft channels in stock",
    min_value=0, value=50, step=1
)

st.divider()

# --- Order Entry ---
st.header("📋 Order Entry")

col1, col2 = st.columns(2)

with col1:
    width_val = st.number_input("Width", min_value=0.0, value=0.0, step=0.1, format="%.2f")
    width_unit = st.selectbox("Width unit", ["mm", "cm", "inches", "feet"], index=2)

with col2:
    height_val = st.number_input("Height", min_value=0.0, value=0.0, step=0.1, format="%.2f")
    height_unit = st.selectbox("Height unit", ["mm", "cm", "inches", "feet"], index=2)

qty = st.number_input("Number of units in this order", min_value=1, value=1, step=1)

st.divider()

# --- Calculate ---
if st.button("Calculate", type="primary", use_container_width=True):

    width_mm = to_mm(width_val, width_unit)
    height_mm = to_mm(height_val, height_unit)

    if width_mm <= 0 or height_mm <= 0:
        st.error("Please enter valid width and height values.")
    elif width_mm > CHANNEL_LENGTH_MM:
        st.error(f"Width ({width_mm:.1f} mm) exceeds the 12ft channel length ({CHANNEL_LENGTH_MM:.1f} mm). Cannot cut.")
    elif height_mm > CHANNEL_LENGTH_MM:
        st.error(f"Height ({height_mm:.1f} mm) exceeds the 12ft channel length ({CHANNEL_LENGTH_MM:.1f} mm). Cannot cut.")
    else:
        # Pieces per channel
        h_pieces_per_channel = calculate_cuts(width_mm, CHANNEL_LENGTH_MM)
        v_pieces_per_channel = calculate_cuts(height_mm, CHANNEL_LENGTH_MM)

        # Total pieces needed
        total_horizontals = HORIZONTALS_PER_UNIT * qty
        total_verticals = VERTICALS_PER_UNIT * qty

        # Channels needed
        h_channels = calculate_channels_needed(total_horizontals, h_pieces_per_channel)
        v_channels = calculate_channels_needed(total_verticals, v_pieces_per_channel)
        total_channels_needed = h_channels + v_channels

        remaining_stock = stock_channels - total_channels_needed

        # --- Display Results ---
        st.subheader("📐 Converted Measurements")
        mc1, mc2 = st.columns(2)
        mc1.metric("Width", f"{width_mm:.1f} mm")
        mc2.metric("Height", f"{height_mm:.1f} mm")

        st.subheader("✂️ Cutting Breakdown")

        col_h, col_v = st.columns(2)

        with col_h:
            st.markdown("**Horizontal Channels (width cuts)**")
            st.write(f"- Cut length: `{width_mm:.1f} mm`")
            st.write(f"- Pieces per 12ft channel: `{h_pieces_per_channel}`")
            st.write(f"- Total pieces needed: `{total_horizontals}` ({HORIZONTALS_PER_UNIT} × {qty} units)")
            st.write(f"- **Channels to use: `{h_channels}`**")

        with col_v:
            st.markdown("**Vertical Channels (height cuts)**")
            st.write(f"- Cut length: `{height_mm:.1f} mm`")
            st.write(f"- Pieces per 12ft channel: `{v_pieces_per_channel}`")
            st.write(f"- Total pieces needed: `{total_verticals}` ({VERTICALS_PER_UNIT} × {qty} units)")
            st.write(f"- **Channels to use: `{v_channels}`**")

        st.divider()

        st.subheader("📊 Summary")
        s1, s2, s3 = st.columns(3)
        s1.metric("Total Channels Needed", total_channels_needed)
        s2.metric("Stock Available", stock_channels)
        if remaining_stock >= 0:
            s3.metric("Remaining After Order", remaining_stock, delta=f"{remaining_stock} left")
        else:
            s3.metric("Remaining After Order", remaining_stock, delta=f"{abs(remaining_stock)} short", delta_color="inverse")

        if remaining_stock < 0:
            st.error(f"⚠️ Insufficient stock! You need {abs(remaining_stock)} more channels to fulfill this order.")
        elif remaining_stock < 5:
            st.warning(f"⚡ Low stock alert — only {remaining_stock} channels will remain after this order.")
        else:
            st.success(f"✅ Stock is sufficient. {remaining_stock} channels will remain after fulfilling this order.")

        # Waste estimate
        st.subheader("🗑️ Waste Estimate")
        h_waste_per_channel = CHANNEL_LENGTH_MM - (h_pieces_per_channel * width_mm)
        v_waste_per_channel = CHANNEL_LENGTH_MM - (v_pieces_per_channel * height_mm)
        total_waste = (h_channels * h_waste_per_channel) + (v_channels * v_waste_per_channel)
        st.write(f"- Leftover per horizontal channel: `{h_waste_per_channel:.1f} mm`")
        st.write(f"- Leftover per vertical channel: `{v_waste_per_channel:.1f} mm`")
        st.write(f"- **Total estimated waste: `{total_waste/1000:.2f} meters`**")