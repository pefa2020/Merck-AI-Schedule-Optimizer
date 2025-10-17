import json
import re
from datetime import datetime, timedelta
from date_handling import national_holidays_2023, national_holidays_2024, date_format

# Initialize ListNode class
class ListNode:
    def __init__(
        self,
        component_id=None,
        task_name=None,
        start=None,
        finish=None,
        actual_start=None,
        actual_finish=None,
        predecessors=None,
        successors=None,
        next=None,
        prev=None,
    ):
        self.prev = prev
        self.next = next
        self.component_id = component_id
        self.task_name = task_name
        self.start = start
        self.finish = finish
        self.actual_start = actual_start
        self.actual_finish = actual_finish
        self.predecessors = predecessors  # List of predecessor nodes
        self.successors = successors  # List of successor nodes


# populate arr of task nodes
def populate_arr_with_nodes(df_json_parsed):
    arr_of_task_nodes = []
    
    for item in df_json_parsed:
        print("This is an item in df_json_parsed")
        node = ListNode(
            component_id=item["component_id"], # item["Component ID"],
            task_name=item["task_name"],
            start=item["start"],
            finish=item["finish"],
            actual_start=item["actual_start"],
            actual_finish=item["actual_finish"],
            predecessors=item["predecessors"],
            successors=item["successors"]
        )
        arr_of_task_nodes.append(node)
    
    return arr_of_task_nodes

def parse_successor_ids(line):
    """
    Given a string representing a relation line, extract the task ids of the successors.
    This function searches for the pattern '-> [Task id=<number>' and returns a list of the task ids.
    """
    # The regex looks for '->' followed by optional spaces, then "[Task id=" and captures the digits.
    pattern = r'->\s*\[Task id=(\d+)'
    return re.findall(pattern, line)

# Preprocessing function
def populate_dependencies_of_arr(arr_of_task_nodes, df_json_parsed):
    # Regex pattern to match only numbers
    # pattern = r'^\d+'
    # Process predecessors and successors
    for node in arr_of_task_nodes:
        # Process predecessors
        if "predecessors" in df_json_parsed[node.component_id - 1]:  # Ensure key exists
            predecessor_ids = parse_successor_ids(node.predecessors)
            predecessor_nodes = []
            for id in predecessor_ids:
                predecessor_nodes.append(arr_of_task_nodes[int(id) - 1])
            
            node.predecessors = predecessor_nodes
            
            # print(f"Task {node.component_id} predecessors: {[n.component_id for n in node.predecessors]}")

        # Process successors
        if "successors" in df_json_parsed[node.component_id - 1]:  # Ensure key exists
            successor_ids = parse_successor_ids(node.successors)
            successor_nodes = []

            for id in successor_ids:
                successor_nodes.append(arr_of_task_nodes[int(id) - 1])
            
            node.successors = successor_nodes

            # print(f"Task {node.component_id} successors: {[n.component_id for n in node.successors]}")
    return

def calculate_duration(start_str, finish_str):
    start = datetime.strptime(start_str, date_format)
    finish = datetime.strptime(finish_str, date_format)
    return (finish - start).days


def isHoliday(date: datetime):
    # Convert to format "%a %m/%d/%y"
    converted_back = date.strftime(date_format)

    if converted_back in national_holidays_2023: # date.strftime(date_format)
        return True
    elif converted_back in national_holidays_2024: # date.strftime(date_format)
        return True
    else:
        return False

