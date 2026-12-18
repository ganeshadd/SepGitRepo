from autogen import UserProxyAgent,AssistantAgent

import os

os.environ["OPENAI_API_KEY"]= "Your API Key"

config_list =[
    {"model":"gpt-4o-mini",
     "api_key":os.environ["OPENAI_API_KEY"],
     "temperature":0.1
     }
]

assistant= AssistantAgent(
    name="assistant",
    llm_config={"config_list":config_list}
)

user_proxy=UserProxyAgent(
    name="user",
    llm_config={"config_list":config_list},
    code_execution_config=False
)

user_proxy.initiate_chat(
    assistant,
    message='Analyze an Idea and bring upan execution plan for launching electric vehicle by Tesla ,do competitor analysis '
)