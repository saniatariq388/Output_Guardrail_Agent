
from dotenv import load_dotenv
from agents import Agent, Runner,output_guardrail,RunContextWrapper, GuardrailFunctionOutput, OutputGuardrailTripwireTriggered, enable_verbose_stdout_logging
from pydantic import BaseModel, Field
import rich

#-----------------
load_dotenv()
enable_verbose_stdout_logging()
#-----------------
class President_Check_Class(BaseModel):
    is_president: bool =Field(description="Insert True if the user is asking aobout president")
#-----------------
@output_guardrail
async def president_check(ctx: RunContextWrapper, agent: Agent, output: any)-> GuardrailFunctionOutput:

    guardrail_result = await Runner.run(guardrail_agent, output, context=ctx)

    return GuardrailFunctionOutput(
        output_info= guardrail_result.final_output,
        tripwire_triggered= guardrail_result.final_output.is_president
    )
#-----------------
guardrail_agent = Agent(
    name="guardrail_agent",
    instructions="always check if user asking about president or not",
    model="gpt-4.1-mini",
    output_type=President_Check_Class
)
#-----------------
sec_agent = Agent(
    name="sec_agent",
    instructions="if the user asking about president also tell him additionally about prime minister",
    model="gpt-4.1-mini",
    output_guardrails=[president_check]
)

#-----------------
agent = Agent(
    name="main_agent",
    instructions="you are a helpful agent",
    model="gpt-4.1-mini",
    output_guardrails=[president_check],
    handoffs=[sec_agent]
)
#--------------
try:
    # result = Runner.run_sync(agent, input="hi, who was the president of pakistan in 2022")
    result = Runner.run_sync(agent, input="hi, who was the president of pakistan in 2022. call sec_agent")
    rich.print(result.final_output)
except OutputGuardrailTripwireTriggered as e:
    rich.print("❌", e)    