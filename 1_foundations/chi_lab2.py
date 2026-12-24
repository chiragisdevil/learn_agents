import os
from dotenv import load_dotenv
from openai import OpenAI
import sys
import truststore

# Avast (and similar HTTPS scanners) set SSLKEYLOGFILE to a named pipe.
# uv-managed Python on Windows then aborts with: OPENSSL_Uplink: no OPENSSL_Applink
if sys.platform == "win32":
    os.environ.pop("SSLKEYLOGFILE", None)

# Use Windows cert store so Avast's HTTPS-scan certificate is trusted
truststore.inject_into_ssl()

load_dotenv(override=True)

google_api_key = os.getenv('GOOGLE_API_KEY')
gemini_api_key = os.getenv('GEMINI_API_KEY')
groq_api_key = os.getenv('GROQ_API_KEY')
openrouter_api_key = os.getenv('OPENROUTER_API_KEY')

google_base_url = 'https://generativelanguage.googleapis.com/v1beta/openai/'
groq_base_url = 'https://api.groq.com/openai/v1'
openrouter_base_url = 'https://openrouter.ai/api/v1/'

if google_api_key:
    print("Google API key found")
if gemini_api_key:
    print("Gemini API key found")
if groq_api_key:
    print("Groq API key found")
if openrouter_api_key:
    print("openrouter API key found")

gemini = OpenAI(
    base_url = google_base_url,
    api_key = gemini_api_key
)

groq = OpenAI(
    base_url = groq_base_url,
    api_key = groq_api_key
)

openrouter = OpenAI(
    base_url = openrouter_base_url,
    api_key = openrouter_api_key
)

request = """
Please come up with a challenging, nuanced question with a succinct answer,
that I can ask a number of LLMs to evaluate their intelligence.
Not a mathematical puzzle, but more of a thought-provoking question that requires intelligent 
insight. Include in your question that the answer must be short.
"""
request += "Answer only with the question, no explanation."
messages = [{"role": "user", "content": request}]

response = openrouter.chat.completions.create(
    model = 'openrouter/free',
    messages = messages
)

question = response.choices[0].message.content
print(question)
messages = [{"role": "user", "content": question}]

competitors = []
answers = []

def add_competitor(model_name, answer):
    competitors.append(model_name)
    answers.append(answer)
    print(f"Competitor {model_name} added with answer: {answer}")

model_name = "gemini-flash-lite-latest"
response = gemini.chat.completions.create(
    model = model_name,
    messages = messages
)
answer = response.choices[0].message.content
add_competitor(model_name, answer)

model_name = "openai/gpt-oss-safeguard-20b"
response = groq.chat.completions.create(
    model = model_name,
    messages = messages
)
answer = response.choices[0].message.content
add_competitor(model_name, answer)

model_name = "openrouter/free"
response = openrouter.chat.completions.create(
    model = model_name,
    messages = messages
)
answer = response.choices[0].message.content
add_competitor(model_name, answer)

print(competitors)
print(answers)

judge_input = ""
for i, model_name in enumerate(competitors):
    judge_input += f"Competition {i} gave response {answers[i]}"
    
judge = f"""You are a judge of intelligence. You are given a question and a number of 
responses to the question.
You need to judge the intelligence of the responses and determine the most intelligent response.
The question is: {question}
The responses are: {judge_input}
Return the most intelligent response. Answer only with the competitor name.
"""
messages = [{"role": "user", "content": judge}]
response = openrouter.chat.completions.create(
    model = 'openrouter/free',
    messages = messages
)
winner = response.choices[0].message.content
print(winner)

# question = [{
#     "role":"user",
#     "content": "Who is the last football world cup winner? Answer with the country name only"
# }]


# response1 = gemini.chat.completions.create(
#     model = "gemini-flash-lite-latest",
#     messages = question
# )

# winner1 = response1.choices[0].message.content
# print(winner1)

# response2 = groq.chat.completions.create(
#     model = 'openai/gpt-oss-safeguard-20b',
#     messages = question
# )

# winner2 = response2.choices[0].message.content
# print(winner2)

# response3 = openrouter.chat.completions.create(
#     model = 'openrouter/free',
#     messages = question
# )

# winner3 = response3.choices[0].message.content
# print(winner3)
    