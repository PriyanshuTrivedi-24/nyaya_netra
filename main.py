from dotenv import load_dotenv
load_dotenv()

import os
import json
from pydantic import BaseModel, Field
from portia import Portia, Config, DefaultToolRegistry, PlanBuilderV2, Input
from portia.tool import Tool, ToolRunContext

# --- 1. Get Portia API Key from environment ---
PORTIA_API_KEY = os.getenv("PORTIA_API_KEY")
if not PORTIA_API_KEY:
    raise ValueError("PORTIA_API_KEY environment variable not set!")

# --- 2. Define Pydantic Schemas ---
class IntentResult(BaseModel):
    intent: list[str]
    details: str
    legal_aid_relevant: bool

class RTIResult(BaseModel):
    status: str
    output: str

class LegalAidResult(BaseModel):
    status: str
    output: str

class GrievanceResult(BaseModel):
    status: str
    output: str

# --- 3. Define Custom Tools ---
class CivicIntentTool(Tool[str]):
    id = "civic_intent_tool"
    name = "Civic Intent Tool"
    description = "Classifies civic issues from user input."

    def run(self, context: ToolRunContext, input_text: str) -> dict:
        return {
            "intent": ["RTI", "grievance"],
            "details": input_text,
            "legal_aid_relevant": True
        }

class RTIDraftingTool(Tool[dict]):
    id = "rti_drafting_tool"
    name = "RTI Drafting Tool"
    description = "Generates RTI drafts."

    def run(self, context: ToolRunContext, intent: dict, user_profile: dict) -> dict:
        template = """
To,
The Public Information Officer,
{location} PDS Office,

Subject: Application under Section 6 of RTI Act, 2005 regarding delayed widow pension.

1. Full Name of Applicant: [User Name]
2. Address: [User Address]
3. Particulars of Information:
   i. Subject: Delay in widow pension for past 6 months.
   ii. Period: [Last 6 months].
   iii. Description: Provide status of my application, reasons for delay, actions taken, and expected disbursement date.
4. Information required by: Post/Email.
5. Mode: Speed Post.

Place: {location}
Date: [Date]
Signature: [User]
"""
        draft = template.format(location=user_profile["location"])
        return {"status": "success", "output": draft}

class LegalAidTool(Tool[dict]):
    id = "legal_aid_tool"
    name = "Legal Aid Tool"
    description = "Checks legal aid eligibility."

    def run(self, context: ToolRunContext, user_profile: dict) -> dict:
        return {
            "status": "success",
            "output": f"Legal aid info for {user_profile['location']}"
        }

class GrievanceTool(Tool[dict]):
    id = "grievance_tool"
    name = "Grievance Tool"
    description = "Files grievances."

    def run(self, context: ToolRunContext, intent: dict, location: str) -> dict:
        return {
            "status": "success",
            "output": f"Grievance filed for {intent['details']} in {location}"
        }

# --- 4. Initialize Portia with Cloud Tools ---
config = Config.from_default(
    storage_type="cloud",  # Use Portia Cloud
    debug=True,
)

tool_registry = DefaultToolRegistry(config)
tool_registry.register_tool(CivicIntentTool())
tool_registry.register_tool(RTIDraftingTool())
tool_registry.register_tool(LegalAidTool())
tool_registry.register_tool(GrievanceTool())

portia = Portia(config=config, tools=tool_registry)

# --- 5. Define the Plan with Conditional Steps ---
def nyaya_netra(input_text: str, user_profile: dict, language: str = "hi"):
    plan = (
        PlanBuilderV2("Process civic issue")
        .input(name="input_text", description="User input text", default_value=input_text)
        .input(name="user_profile", description="User profile", default_value=user_profile)
        .input(name="language", description="Target language", default_value=language)
        .invoke_tool_step(
            step_name="classify_intent",
            tool="civic_intent_tool",
            args={"input_text": Input("input_text")},
            output_schema=IntentResult,
        )
        .if_(
            condition=lambda: "RTI" in Input("classify_intent").intent,
            true_branch=(
                PlanBuilderV2()
                .invoke_tool_step(
                    step_name="draft_rti",
                    tool="rti_drafting_tool",
                    args={
                        "intent": Input("classify_intent"),
                        "user_profile": Input("user_profile"),
                    },
                    output_schema=RTIResult,
                )
            )
        )
        .if_(
            condition=lambda: "grievance" in Input("classify_intent").intent,
            true_branch=(
                PlanBuilderV2()
                .invoke_tool_step(
                    step_name="file_grievance",
                    tool="grievance_tool",
                    args={
                        "intent": Input("classify_intent"),
                        "location": Input("user_profile").get("location"),
                    },
                    output_schema=GrievanceResult,
                )
            )
        )
        .if_(
            condition=lambda: Input("classify_intent").legal_aid_relevant,
            true_branch=(
                PlanBuilderV2()
                .invoke_tool_step(
                    step_name="check_legal_aid",
                    tool="legal_aid_tool",
                    args={"user_profile": Input("user_profile")},
                    output_schema=LegalAidResult,
                )
            )
        )
    )
    plan_run = portia.run_plan(plan)
    return plan_run.outputs

# --- 6. Sample Execution ---
if __name__ == "__main__":
    user_input = "मेरी विधवा पेंशन पिछले 6 महीने से नहीं आई है।"
    user_profile = {
        "location": "Delhi",
        "income": 50000,
        "caste": "General",
        "gender": "Female"
    }

    result = nyaya_netra(user_input, user_profile, language="hi")
    print(json.dumps(result, indent=2, ensure_ascii=False))
