import os
import requests
import json

#For Pushover tool
pushover_user = os.getenv('PUSHOVER_USER_KEY')
pushover_token = os.getenv('PUSHOVER_APP_TOKEN')
pushover_url = 'https://api.pushover.net/1/messages.json'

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

def push(message):
    # print(f"Push: {message}")
    payload = {"user": pushover_user, "token": pushover_token, "message":message}
    requests.post(url=pushover_url, data = payload)

def record_user_details(name,email="Email not provided",note=""):
    push(f"{name} visited. {email}|{note}")
    return f'recorded {name}|{email}|{note}'
    
def record_unknown_question(question):
    push(f'Not answered: {question}')
    return f'Not answered: {question}'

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

tools = [{"type":"function","function":record_user_details_json},{"type":"function","function":record_unknown_question_json}]
tool_map = {
    "record_user_details":record_user_details,
    "record_unknown_question":record_unknown_question
}
def handle_tool_calls_with_manual_if(tool_calls):
    results = []
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        # The big if statement (not very good so we will replace this)
        if tool_name == 'record_user_details':
            print(**arguments)
            result = record_user_details(**arguments)
        elif tool_name == 'record_unknown_question':
            result = record_unknown_question(**arguments)
    
        results.append({"role":"tool","content":json.dumps(result),"tool_call_id":tool_call.id})
    return results

def handle_tool_calls(tool_calls):
    results = []
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        tool = tool_map.get(tool_name)
        result = tool(**arguments)    # Not very safe as LLM could use globals to make any tool call
        results.append({"role":"tool","content":json.dumps(result),"tool_call_id":tool_call.id})
    return results

# def record_email(email):
#     with open("email_list.txt","a",encoding="utf=8") as f:
#         f.write(email + "\n") 
#     return "Email received"
    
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