
import streamlit as st
import requests
import numpy as np
from PIL import Image
import io

st.set_page_config(
    page_title="DENTA VISION",
    page_icon="🦷",
    layout="centered"
)

st.markdown("""
<style>
.title {
    text-align: center;
    color: black;
    font-size: 45px;
    font-weight: bold;
}
.stApp {
    background-color: #f0f0f0;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div style="text-align:center;"><img src="https://raw.githubusercontent.com/vmhashim/denta-vision/main/assets/logo.jpg" width="100"></div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="title">DENTA VISION</div>',
    unsafe_allow_html=True
)

st.write("Upload a Tooth Image to Determine the Age")

uploaded_file = st.file_uploader(
    "Upload a tooth image",
    type=["png", "jpg", "jpeg"]
)

if uploaded_file is not None:

    original = Image.open(uploaded_file).convert("RGB")

    st.image(
        original,
        caption="Uploaded Tooth Image",
        use_container_width=True
    )

    if st.button("Process Image Using FPGA", type="primary"):

        try:
            with st.spinner("Processing image through FPGA..."):

                image_buffer = io.BytesIO()
                original.save(image_buffer, format="PNG")

                response = requests.post(
                    "http://127.0.0.1:8000/process",
                    data=image_buffer.getvalue(),
                    headers={"Content-Type": "image/png"},
                    timeout=180
                )

                response.raise_for_status()

                fpga_image = Image.open(
                    io.BytesIO(response.content)
                ).convert("L")

                # FPGA grayscale output
                st.success("FPGA Processing Completed!")

                st.image(
                    fpga_image,
                    caption="FPGA Processed Grayscale Image",
                    use_container_width=True
                )

                # Demonstration age estimation
                pixels = np.array(fpga_image, dtype=np.float32)
                average_intensity = np.mean(pixels)

                estimated_age = 20 + int(
                    (255 - average_intensity) / 255 * 30
                )

                # Display age
                st.markdown("---")
                st.subheader("Dental Age Estimation")

                st.metric(
                    label="Estimated Tooth Age",
                    value=f"{estimated_age} Years"
                )

                st.success(
                    f"Estimated Age: {estimated_age} years"
                )

                st.caption(
                    "Note: This is a demonstration estimate, "
                    "not a clinically validated dental age prediction."
                )

                # Download FPGA output
                output = io.BytesIO()
                fpga_image.save(output, format="PNG")

                st.download_button(
                    label="Download Grayscale Image",
                    data=output.getvalue(),
                    file_name="fpga_grayscale.png",
                    mime="image/png"
                )

        except requests.exceptions.ConnectionError:
            st.error(
                "FPGA bridge not connected. "
                "Keep denta_bridge.py running in IDLE."
            )

        except Exception as error:
            st.error(f"Error: {error}")

st.markdown("---")

st.markdown("""
<div style="text-align:center;font-size:13px;">
Powered by<br>
Abdul Rehaman<br>
Bilal Khan<br>
Mohammad Hisham Hassan<br>
V M Hashim
</div>
""", unsafe_allow_html=True)
