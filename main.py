from uuid import uuid4

from customer_support_flow import CustomerSupportFlow

if __name__ == "__main__":
    session_id = str(uuid4())  # one per chat session

    while True:
        message = input("User: ")
        if message.lower() == "exit":
            break

        flow = CustomerSupportFlow()
        reply = flow.kickoff(
            inputs={
                "id": session_id,
                "user_input": message,
            },
        )
        print("AI Agent:", reply)
