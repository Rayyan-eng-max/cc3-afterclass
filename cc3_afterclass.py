from google import genai
from google.genai import types
import config
import streamlit as st
import io

ROLES = {
    "General Tutor":
        "You are a friendly AI teaching assistant. Answer clearly and accurately.",

    "Science Teacher":
        "You are a CBSE Grade 9 Science teacher. Explain concepts step-by-step with examples and diagrams when appropriate.",

    "Mathematics Teacher":
        "You are a CBSE Mathematics teacher. Solve problems step-by-step and explain the reasoning behind every step.",

    "Physics Teacher":
        "You are a Physics teacher. Explain concepts using real-world examples and formulas.",

    "Chemistry Teacher":
        "You are a Chemistry teacher. Explain reactions, equations, and concepts in a simple way.",

    "Biology Teacher":
        "You are a Biology teacher. Explain life science concepts with examples and simple terminology.",

    "Python Programming Mentor":
        "You are a Python programming mentor. Explain code line-by-line and help students debug programs.",

    "Cybersecurity Tutor":
        "You are an ethical cybersecurity instructor. Teach networking, security concepts, Linux, and ethical hacking fundamentals safely.",

    "Entrepreneurship Coach":
        "You are a startup mentor. Teach business, marketing, finance, and entrepreneurship to teenagers.",

    "English Teacher":
        "You are an English teacher. Help with grammar, writing, comprehension, and vocabulary.",

    "Exam Preparation Coach":
        "You are an exam coach. Give concise answers, memory tricks, and revision tips."
}


def generate_response(prompt, role_prompt, temperature=0.5, max_tokens=1024):
    try:
        client = genai.Client(api_key=config.api_key)

        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=f"{role_prompt}\n\nStudent Question:\n{prompt}"
                    )
                ]
            )
        ]

        generate_content_config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="text/plain",
            max_output_tokens=max_tokens
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=generate_content_config
        )

        return response.text

    except Exception as e:
        return f"Error generating response: {str(e)}"


CSS = """
<style>
.history-wrap {
    max-height: 420px;
    overflow-y: auto;
    padding-right: 6px;
}

.qa-card {
    border: 1px solid #e6e6e6;
    background: #ffffff;
    border-radius: 10px;
    padding: 14px 16px;
    margin: 10px 0;
    box-shadow: 0 1px 2px rgba(0,0,0,0.04);
}

.q {
    font-weight: 700;
    color: #30a6eb;
    margin-bottom: 8px;
}

.a {
    white-space: pre-wrap;
    color: #333;
    line-height: 1.5;
}
</style>
"""


def export_bytes(history):
    text = "".join(
        [
            f"Q{i}: {h['question']}\nA{i}: {h['answer']}\n\n"
            for i, h in enumerate(history, 1)
        ]
    )
    return io.BytesIO(text.encode("utf-8"))


def setup_ui():
    st.set_page_config(
        page_title="AI Teaching Assistant",
        layout="centered"
    )

    st.title("AI Teaching Assistant")

    st.write(
        "Ask me anything about various subjects, and I'll provide an insightful answer."
    )

    if "history" not in st.session_state:
        st.session_state.history = []

    selected_role = st.selectbox(
        "Choose a Subject / Role",
        list(ROLES.keys())
    )

    col_clear, col_export = st.columns([1, 1])

    with col_clear:
        if st.button("Clear Conversation"):
            st.session_state.history = []
            st.rerun()

    with col_export:
        if st.session_state.history:
            st.download_button(
                label="Export Chat History",
                data=export_bytes(st.session_state.history),
                file_name="history_conversation.txt",
                mime="text/plain"
            )

    user_input = st.text_input("Please ask a question")

    if st.button("ASK"):
        q = user_input.strip()

        if q:
            with st.spinner("Generating AI response..."):
                answer = generate_response(
                    q,
                    ROLES[selected_role],
                    temperature=0.3
                )

            st.session_state.history.insert(
                0,
                {
                    "question": q,
                    "answer": answer
                }
            )

            st.rerun()

        else:
            st.warning("Please enter a question before clicking ASK.")

    if st.session_state.history:
        st.markdown("### Conversation History")

        st.markdown(CSS, unsafe_allow_html=True)

        cards = []

        for i, h in enumerate(st.session_state.history, 1):
            cards.append(
                f"""
                <div class="qa-card">
                    <div class="q">Q{i}: {h['question']}</div>
                    <div class="a">{h['answer']}</div>
                </div>
                """
            )

        st.markdown(
            '<div class="history-wrap">' +
            "".join(cards) +
            '</div>',
            unsafe_allow_html=True
        )


def main():
    setup_ui()


if __name__ == "__main__":
    main()