def push_forward(node: ListNode, offset, modified_nodes=None, visited=None):
    if modified_nodes is None:
        modified_nodes = []
    if visited is None:
        visited = set()

    if node.component_id in visited:
        return modified_nodes  # Prevent infinite loop in cyclic graphs

    visited.add(node.component_id)

    # Save original values
    original_start = node.start
    original_finish = node.finish

    # Calculate duration before shifting
    duration = calculate_duration(original_start, original_finish)

    # Add offset to start date
    new_start_date = datetime.strptime(original_start, date_format) + timedelta(days=offset)

    # Adjust start date to skip weekends/holidays
    while new_start_date.weekday() in [5, 6] or isHoliday(new_start_date):
        new_start_date += timedelta(days=1)

    # Set new end date = start + original duration
    new_end_date = new_start_date + timedelta(days=duration)

    # Adjust end date to skip weekends/holidays
    while new_end_date.weekday() in [5, 6] or isHoliday(new_end_date):
        new_end_date += timedelta(days=1)

    
    # check if it's a holiday
    # check if it's a weekend
    # move at least 1 day forward
    while (new_start_date.weekday() in [5,6] or isHoliday(new_start_date) ):
        # print("the first while")
        new_start_date = new_start_date + timedelta(days=1)
        # print(new_start_date) #

    while (new_end_date.weekday() in [5,6] or isHoliday(new_end_date) ):
        # print("the second while")
        # end_date = end_date + timedelta(days=1)
        new_end_date = new_end_date + timedelta(days=1)
        # print(new_end_date) #

    # Convert back to the original format if needed
    start_date = new_start_date.strftime(date_format)
    # Convert back to the original format if needed
    end_date = new_end_date.strftime(date_format)

    node.start = start_date
    node.finish = end_date

    # Append the change
    modified_nodes.append({
        "component_id": node.component_id,
        "name": node.task_name,
        "original_start": original_start,
        "original_finish": original_finish,
        "new_start": node.start,
        "new_finish": node.finish,
        "predecessors": [pred.component_id for pred in getattr(node, "predecessors", [])],
        "successors": [succ.component_id for succ in node.successors],
    })

    # Only move successors, since we are moving forward
    for succ in node.successors:
        # print("successor is", succ.component_id)
        push_forward(succ, offset, modified_nodes, visited)


    # assumming difference will be negative between start and end date, if both are moved by the same offset
    # cons: might decrease initial duration date
    return modified_nodes

# def push_backwards(node: ListNode, offset, move_successors=False):
def push_backwards(node: ListNode, offset, move_successors=False, modified_nodes=None, visited=None):
    if modified_nodes is None:
        modified_nodes = []
    if visited is None:
        visited = set()

    if node.component_id in visited:
        return modified_nodes  # Prevent infinite loop

    visited.add(node.component_id)
    # Save original dates
    original_start = node.start
    original_finish = node.finish

    start_date = node.start
    end_date = node.finish

    # Calculate duration before shifting
    duration = calculate_duration(original_start, original_finish)

    # Subtract offset from start
    new_start_date = datetime.strptime(start_date, date_format) - timedelta(days=offset)

    # Adjust start date to skip weekends/holidays
    while new_start_date.weekday() in [5, 6] or isHoliday(new_start_date):
        new_start_date -= timedelta(days=1)

    # Set new end date = start + original duration
    new_end_date = new_start_date + timedelta(days=duration)

    # Adjust end date to skip weekends/holidays
    while new_end_date.weekday() in [5, 6] or isHoliday(new_end_date):
        new_end_date += timedelta(days=1)

    
    # check if it's a holiday
    # check if it's a weekend
    # move at least 1 day forward
    while (new_start_date.weekday() in [5,6] or isHoliday(new_start_date) ):
        # print("the first while")
        new_start_date = new_start_date - timedelta(days=1)
        # print(new_start_date)

    while (new_end_date.weekday() in [5,6] or isHoliday(new_end_date) ):
        # print("the second while")
        new_end_date = new_end_date - timedelta(days=1)
        # print(new_end_date)

    # Convert back to the original format if needed
    start_date = new_start_date.strftime(date_format)
    # Convert back to the original format if needed
    end_date = new_end_date.strftime(date_format)

    node.start = start_date
    node.finish = end_date

    # Append change for frontend rendering
    modified_nodes.append({
        "component_id": node.component_id,
        "name": node.task_name,
        "original_start": original_start,
        "original_finish": original_finish,
        "new_start": node.start,
        "new_finish": node.finish,
        "predecessors": [pred.component_id for pred in getattr(node, "predecessors", [])],
        "successors": [succ.component_id for succ in node.successors],
    })
    
    # Only move predecessors, since we are moving backwards
    for pred in node.predecessors:
        # push_backwards(pred, offset)
        push_backwards(pred, offset, move_successors, modified_nodes, visited)
    
    if move_successors:
        for succ in node.successors:
            # push_backwards(succ, offset)
            push_backwards(succ, offset, move_successors, modified_nodes, visited)

    # assumming difference will be negative between start and end date, if both are moved by the same offset
    # cons: might decrease initial duration date
    return modified_nodes

