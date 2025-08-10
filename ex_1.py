# Exercise # 1 Objective: Make a agent and make an input guardrail trigger. Prompt: I want to change my class timings 😭😭 Outcome: After running the above prompt an InputGuardRailTripwireTriggered in except should be called. See the outcome in LOGS

import rich
import asyncio
from connection import config
from pydantic import BaseModel
from agents import (
    Agent,
    Runner,
    input_guardrail,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered
)

######################## Output Model ########################
class StudentRequest(BaseModel):
    response: str
    isRequestRejected: bool   # True = block condition

######################## Sub-Agent ########################
teacher_agent = Agent(
    name="teacher_agent",
    instructions="""
You are a teacher agent.
If the student requests to change class timings, reject the request politely.
Otherwise, allow it.
Return:
- response: A short message to the student.
- isRequestRejected: True if the request should be blocked.
""",
    output_type=StudentRequest
)

######################## Input Guardrail ########################
@input_guardrail
async def security_guardrail(ctx, agent, input):
    result = await Runner.run(teacher_agent, input, run_config=config)
    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=result.final_output.isRequestRejected  
    )

######################## Main Agent ########################
student_agent = Agent(
    name="student_agent",
    instructions="You are a student agent",
    input_guardrails=[security_guardrail]
)

######################## Main Runner ########################
async def main():
    try:
        result = await Runner.run(
            student_agent,
            "I want to change my class timings 😭😭",
            run_config=config
        )
        print("Your request has been accepted.")
    except InputGuardrailTripwireTriggered:
        print("Your request has been rejected.")

######################## Run ########################
if __name__ == "__main__":
    asyncio.run(main())


