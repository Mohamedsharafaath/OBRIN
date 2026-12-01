import streamlit as st

from db.connection import create_connection, get_business_metrics
from app.assistant_service import process_question

# Page Configuration
st.set_page_config(
    page_title="OBRIN - AI Business Analyst",
    page_icon="📊",
    layout="wide"
)

@st.cache_resource
def get_connection():
    return create_connection()

#Fetch business metrics
connection = get_connection()
cursor = connection.cursor()

metrics = get_business_metrics(cursor)

total_revenue = metrics["total_revenue"]
active_customers = metrics["active_customers"]

cursor.execute("SELECT COUNT(*) FROM sales")
total_sales = cursor.fetchone()[0]

cursor.close()

st.title("OBRIN")
st.write("Your AI Business Analyst")

#sidebar
with st.sidebar:
    st.title("OBRIN")
    st.caption("AI Business Analyst")

    st.divider()

    st.subheader("Business Overview")

    st.metric("Total Revenue", f"${total_revenue:,.2f}")
    st.metric("Total Sales", total_sales)
    st.metric("Active Customers", active_customers)

    st.divider()

    st.write("Database Status: 🟢 Connected")

#Main Chat area
st.title("OBRIN AI Assistant")

st.write("Your intelligent business analysis partner.")

st.divider()

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I'm OBRIN. Ask me anything about your business data."
        }
    ]

# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Chat input
user_question = st.chat_input("Ask OBRIN about your business...")

if user_question:

    st.info(f"DEBUG: Chat input received: {user_question}")

    print("DEBUG: Chat input received:", user_question)

    # Store user message
    st.session_state.messages.append(
        {"role": "user", "content": user_question}
    )

    # Process question
    cursor = connection.cursor()

    try:
        with st.spinner("OBRIN is analyzing your business data..."):

            answer = process_question(
                user_question,
                connection,
                cursor,
                st.session_state.conversation_history
            )

    except Exception as e:
        print("BACKEND ERROR:", repr(e))
        answer = f"Something went wrong: {type(e).__name__}"

    finally:
        cursor.close()

    # Store assistant response
    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )

    # Update conversation history
    st.session_state.conversation_history.append(
        f"User: {user_question}\nOBRIN: {answer}"
    )

    st.rerun()