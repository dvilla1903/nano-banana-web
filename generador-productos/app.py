import streamlit as st
import fal_client
import os
import tempfile
import requests  # <--- NUEVA LIBRERÍA para descargar

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="Nano Banana Studio", layout="wide", page_icon="🍌")

PRESETS = {
    "✨ Estudio de Lujo": 
        "Keep the product exactly as is. Place the product in a high-end minimalist studio setting. Soft, diffuse lighting coming from the left. Neutral beige and cream tones in the background. 4k resolution, sharp focus on the product, commercial photography style.",
    "🌿 Naturaleza Zen": 
        "Keep the product exactly as is. Place the product on a natural mossy rock surface in a forest environment. Dappled sunlight filtering through trees in the background. Bokeh effect. Fresh, organic atmosphere.",
    "🏙️ Streetwear Urbano": 
        "Keep the product exactly as is. Integrate the product into a busy urban street scene at night. Neon city lights in the background (blue and pink hues). Reflections on wet pavement. Modern, edgy, streetwear vibe.",
    "🏖️ Playa Soleada": 
        "Keep the product exactly as is. Place the product on white sand at a tropical beach. Bright sunlight, clear blue sky and turquoise ocean in the blurry background. Summer vibes, high contrast.",
     "🎨 Pop Art Creativo": 
        "Keep the product exactly as is. Place the product against a solid, vibrant pastel pink background. Hard shadows, high saturation, playful and trendy commercial aesthetic."
}

# --- SEGURIDAD ---
PASSWORD_ACCESO = "admin123" 
if "access_granted" not in st.session_state: st.session_state.access_granted = False

def check_password():
    if st.session_state.pwd_input == PASSWORD_ACCESO: st.session_state.access_granted = True
    else: st.error("❌ Contraseña incorrecta")

if not st.session_state.access_granted:
    st.markdown("## 🍌 Nano Banana Studio")
    st.text_input("Contraseña:", type="password", key="pwd_input", on_change=check_password)
    st.stop()

# --- INTERFAZ ---
st.title("🍌 Generador Nano Banana Pro")

with st.sidebar:
    st.header("🔑 Configuración")
    api_key_input = st.text_input("Tu FAL_KEY", type="password")
    api_key = api_key_input.strip()
    
    st.divider()
    resolucion = st.selectbox("Resolución", ["1K", "2K", "4K"], index=0)

col1, col2 = st.columns(2)

with col1:
    uploaded_file = st.file_uploader("1. Sube tu imagen", type=["jpg", "png", "jpeg"])
    estilo_elegido = st.selectbox("2. Elige el contexto:", list(PRESETS.keys()))

with col2:
    if st.button("🚀 Generar con Nano Banana", use_container_width=True):
        if not api_key:
            st.error("⚠️ Faltan la API Key")
        elif ":" not in api_key:
            st.error("⚠️ Formato incorrecto. Verifica tu llave.")
        elif not uploaded_file:
            st.warning("⚠️ Sube una imagen")
        else:
            # --- LIMPIEZA DE MEMORIA ---
            if "FAL_KEY" in os.environ:
                del os.environ["FAL_KEY"]
            os.environ["FAL_KEY"] = api_key
            
            try:
                with st.spinner("🧠 Nano Banana está trabajando..."):
                    # 1. Archivo temporal
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
                        temp_file.write(uploaded_file.getvalue())
                        temp_filepath = temp_file.name
                    
                    # 2. Subir
                    url_imagen = fal_client.upload_file(temp_filepath)
                    
                    # 3. Generar
                    handler = fal_client.submit(
                        "fal-ai/nano-banana-pro/edit",
                        arguments={
                            "prompt": PRESETS[estilo_elegido],
                            "image_urls": [url_imagen],
                            "resolution": resolucion,
                            "output_format": "jpeg",
                            "sync_mode": False
                        }
                    )
                    
                    result = handler.get()
                    final_image_url = result['images'][0]['url']
                    
                    st.success("¡Imagen Lista!")
                    st.image(final_image_url)
                    
                    # --- LÓGICA DE DESCARGA ---
                    # Descargamos los datos de la imagen a la memoria RAM para que el usuario pueda guardarla
                    img_data = requests.get(final_image_url).content
                    
                    st.download_button(
                        label="⬇️ Descargar Imagen en HD",
                        data=img_data,
                        file_name="resultado_nano_banana.jpg",
                        mime="image/jpeg",
                        use_container_width=True
                    )

                    # Limpieza
                    os.unlink(temp_filepath)
                    
            except Exception as e:
                st.error(f"Error: {e}")