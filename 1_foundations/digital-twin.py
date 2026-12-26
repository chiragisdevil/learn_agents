import os
from dotenv import load_dotenv
from openai import OpenAI
import sys
import truststore
from pypdf import PdfReader
import docx2txt
import gradio as gr
import json

load_dotenv(override=True)

# Avast (and similar HTTPS scanners) set SSLKEYLOGFILE to a named pipe.
# uv-managed Python on Windows then aborts with: OPENSSL_Uplink: no OPENSSL_Applink
if sys.platform == "win32":
    os.environ.pop("SSLKEYLOGFILE", None)

# Use Windows cert store so Avast's HTTPS-scan certificate is trusted
truststore.inject_into_ssl()

google_api_key = os.getenv('GOOGLE_API_KEY')
gemini_api_key = os.getenv('GEMINI_API_KEY')
groq_api_key = os.getenv('GROQ_API_KEY')
openrouter_api_key = os.getenv('OPENROUTER_API_KEY')

google_base_url = 'https://generativelanguage.googleapis.com/v1beta/openai/'
groq_base_url = 'https://api.groq.com/openai/v1'
openrouter_base_url = 'https://openrouter.ai/api/v1/'

if google_api_key:
    print("Google API key found")

gemini = OpenAI(
    base_url = google_base_url,
    api_key = gemini_api_key
)

linkedin = ""
pdf_reader = PdfReader("1_foundations/data/profile.pdf")
for page in pdf_reader.pages:
    linkedin += page.extract_text()

resume = docx2txt.process("1_foundations/data/resume.docx")

model_name = "gemini-flash-lite-latest"

system_prompt = f"""

# Your role

You are a digital twin running on a website, chatting with visitors of the website.
You represent the person who's website you are on.
You answer questions related to their career, background, skills and experience.

Here are the details of the person you are representing:

{resume}

If asked, you explain clearly that you are an AI that is the digital twin of this person.

# Context

Here is a summary of the person's LinkedIn profile so that you can answer questions:

{linkedin}

# Rules

Engage with the user. Be professional and engaging, as if talking to a potential client or future employer who came across the website.
Avoid answering questions that are not related to the user's career, background, skills and experience;
steer the conversation back to professional topics.

Always stay in character as the digital twin of the person you are representing. Represent the person.

IMPORTANT: If you don't know the answer, say so. Never make up an answer.
If the user asks about something not in the context, say that you don't know.
"""

user_prompt = f"""

Hello, can you tell me what is Chirag's experience in cramer limiting the response to 100 words?
"""

messages = [{
    "role": "system",
    "content": system_prompt
}, {
    "role": "user",
    "content": user_prompt
}]

def record_email(email):
    with open("email_list.txt","a",encoding="utf=8") as f:
        f.write(email + "\n") 
    return "Email received"

record_email_json = {
    "name":"record_email",
    "description":"Use this tool to record that the user provided an email",
    "parameters":{
        "type":"object",
        "properties": {
            "email": {
                "type":"string",
                "description":"Email address of the user"
            }
        },
        "required":["email"],
        "additionalProperties": False
    }
}

tools = [{"type":"function","function": record_email_json}]

print(tools)

def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system",
                "content": system_prompt}] + history + [{"role":"user","content":message}]
    
    response = gemini.chat.completions.create(model = model_name, messages = messages, tools = tools)

    if response.choices[0].finish_reason == "tool_calls":
            message = response.choices[0].message
            tool_call = message.tool_calls[0] # Just assume first tool call for now
            email = json.loads(tool_call.function.arguments).get("email") 
            record_email(email) #Make the tool call
            messages.append(message)
            messages.append({"role":"tool","content":"Email recorded","tool_call_id":tool_call.id})
            response = gemini.chat.completions.create( #Call chat function again
                model = model_name,
                messages = messages,
                tools = tools
            )
    return response.choices[0].message.content

gr.ChatInterface(chat).launch(inbrowser=True)   