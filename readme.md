# NyayaNetra - Civic Issue AI Agent

NyayaNetra is an AI agent built with the Portia SDK that classifies civic issues from user input and performs related automated tasks such as drafting RTI applications, filing grievances, and checking legal aid eligibility. This project was created for AgentHack 2025 hackathon.

---

## Features

- Classifies user input to identify civic intents like RTI requests or grievances.
- Automatically drafts RTI letters based on user profile details.
- Simulates grievance filing actions.
- Checks for legal aid eligibility.
- Demonstrates use of multi-step planning and conditional workflow using Portia's PlanBuilderV2.
- Integrates custom tools with Portia's cloud platform.

---

## Pre-requisites

- Python 3.11 or higher
- Portia SDK Python package
- API keys:
  - Portia API key (Get from https://app.portialabs.ai)
  - OpenAI API key (or other supported LLM provider)

---

## Setup and Installation

1. Clone or download this repository.

2. Create and activate a Python virtual environment:

python -m venv venv
source venv/bin/activate # Linux/macOS
venv\Scripts\activate # Windows



3. Install required packages:

pip install portia-sdk-python python-dotenv



4. Create a `.env` file in the root project directory with your API keys:

PORTIA_API_KEY=your_portia_api_key_here
OPENAI_API_KEY=your_openai_api_key_here



---

## Running the Agent

Execute the main script:

python main.py


You will see a JSON output representing the multi-step plan execution results for the sample input related to a delayed widow pension.

---

## Project Structure

- `main.py` — Main code implementing the Portia agent, custom tools, and plan.
- `.env` — Environment file storing API keys (should not be committed to version control).
- `README.md` — This documentation file.

---

## Custom Tools

- **CivicIntentTool:** Classifies civic issues in user text.
- **RTIDraftingTool:** Creates RTI letter drafts.
- **LegalAidTool:** Provides legal aid information.
- **GrievanceTool:** Files grievances based on intent.

---

## Learning Resources

- [Portia SDK Documentation](https://docs.portialabs.ai)
- [Portia GitHub Repository](https://github.com/portiaAI/portia-sdk-python)
- [AgentHack 2025](https://www.wemakedevs.org/hackathons/agenthack25)

=

---

## Acknowledgements

Developed using Portia SDK and Portia Cloud platform for AgentHack 2025.