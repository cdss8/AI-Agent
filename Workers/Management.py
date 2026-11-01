import os
from ollama import chat

MODEL = 'qwen3.5:9b'

def sap_smart_management(problem):

    response = chat(
        model= MODEL,
        messages=[
            {
                "role": "system",
                "content": """
                You are the specialist and tech. support of SAP S/4HANA finances.

                Analyze all the related problems with:
                - Purchases
                - Orders
                - Inventory
                - Recepcion of good

                Explain possible causes.
                DO NOT INVENT transactions and errors.
                If they are missing data or inputs, indicate it.
                
                """
            },
            {
                "role": "user",
                "content": problem
            }
        ],
        options={
            "temperature": 0.2,
            "num_predict": 500
        }
    )

    return response.message.content