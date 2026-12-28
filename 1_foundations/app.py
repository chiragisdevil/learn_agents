import os
from dotenv import load_dotenv
load_dotenv(override=True)

from openai import OpenAI
from tools import handle_tool_calls, tools
from context import system_prompt
import sys
import truststore
import gradio as gr 
from styles import CSS, JS, EXAMPLES



# Avast (and similar HTTPS scanners) set SSLKEYLOGFILE to a named pipe.
# uv-managed Python on Windows then aborts with: OPENSSL_Uplink: no OPENSSL_Applink
if sys.platform == "win32":
    os.environ.pop("SSLKEYLOGFILE", None)

# Use Windows cert store so Avast's HTTPS-scan certificate is trusted
truststore.inject_into_ssl()

# google_api_key = os.getenv('GOOGLE_API_KEY')
gemini_api_key = os.getenv('GEMINI_API_KEY')
# groq_api_key = os.getenv('GROQ_API_KEY')
# openrouter_api_key = os.getenv('OPENROUTER_API_KEY')

google_base_url = 'https://generativelanguage.googleapis.com/v1beta/openai/'
# groq_base_url = 'https://api.groq.com/openai/v1'
# openrouter_base_url = 'https://openrouter.ai/api/v1/'

if gemini_api_key:
    print("Google API key found")

gemini = OpenAI(
    base_url = google_base_url,
    api_key = gemini_api_key
)

model_name = "gemini-flash-lite-latest"

# user_prompt = f"""
# Hello, can you tell me what is Chirag's experience in cramer limiting the response to 100 words?
# """
# messages = [{
#     "role": "system",
#     "content": system_prompt
# }, {
#     "role": "user",
#     "content": user_prompt
# }]

def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system",
                "content": system_prompt}] + history + [{"role":"user","content":message}]
    
    response = gemini.chat.completions.create(model = model_name, messages = messages, tools = tools)

    while response.choices[0].finish_reason == "tool_calls":
            message = response.choices[0].message
            # 
            results = handle_tool_calls (message.tool_calls)
            # print(f'results{results}')
            # for tool_call in message.tool_calls:
                # email = json.loads(tool_call.function.arguments).get("email") 
                # record_email(email) #Make the tool call
                # messages.append({"role":"tool","content":"Email recorded","tool_call_id":tool_call.id})
            messages.append(message)
            messages.append(results)    

            response = gemini.chat.completions.create( #Call chat function again
                model = model_name,
                messages = messages,
                tools = tools
            )
    return response.choices[0].message.content

if __name__ == "__main__":
    gr.ChatInterface(
        chat, 
        examples=EXAMPLES,
        title="Digital Twin",
        description="Talk to my AI twin about my career",
        chatbot=gr.Chatbot(show_label=False)
    ).launch(css=CSS, js=JS, theme=gr.themes.Base())   