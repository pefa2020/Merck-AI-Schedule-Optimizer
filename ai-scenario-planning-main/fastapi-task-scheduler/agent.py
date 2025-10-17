import json
import os
import spacy
import holidays
from datetime import datetime, timedelta
from langchain_google_genai import GoogleGenerativeAI
from langchain.output_parsers import StructuredOutputParser, ResponseSchema
import re

# Load API key
os.environ["GOOGLE_API_KEY"] = "AIzaSyBYz9ej7xq2ZPb8tsn5IMFNrPY9LwqC0oI"

# Load spaCy for Named Entity Recognition (NER)
nlp = spacy.load("en_core_web_sm")

# Load US holidays (can be modified for other countries)
us_holidays = holidays.US()

# Initialize Gemini model
gemini_llm = GoogleGenerativeAI(model="gemini-2.0-flash")

def parse_datetime(date_str):
    """Parses ISO 8601 format with milliseconds and timezone info."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S.%f%z")
    except ValueError:
        return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S%z")

def adjust_to_business_day(date):
    """Adjusts a date to skip weekends and US holidays."""
    while date.weekday() >= 5 or date.date() in us_holidays:  # 5 = Saturday, 6 = Sunday
        date += timedelta(days=1)
    return date

def extract_entities(query, tasks):
    """Extracts named entities from the user query."""
    doc = nlp(query)
    entities = {ent.label_: ent.text for ent in doc.ents}

    # Ensure task names are recognized even if spaCy misses them
    for task in tasks:
        if any(word.lower() in task["task_name"].lower() for word in query.split()):
            entities["TASK"] = task["task_name"]
            break  # Stop after first match

    return entities

def find_task_details(task_name, tasks):
    """Finds a task in the JSON based on a partial name match."""
    for task in tasks:
        if task_name.lower().strip() in task["task_name"].lower().strip():
            return task
    return None

def calculate_new_date(task, delay_days):
    """Calculates new start and finish dates, considering business days."""
    if task and task["start"] != "NA":
        new_start = parse_datetime(task["start"]) + timedelta(days=delay_days)
        new_finish = parse_datetime(task["finish"]) + timedelta(days=delay_days)

        # Adjust for weekends & holidays
        new_start = adjust_to_business_day(new_start)
        new_finish = adjust_to_business_day(new_finish)

        return new_start.strftime("%Y-%m-%d %H:%M:%S"), new_finish.strftime("%Y-%m-%d %H:%M:%S")
    return "NA", "NA"

def find_successor_tasks(component_id, tasks):
    """Finds all tasks dependent on a given task."""
    return [task for task in tasks if str(component_id) in str(task["predecessors"])]

def update_successor_tasks(task, tasks, delay_days):
    """Recursively updates dependent tasks due to delays."""
    updated_tasks = []
    successors = find_successor_tasks(task["component_id"], tasks)

    for successor in successors:
        new_start, new_finish = calculate_new_date(successor, delay_days)
        successor["start"], successor["finish"] = new_start, new_finish
        updated_tasks.append(successor)

        # Recursively update further dependencies
        updated_tasks.extend(update_successor_tasks(successor, tasks, delay_days))

    return updated_tasks

response_schemas = [
    ResponseSchema(name="answer", description="The AI's response to the user's question"),
    ResponseSchema(name="confidence", description="Confidence level (0-100)"),
    ResponseSchema(name="affected_tasks", description="List of tasks affected by the change")
]

parser = StructuredOutputParser.from_response_schemas(response_schemas)

def extract_info(query, json_data):
    """Processes the user query and updates task schedule accordingly."""
    tasks = json_data.get("tasks", [])
    
    if not tasks:
        return {"answer": "No tasks found in JSON.", "confidence": 0, "affected_tasks": []}

    extracted_entities = extract_entities(query, tasks)
    task_name = extracted_entities.get("TASK")
    delay_days = int(extracted_entities.get("DATE", "0").split()[0]) if "DATE" in extracted_entities else 0

    us_holidays_list = {str(date): name for date, name in us_holidays.items()}
    holidays_json = json.dumps(us_holidays_list, indent=2)

    holiday_message = ""
    for task in tasks:
        try:
            task_start_date = parse_datetime(task["start"]).date()
            if task_start_date in us_holidays:
                holiday_name = us_holidays[task_start_date]
                holiday_message += f" The task '{task['task_name']}' starts on a US holiday: {holiday_name} ({task_start_date})."
        except Exception as e:
            print(f"Error processing date for task {task['task_name']}: {e}")

    if task_name:
        task_details = find_task_details(task_name, tasks)
        if not task_details:
            return {"answer": "Task not found.", "confidence": 50, "affected_tasks": []}

        if "delay" in query.lower():
            new_start, new_finish = calculate_new_date(task_details, delay_days)
            task_details["start"], task_details["finish"] = new_start, new_finish

            affected_tasks = update_successor_tasks(task_details, tasks, delay_days)

            response_text = f"If '{task_details['task_name']}' is delayed by {delay_days} business days, it will start on {new_start} and finish on {new_finish}.{holiday_message}"
            if affected_tasks:
                response_text += f" The following tasks will also be affected: {', '.join([task['task_name'] for task in affected_tasks])}."
        else:
            response_text = f"The task '{task_details['task_name']}' starts on {task_details['start']} and finishes on {task_details['finish']}.{holiday_message}"

        prompt = f"""
        You are an AI assistant helping with project planning.
        Below is the project data in JSON format:

        {json.dumps(tasks, indent=2)}

        The user has asked: "{query}"

        You also have access to a list of official US holidays:
        {holidays_json}

        Cross-reference the task start dates with the list of US holidays.
        If a task starts on a US holiday, explicitly mention the holiday name and date in your response.

        Your response MUST be a VALID JSON object following this format:
        {{
            "answer": "Your response here",
            "confidence": 90,
            "affected_tasks": ["Task 1", "Task 2"]
        }}

        Do NOT include any extra text outside the JSON response.
        """

        response = gemini_llm.invoke(prompt)
        print("Raw Gemini Response:", response)

        try:
            parsed_output = response if isinstance(response, dict) else json.loads(re.sub(r"```json|```", "", response).strip())
        except json.JSONDecodeError:
            return {"answer": "Error parsing AI response.", "confidence": 0, "affected_tasks": []}

        return parsed_output
    else:
        return {"answer": "I could not determine the task. Please provide more details.", "confidence": 40, "affected_tasks": []}
