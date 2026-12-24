# import os
import os
from dotenv import load_dotenv
from openai import OpenAI
import sys

# Avast (and similar HTTPS scanners) set SSLKEYLOGFILE to a named pipe.
# uv-managed Python on Windows then aborts with: OPENSSL_Uplink: no OPENSSL_Applink
if sys.platform == "win32":
    os.environ.pop("SSLKEYLOGFILE", None)

import truststore
# from dotenv import load_dotenv
# from openai import OpenAI

# Use Windows cert store so Avast's HTTPS-scan certificate is trusted
truststore.inject_into_ssl()

# load_dotenv(override=True)
# GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

# google_api_key = os.getenv('GOOGLE_API_KEY')

# if google_api_key:
#     print(f"Google API Key exists and begins {google_api_key[:8]}")
# else:
#     print("Google API Key not set - please head to the troubleshooting guide in the setup folder")

# gemini = OpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)
# response = gemini.chat.completions.create(
#     model="gemini-3.1-flash-lite",
#     messages=[
#         {"role": "user", "content": "What is the capital of France?"}
#     ]
# )
# print(response.choices[0].message.content)

# load_dotenv(override=True)
# google_api_key = os.getenv('GOOGLE_API_KEY')
# gemini_base_url = 'https://generativelanguage.googleapis.com/v1beta/openai/'

# if google_api_key:
# 	print("API Key exist")
# else:
# 	print("No API Key found")

# gemini = OpenAI(base_url = gemini_base_url, api_key = google_api_key)
# messages = [{"roles":"user", "content":"What is the capital of France?"}]

# print(gemini.chat.completions.create(
#     model = "gemini-2.5-flash",
#     messages = 
# ))

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override = True)

google_api_key = os.getenv('GOOGLE_API_KEY')
google_base_url = 'https://generativelanguage.googleapis.com/v1beta/openai/'
messages = [{"role":"user","content":"What is the capital of France?"}]
# messages=[
#         {"role": "user", "content": "What is the capital of France?"}
#     ]
gemini = OpenAI(base_url = google_base_url,api_key = google_api_key)

# response = gemini.chat.completions.create(
# 	model="gemini-3.1-flash-lite",	
# 	messages = messages
# )

# print(response.choices[0].message.content)

# question = "Pick a business area that might be worth exploring for Agentic AI in OSS telecommunications. Respond only with the business idea."
# messages = [{"role":"user","content":question}]

# gemini = OpenAI(base_url = google_base_url,api_key = google_api_key)

# # print(gemini.models.list())

# business_idea = gemini.chat.completions.create(
#     model="gemini-flash-lite-latest",
#     messages = messages
# ).choices[0].message.content

# print(business_idea)

# problem = f"Identify a pain point in the industry of {business_idea}. Something that would be good for an Agentic AI solution. Respond only with the pain point."

# messages = [{"role": "user", "content": problem}]

# business_pain_point = gemini.chat.completions.create(
#     model="gemini-flash-lite-latest",
#     messages = messages
# ).choices[0].message.content

# print(business_pain_point)

# #Building the Agentic AI Solution
# solution = f"Build an Agentic AI solution to the pain point of {business_pain_point} for the business area of {business_idea}. Respond only with the solution."

# messages = [{"role":"user","content":solution}]

# agentic_solution = gemini.chat.completions.create(
#     model="gemini-flash-lite-latest",
#     messages = messages
# ).choices[0].message.content

# print(agentic_solution)

message = [{"role":"user","content":"What is the population of India?"}]

response = gemini.chat.completions.create(
    model = "gemini-flash-lite-latest",
    messages = message
)

print(response.choices[0].message.content)
new_content = f"Is this information about India correct? Below is the content - {response}"
print(new_content)
new_message = [{"role":"user","content":new_content}]

response = gemini.chat.completions.create(
    model = "gemini-flash-lite-latest",
    messages = new_message
)

print(response.choices[0].message.content)