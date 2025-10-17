from datetime import datetime, timedelta
from .models import ListNode
from .holidays import isHoliday
from .duration import calculate_duration
from date_handling import date_format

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