def arr_nodes_to_json(arr_of_task_nodes: list[ListNode]):
    json_obj = {}
    """
         component_id=item["component_id"], # item["Component ID"],
            task_name=item["task_name"],
            start=item["start"],
            finish=item["finish"],
            actual_start=item["actual_start"],
            actual_finish=item["actual_finish"],
            predecessors=item["predecessors"],
            successors=item["successors"]
Format:
{
    "tasks": [
        {
            "component_id": "",
            "task_name": "",
            "start": "",
            finish: "",
            actual_start: "",
            actual_finish: "",
            predecessors: [],
            successors: [],
        },
        ...,
    ]
}
    """
    json_obj["tasks"] = []
    for node in arr_of_task_nodes:
        json_obj["tasks"].append({
            "component_id": node.component_id,
            "task_name": node.task_name,
            "start": node.start,
            "finish": node.finish,
            "actual_start": node.actual_start,
            "actual_finish": node.actual_finish,
            "predecessors": [pred.component_id for pred in node.predecessors],
            "successors": [succ.component_id for succ in node.successors],
        })
    # Would the use of json.dumps() be useful in this case?
    return json_obj # Return the JSON object as a string

def tasks_start_end_on_weekends(month, year, arr_of_task_nodes: list[ListNode]) -> list[ListNode]:
    print("ARRIVED TO FUNC")
    tasks_nodes_weekends = []
    for node in arr_of_task_nodes:
        print("NEVER REACHES")
        # check if month matches
        formatted_start_date = datetime.strptime(node.start, date_format)
        formatted_end_date = datetime.strptime(node.finish, date_format)
        print('Component_id: ', node.component_id, ' Start Date Month: ', formatted_start_date.month, ' End Date Month: ', formatted_end_date.month)

        if (formatted_start_date.weekday() in [5,6] and formatted_start_date.year == year and formatted_start_date.month == month) or (formatted_end_date.weekday() in [5,6] and formatted_end_date.year == year and formatted_end_date.month == month):
            tasks_nodes_weekends.append(node)
    # outputs an array of nodes (ListNode)
    return tasks_nodes_weekends

def tasks_on_weekends_year(year, arr_of_task_nodes: list[ListNode]) -> list[ListNode]:
    tasks_nodes_weekends_year = []
    for node in arr_of_task_nodes:
        # Convert the start and finish dates to datetime objects using your date_format
        formatted_start_date = datetime.strptime(node.start, date_format)
        formatted_end_date = datetime.strptime(node.finish, date_format)

        # Check if either the start or finish date falls on a weekend in the given year
        if ((formatted_start_date.weekday() in [5, 6] and formatted_start_date.year == year) or 
            (formatted_end_date.weekday() in [5, 6] and formatted_end_date.year == year)):
            tasks_nodes_weekends_year.append(node)
    return tasks_nodes_weekends_year

def tasks_on_weekends_by_comp_id(component_id, arr_of_task_nodes: list[ListNode]):
    node_found = None
    for node in arr_of_task_nodes:
        if node.component_id == component_id:
            node_found = node
            break

    if node_found is None:
        # We did not find a node with the given component_id
        return {}
    
    formatted_start_date = datetime.strptime(node.start, date_format)
    formatted_end_date = datetime.strptime(node.finish, date_format)

    print("NEVER REACHED HERE")

    if formatted_start_date.weekday() in [5, 6] or formatted_end_date.weekday() in [5, 6]:
        document = {
            "component_id": node_found.component_id,
            "name": node_found.task_name,
            "start": node_found.start,
            "finish": node_found.finish,
            "starts_end_on_weekend": True
        }
        print("POSITIVE")
        return document
    else:
        document = {
            "component_id": node_found.component_id,
            "name": node_found.task_name,
            "start": node_found.start,
            "finish": node_found.finish,
            "starts_end_on_weekend": False
        }
        print("NEGATIVE")
        return document
    

# def tasks_through_holidays_by_comp_id(component_id, arr_of_task_nodes: list[ListNode]):
#     results = {}

#     for comp_id in component_id:
#         # Find the node corresponding to comp_id
#         node_found = None
#         for node in arr_of_task_nodes:
#             if node.component_id == comp_id:
#                 node_found = node
#                 break
        
#         if node_found is None:
#             results[comp_id] = "Component id not found"
#             continue
        
