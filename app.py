import streamlit as st
import time
import random

# ─────────────────────────────────────────────
# Configuração da página
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Verificador Nutricional — Diabetes",
    page_icon="🩺",
    layout="centered",
)

# ─────────────────────────────────────────────
# Dados mockados (simulam a resposta do backend)
# Troque essa função por uma chamada real à sua API
# (ex.: requests.post("http://localhost:8000/verificar", json={...}))
# ─────────────────────────────────────────────
CLASSES = {
    "verdadeiro": {
        "label": "✅ Verdadeiro",
        "cor": "#1e7e34",
    },
    "falso": {
        "label": "❌ Falso",
        "cor": "#c82333",
    },
    "parcial": {
        "label": "⚠️ Parcialmente Verdadeiro / Enganoso",
        "cor": "#e0a800",
    },
    "sem_evidencia": {
        "label": "❓ Sem Evidência Suficiente",
        "cor": "#6c757d",
    },
}

FONTES_MOCK = [
    {
        "fonte": "Sociedade Brasileira de Diabetes (SBD)",
        "trecho": "Não há evidência científica de que a canela substitua o tratamento "
                  "medicamentoso do diabetes. Seu efeito sobre a glicemia é limitado e "
                  "não deve ser usado como terapia isolada.",
        "link": "https://diabetes.org.br",
    },
    {
        "fonte": "American Diabetes Association (ADA)",
        "trecho": "Suplementos e temperos populares, como a canela, não têm respaldo "
                  "suficiente em ensaios clínicos controlados para recomendação de uso "
                  "terapêutico no manejo do diabetes.",
        "link": "https://diabetes.org",
    },
]


def classificar_mock(texto: str):
    """Simula a chamada ao backend (classificador + recuperação de evidências)."""
    time.sleep(1.2)  # simula latência de rede/inferência

    texto_lower = texto.lower()
    if any(p in texto_lower for p in ["insulina", "dosagem", "dose"]):
        return {
            "classe": "sem_evidencia",
            "alerta_clinico": True,
            "explicacao": (
                "Sua pergunta envolve uma decisão clínica (dosagem/uso de insulina) que "
                "não pode ser determinada apenas com base em evidências gerais."
            ),
            "fontes": [],
        }
    elif any(p in texto_lower for p in ["cura", "milagr", "elimina"]):
        classe = "falso"
    elif any(p in texto_lower for p in ["ajuda", "auxilia", "pode contribuir"]):
        classe = "parcial"
    else:
        classe = random.choice(["verdadeiro", "falso", "parcial", "sem_evidencia"])

    return {
        "classe": classe,
        "alerta_clinico": False,
        "explicacao": (
            "Não há evidências científicas robustas de que essa afirmação seja "
            "verdadeira para pessoas com diabetes. Substâncias como a canela podem ter "
            "efeito glicêmico marginal, mas não substituem tratamento médico nem "
            "controle alimentar orientado por profissional."
        ),
        "fontes": FONTES_MOCK,
    }


# ─────────────────────────────────────────────
# Cabeçalho
# ─────────────────────────────────────────────
st.title("🩺 Verificador Nutricional para Diabetes")
st.caption(
    "Protótipo de interface — Equipe Berkanan · Sistemas de Machine Learning 2026/02"
)
st.info(
    "⚠️ Este chatbot **não substitui** orientação médica ou nutricional profissional. "
    "Ele apenas verifica informações compartilhadas com base em fontes científicas.",
    icon="ℹ️",
)

st.divider()

# ─────────────────────────────────────────────
# Histórico de conversa (estado de sessão)
# ─────────────────────────────────────────────
if "historico" not in st.session_state:
    st.session_state.historico = []

# ─────────────────────────────────────────────
# Campo de entrada
# ─────────────────────────────────────────────
with st.form("form_verificacao", clear_on_submit=True):
    texto_usuario = st.text_area(
        "Cole ou digite a afirmação que você quer verificar:",
        placeholder='Ex.: "Canela cura diabetes" ou "Comer batata doce ajuda a controlar a glicose"',
        height=100,
    )
    enviado = st.form_submit_button("Verificar informação", type="primary")

if enviado and texto_usuario.strip():
    with st.spinner("Analisando a afirmação e buscando fontes confiáveis..."):
        resultado = classificar_mock(texto_usuario)
    st.session_state.historico.append((texto_usuario, resultado))
elif enviado:
    st.warning("Digite uma afirmação antes de enviar.")

# ─────────────────────────────────────────────
# Exibição dos resultados (mais recente primeiro)
# ─────────────────────────────────────────────
for texto, resultado in reversed(st.session_state.historico):
    st.divider()
    st.markdown(f"**Você perguntou:** {texto}")

    info_classe = CLASSES[resultado["classe"]]

    if resultado["alerta_clinico"]:
        st.error(
            "🚑 **Esta pergunta envolve decisão clínica.** "
            "Consulte um médico ou nutricionista antes de tomar qualquer decisão."
        )

    st.markdown(
        f"<span style='background-color:{info_classe['cor']};color:white;"
        f"padding:4px 10px;border-radius:6px;font-weight:600'>"
        f"{info_classe['label']}</span>",
        unsafe_allow_html=True,
    )

    st.write("")
    st.markdown("**Por que essa classificação?**")
    st.write(resultado["explicacao"])

    if resultado["fontes"]:
        st.markdown("**Fontes consultadas:**")
        for fonte in resultado["fontes"]:
            with st.expander(f"📄 {fonte['fonte']}"):
                st.write(fonte["trecho"])
                st.markdown(f"[Acessar fonte]({fonte['link']})")

    if not resultado["fontes"] and not resultado["alerta_clinico"]:
        st.caption("Nenhuma fonte específica retornada para esta consulta.")

# ─────────────────────────────────────────────
# Rodapé / controles
# ─────────────────────────────────────────────
st.divider()
col1, col2 = st.columns([1, 3])
with col1:
    if st.button("🗑️ Limpar conversa"):
        st.session_state.historico = []
        st.rerun()
with col2:
    st.caption(
        "Interface de teste — respostas simuladas (mock). "
        "Substitua `classificar_mock()` pela chamada real à API do backend."
    )