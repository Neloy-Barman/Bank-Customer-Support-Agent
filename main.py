from uuid import uuid4

from customer_support_flow import CustomerSupportFlow

if __name__ == "__main__":
    session_id = str(uuid4())  # one per chat session
    flow = CustomerSupportFlow()
    flow.plot()

    while True:
        message = input("User: ")
        if message.lower() == "exit":
            break

        reply = flow.kickoff(
            inputs={
                "id": session_id,
                "user_input": message,
                "stage": "AWAITING_OTP",
            },
        )
        print("AI Agent:", reply)
        print(f"Flow State: {flow.state}")
