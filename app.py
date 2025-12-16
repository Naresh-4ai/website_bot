import streamlit as st
from main import run_bot   # 🔒 SINGLE SOURCE OF TRUTH

# ============= PAGE CONFIG =============
st.set_page_config(
    page_title="ChaiDocs AI",
    page_icon="☕",
    layout="wide"
)

# ============= HEADER =============
st.title("☕ ChaiDocs AI Assistant")
st.caption("Ask questions from ChaiCode Docs")

# ============= SIDEBAR =============
with st.sidebar:
    st.header("📚 Available Collections")

    st.markdown(
        """
        > **Chai aur HTML**

        > **Chai aur Git**

        > **Chai aur C++**

        > **Chai aur Django**

        > **Chai aur SQL**

        > **Chai aur DevOps**
        """
    )

# ============= INPUT =============
query = st.text_input(
    "Ask your question",
    placeholder="SQL joins kya hote hain?",
)

# ============= ACTION =============
if st.button("Ask ☕", use_container_width=True) and query.strip():

    with st.spinner("☕ Chai ban rahi hai..."):
        try:
            result = run_bot(query)
        except Exception as e:
            st.error("Something went wrong while processing your question.")
            st.exception(e)
            st.stop()

    # ============= OUTPUT =============
    st.subheader("🤖 Answer")
    st.write(result["final_persona_answer"])

    st.subheader("🔗 Verified Sources")
    if result["page_links"]:
        for link in result["page_links"]:
            st.markdown(f"- [{link}]({link})")
    else:
        st.info("No sources returned.")

# ============= FOOTER =============
st.divider()
st.caption("ChaiDocs AI ☕ · Built with LangGraph + OpenAI")
