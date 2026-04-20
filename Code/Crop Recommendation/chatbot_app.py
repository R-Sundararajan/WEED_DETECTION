# import streamlit as st
# from crop_wrapper import predict_crop

# # --------------------------
# # Chatbot UI Setup
# # --------------------------
# st.set_page_config(page_title="Smart Crop Advisor", page_icon="🌱", layout="wide")
# st.title("🌱 Smart Crop Advisory Chatbot")
# st.markdown("Talk to me like a farmer would — tell me your **location** and **soil type**, and I’ll recommend crops.")

# # Initialize chat history
# if "messages" not in st.session_state:
#     st.session_state.messages = []

# # Display past chat messages
# for message in st.session_state.messages:
#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])

# # Chat input box
# if prompt := st.chat_input("Type here (e.g., 'I am in Chennai with Red soil')..."):
#     # Add user message
#     st.session_state.messages.append({"role": "user", "content": prompt})
#     with st.chat_message("user"):
#         st.markdown(prompt)

#     # Process input
#     soil_type, location = None, None
#     user_text = prompt.lower()

#     # Extract soil type
#     soil_keywords = ["alluvial", "black", "red", "laterite", "arid", "mountain", "desert"]
#     for soil in soil_keywords:
#         if soil in user_text:
#             soil_type = soil.capitalize()
#             break

#     # Extract location (basic version: just look for city keywords)
#     city_keywords = ["chennai", "delhi", "mumbai", "kolkata", "hyderabad",
#                      "bangalore", "pune", "ahmedabad", "jaipur", "lucknow"]
#     for city in city_keywords:
#         if city in user_text:
#             location = city.capitalize()
#             break

#     # Generate bot reply
#     with st.chat_message("assistant"):
#         if not soil_type or not location:
#             reply = "⚠️ Please mention both your **soil type** and **location** so I can help."
#             st.markdown(reply)
#         else:
#             try:
#                 results = predict_crop(location, soil_type, model_type="xgb")
#                 reply = f"✅ Based on **{soil_type} soil in {location}** and today's weather, the top 3 recommended crops are:\n\n"
#                 for crop, score in results:
#                     reply += f"- **{crop}** (confidence: {score:.2f})\n"
#                 st.markdown(reply)
#             except Exception as e:
#                 reply = f"⚠️ Could not generate recommendation. Error: {e}"
#                 st.markdown(reply)

#     # Save bot reply to history
#     st.session_state.messages.append({"role": "assistant", "content": reply})

import streamlit as st
from crop_wrapper import recommend_crops

# -------------------------------
# Streamlit Chatbot
# -------------------------------
st.set_page_config(page_title="Smart Crop Advisory", page_icon="🌱", layout="centered")

st.title("🌾 Smart Crop Advisory System")
st.markdown("Ask me about crop recommendations for your location and soil type.")

# Session state for chatbot history
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "text": "Hello! Tell me where you are and your soil type (e.g., 'I am in Chennai with red soil')."}
    ]

# Display chat history
for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        st.chat_message("user").write(msg["text"])
    else:
        st.chat_message("assistant").write(msg["text"])

# Input box
if user_input := st.chat_input("Type your message..."):
    # Save user input
    st.session_state["messages"].append({"role": "user", "text": user_input})
    st.chat_message("user").write(user_input)

    # Process input
    try:
        # Extract location and soil (very basic parser for now)
        words = user_input.lower().split()
        location = None
        soil = None

        for i, w in enumerate(words):
            if w == "in" and i + 1 < len(words):
                location = words[i + 1].capitalize()  # e.g. Chennai
            if "soil" in w and i > 0:
                soil = words[i - 1] + " soil"  # e.g. red soil, black soil

        if not location or not soil:
            bot_reply = "⚠️ Please specify both location and soil type. For example: 'I am in Chennai with red soil'."
        else:
            result = recommend_crops(location, soil, model_choice="xgb")
            if "error" in result:
                bot_reply = result["error"]
            else:
                w = result["weather"]
                recs = ", ".join(result["recommendations"])
                bot_reply = (
                    f"Based on the weather in **{result['location']}** "
                    f"({w['temperature']}°C, {w['humidity']}% humidity, {w['rainfall']} mm rainfall) "
                    f"and **{result['soil']} soil**, I recommend growing: **{recs}**."
                )

    except Exception as e:
        bot_reply = f"⚠️ Sorry, something went wrong: {e}"

    # Save assistant reply
    st.session_state["messages"].append({"role": "assistant", "text": bot_reply})
    st.chat_message("assistant").write(bot_reply)
