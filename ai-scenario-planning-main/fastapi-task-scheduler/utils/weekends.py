from datetime import datetime
from .models import ListNode
from date_handling import date_format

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
            "task_name": node_found.task_name,
            "start": node_found.start,
            "finish": node_found.finish,
            "starts_end_on_weekend": True
        }
        print("POSITIVE")
        return document
    else:
        document = {
            "component_id": node_found.component_id,
            "task_name": node_found.task_name,
            "start": node_found.start,
            "finish": node_found.finish,
            "starts_end_on_weekend": False
        }
        print("NEGATIVE")
        return document