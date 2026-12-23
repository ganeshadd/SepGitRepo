from crewai import Agent,Process,Task,Crew
#from openai import OpenAI
import os

os.environ["OPENAI_API_KEY"]= "Your API Key"



#Step 1:Research Agent
researcher =Agent(
    role="Market Researcher",
    goal="Find out the top competitors of Tesla",
    backstory="Expert in EV market analysis with 10 years of experirence",
    llm="gpt-6-luna",
    verbose=True
)

#Step 2:Analysis Agent
analyst=Agent(
    role="Business Analyst",
    goal="Analyze the strenghts and weakness",
    backstory="Strategy consultant with focus on competetive analysis in Automonbile sector",
    llm="gpt-4o-mini",
    verbose=True

)
#Step 3:Summarizer Agent
summarizer=Agent(
    role="Report Writer",
    goal="Create a comprehensive report on the competitive automotive lanscape",
    backstory="professiona; business writer with expereince in compiling complex information into clear insisghts",
    llm="gpt-4o-mini",
    verbose=True

)

# Created Task for Agent
Researcher_task =Task(
    description="Identify tesla competitors",
    expected_output="""
    competitors list and their vehicle list
""",
agent=researcher

)
#
# TASK 2
Analyst_task =Task(
    description="Analyze the copetitors identified by researcher task also evaluate their potential strenghs and weakness",
    expected_output="""
    competitors comparison with strengths and weakness
""",
agent=analyst,
context=[Researcher_task]

)

# TASK 3
Writer_task =Task(
    description="Prepare a professional buisness report on Tesla's competitors,Clearly identify the limmitations based on avaiable models",
    expected_output="""
    Compile a structured business report suitable for management audience
""",
agent=summarizer,
context=[Researcher_task,Analyst_task]

)

crew =Crew(
    agents=[researcher,analyst,summarizer],
    tasks=[Researcher_task,Analyst_task,Writer_task],
    process=Process.sequential,
    verbose=True
)

result= crew.kickoff()
print(result)




