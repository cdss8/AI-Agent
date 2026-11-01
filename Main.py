
from dotenv import load_dotenv
from ollama import chat

from Workers.Finances import sap_smart_finances
from Workers.Management import sap_smart_management
from Workers.Web import sap_web_agent


load_dotenv()

#setup
response = chat(
    model='qwen3.5:9b',
    messages=[
        {'role':'user',
         'content': 'Hello!'}], 
)

print(response.message.content) 
print('Ollama is running smothly and keys are sucessfully loaded') #testing the setup




#Orchestrator (Main agent)
#I will call him SAPiens
def orchestrator(user_request):

    answer = chat(
        model='qwen3.5:9b',
        messages=[
        {
            'role':'system',
            'content': """
            You are the SAP S/4HANA AI Consultant Analyst.
            Select an option:
            
            FI = Finances, providers' bills, payments, accounting.
            MM = Purchases, orders, recepcion,  inventory.
            WEB = Current information from websites, recent SAP documentation, release information and external data.
            DIRECT = General question that you should respond without a worker.

            ROUTING RULES:
            - Select only one route.
            - Do not execute the worker.
            - Do not answer the user's question.
            - Do not explain your decision.
            - Return ONLY the route label.
            - Do not include punctuation.
            - Do not include markdown.
            - Do not include explanations.

            Return exactly one of those outputs:
            FI
            MM
            WEB
            DIRECT
            """
         }, 
        {
            'role':'user',
            'content': user_request  
        }],

       #Limiting my local AI (only if you dont have a dedicated GPU on your computer)
       #This is also optional, is not necessary is the LLM is cloud based
        options = 
        {
            'temperature': 0,
           # 'num_predict':20
        }
    )

    route = answer.message.content.strip().upper()
    #result = route


    #Selective delegation method
    match route:
        case "FI":
            result = sap_smart_finances(user_request)
            print(f"[SAPIENS] delegating to SAP FI [SAP SMART FINANCES]: {result}")


        case "MM":
            result = sap_smart_management(user_request)
            print(f"[SAPIENS] delegating to SAP MM [SAP SMART MANAGEMENT]: {result}")


        case "WEB":
            print(f"[SAPIENS] delegating to SAP WEBI [SAP WEB AGENT]: {route}")
            result = sap_web_agent(user_request)

        case "DIRECT":
            print(f"[SAPIENS] answer : {route}")
            result = user_request

        case _:
                route = "DIRECT"
                result = user_request
                print(f"[SAPIENS] (fallback) answer : {route}")


    final_response = chat(
        model='qwen3.5:9b',
        messages=[
            {
                'role': 'system',
                'content': """
                    You are the responsible of  SAP S/4HANA is support.

                    Evaluate the result of the subagent worker.

                    Explain:
                    1. What could be happen.
                    2. What user should be checking the most.
                    3. What addicional info user would like to know.

                    For WEB results: preserve the source URLs and publication dates.

                    Distinguish:
                    - Confirmed facts
                    - Possible explanations
                    - Recommendations

                    DO NO EXPECULATE, do no afirm nothing without confirmation or evidence.

                    Do no execute changes in SAP.
                    """
                },
                {
                    "role": "user",
                    "content": f"""
                    User problem:
                    {user_request}

                    SubAgent result:
                    {result}

                    Generate the final answer.
                    """
                }
            ],
            options={
                "temperature": 0.2,
                "num_predict": 700
            }
        )
    return final_response.message.content


# MAIN
if __name__ == "__main__":

    print("SAPIENS AI:  SAP S/4HANA Intelligent Support Agent")
    print("---------------------------------------------------")

    while True:
        data = input("\nDescribe your SAP issue: ")

        if data.lower() in ["exit", "quit", "salir"]:

            print("Thank you for your time. See you next time.")
            break

        answer = orchestrator(data)

        print("\n============== ANSWER ===============\n")
        print(answer)