#         # Parse the start and finish dates using the global date_format
#         try:
#             formatted_start_date = datetime.strptime(node_found.start, date_format)
#             formatted_end_date = datetime.strptime(node_found.finish, date_format)
#         except Exception as e:
#             results[comp_id] = f"Date parsing error: {e}"
#             continue    

#         this_date = formatted_start_date
#         thru_holdiay = False

#         while this_date <= formatted_end_date:
#             if isHoliday(this_date):
#                 thru_holdiay = True
#                 break
#             this_date += timedelta(days=1)

#         if thru_holdiay:
#             results[comp_id] = "Yes, task goes through a holiday"
#         else:
#             results[comp_id] = "No, task does not go through a holiday"       
#     return results
def tasks_through_holidays_by_comp_id(component_ids, arr_of_task_nodes: list[ListNode]):
    results = []

    for comp_id in component_ids:
        # Find the node with the matching component_id
        node_found = next((node for node in arr_of_task_nodes if node.component_id == comp_id), None)

        if node_found is None:
            results.append({
                "component_id": comp_id,
                "status": "Component ID not found"
            })
            continue

        try:
            formatted_start_date = datetime.strptime(node_found.start, date_format)
            formatted_end_date = datetime.strptime(node_found.finish, date_format)
        except Exception as e:
            results.append({
                "component_id": comp_id,
                "status": f"Date parsing error: {e}"
            })
            continue

        # Check if the task spans any holiday
        this_date = formatted_start_date
        goes_through_holiday = False

        while this_date <= formatted_end_date:
            if isHoliday(this_date):
                goes_through_holiday = True
                break
            this_date += timedelta(days=1)

        results.append({
            "component_id": node_found.component_id,
            "task_name": node_found.task_name.strip(),
            "start": node_found.start,
            "finish": node_found.finish,
            "actual_start": node_found.actual_start,
            "actual_finish": node_found.actual_finish,
            "predecessors": [pred.component_id for pred in node_found.predecessors],
            "successors": [succ.component_id for succ in node_found.successors],
            "spans_holiday": "Yes" if goes_through_holiday else "No"
        })

    return results

    
def tasks_on_holidays_by_comp_id(component_ids, arr_of_task_nodes: list[ListNode]):
    results = []

    for comp_id in component_ids:
        # Find the task node with the matching component ID
        node_found = next((node for node in arr_of_task_nodes if node.component_id == comp_id), None)

        if node_found is None:
            results.append({
                "component_id": comp_id,
                "status": "Component ID not found"
            })
            continue

        try:
            formatted_start_date = datetime.strptime(node_found.start, date_format)
            formatted_end_date = datetime.strptime(node_found.finish, date_format)
        except Exception as e:
            results.append({
                "component_id": comp_id,
                "status": f"Date parsing error: {e}"
            })
            continue

        # Determine if either date falls on a holiday
        holiday_conflict = isHoliday(formatted_start_date) or isHoliday(formatted_end_date)

        results.append({
            "component_id": node_found.component_id,
            "task_name": node_found.task_name.strip(),
            "start": node_found.start,
            "finish": node_found.finish,
            "actual_start": node_found.actual_start,
            "actual_finish": node_found.actual_finish,
            "predecessors": [pred.component_id for pred in node_found.predecessors],
            "successors": [succ.component_id for succ in node_found.successors],
            "holiday_conflict": "Yes" if holiday_conflict else "No"
        })

    return results


def tasks_on_holidays_by_year(year, arr_of_task_nodes: list[ListNode]) -> list[ListNode]:
    results = []
    
    for node in arr_of_task_nodes:

        formatted_start_date = datetime.strptime(node.start, date_format)
        formatted_finish_date = datetime.strptime(node.finish, date_format)

        if formatted_start_date.year == year or formatted_finish_date.year == year:
            if isHoliday(formatted_start_date) or isHoliday(formatted_finish_date):
                results.append(node)
    return results

def tasks_on_holidays_by_month_year(month, year, arr_of_task_nodes: list[ListNode]) -> list[ListNode]:
    results = []
    
    for node in arr_of_task_nodes:

        formatted_start_date = datetime.strptime(node.start, date_format)
        formatted_finish_date = datetime.strptime(node.finish, date_format)

        if ((formatted_start_date.year == year and formatted_start_date.month == month) or (formatted_finish_date.year == year and formatted_finish_date.month == month)):
            if isHoliday(formatted_start_date) or isHoliday(formatted_finish_date):
                results.append(node)

    return results