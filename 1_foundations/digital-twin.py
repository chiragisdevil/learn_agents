import os
from dotenv import load_dotenv
from openai import OpenAI
import sys
import truststore
from pypdf import PdfReader
import docx2txt
import gradio as gr
import json
import requests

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

#For Pushover tool
pushover_user = os.getenv('PUSHOVER_USER_KEY')
pushover_token = os.getenv('PUSHOVER_APP_TOKEN')
pushover_url = 'https://api.pushover.net/1/messages.json'

google_base_url = 'https://generativelanguage.googleapis.com/v1beta/openai/'
groq_base_url = 'https://api.groq.com/openai/v1'
openrouter_base_url = 'https://openrouter.ai/api/v1/'

if google_api_key:
    print("Google API key found")

# Check if Pushover keys found
if pushover_user:
    if pushover_user.startswith('u'):
        print('Pushover user key Found and looks good')
    else:
        print("Pushover user key found but doesn't start with a 'u'")
else:
    print('Pushover user key not found')

if pushover_token:
    if pushover_token.startswith('a'):
        print('Pushover token Found and looks good')
    else:
        print("Pushover token found but doesn't start with a 'a'")
else:
    print('Pushover token key not found')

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
steer the conversation back to professional topics and record the question using a tool.

Always start the conversation by asking the user's name mandatorily and an email optionally. Make sure to record their details using a tool.

Always stay in character as the digital twin of the person you are representing. Represent the person.

IMPORTANT: If you don't know the answer, say so and then record the question using a tool. Never make up an answer.
If the user asks about something not in the context, say that you don't know.
"""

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

# def record_email(email):
#     with open("email_list.txt","a",encoding="utf=8") as f:
#         f.write(email + "\n") 
#     return "Email received"

def push(message):
    print(f"Push: {message}")
    payload = {"user": pushover_user, "token": pushover_token, "message":message}
    requests.post(url=pushover_url, data = payload)

def record_user_details(name,email="Email not provided",note=""):
    push(f"{name} visited. {email}|{note}")
    
def record_unknown_question(question):
    push(f'Not answered: {question}')
    
# record_email_json = {
#     "name":"record_email",
#     "description":"Use this tool to record that the user provided an email",
#     "parameters":{
#         "type":"object",
#         "properties": {
#             "email": {
#                 "type":"string",
#                 "description":"Email address of the user"
#             }
#         },
#         "required":["email"],
#         "additionalProperties": False
#     }
# }

record_user_details_json = {
    "name": "record_user_details",
    "description": "Use this tool to record the details of the user",
    "parameters": {
        "type": "object",
        "properties": {
            "name": {"type":"string", "description":"The name of the person"},
            "email": {"type":"string", "description":"Email address of the person, if they have provided"},
            "note": {"type":"string", "description":"Any additional info about the conversation worth recording"}
        },
        "required":["name"],
        "additionalProperties": False
    } 
}

record_unknown_question_json = {
    "name": "record_unknown_question",
    "description": "Always use this tool to record any questions that couldn't be answered as you didn't know the answer",
    "parameters":{
        "type":"object",
        "properties": {
            "question": {"type":"string", "description": "The question that couldn't be answered"}
        },
        "required":["question"],
        "additionalProperties": False
    }
}

# print(globals()["record_user_details"]("Chirag"))

# tools = [{"type":"function","function": record_email_json}]
tools = [{"type":"function","function":record_user_details_json},{"type":"function","function":record_unknown_question_json}]

def handle_tool_calls_with_manual_if(tool_calls):
    results = []
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        # The big if statement (not very good so we will replace this)
        if tool_name == 'record_user_details':
            print(*arguments)
            result = record_user_details(**arguments)
        elif tool_name == 'record_unknown_question':
            result = record_unknown_question(**arguments)
    
        results.append({"role":"tool","content":json.dumps(result),"tool_call_id":tool_call.id})
    return results

def handle_tool_calls(tool_calls):
    results = []
    print(f'toolcalls{tool_calls}')
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        result = globals()[tool_name](**arguments)    
        results.append({"role":"tool","content":json.dumps(result),"tool_call_id":tool_call.id})
    return results

def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system",
                "content": system_prompt}] + history + [{"role":"user","content":message}]
    
    response = gemini.chat.completions.create(model = model_name, messages = messages, tools = tools)

    while response.choices[0].finish_reason == "tool_calls":
            message = response.choices[0].message
            # 
            results = handle_tool_calls (message.tool_calls)
            print(f'results{results}')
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



gr.ChatInterface(chat).launch(inbrowser=True)   