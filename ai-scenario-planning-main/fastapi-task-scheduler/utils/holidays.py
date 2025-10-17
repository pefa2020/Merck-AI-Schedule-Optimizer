from datetime import datetime, timedelta
from date_handling import national_holidays_2023, national_holidays_2024, date_format
from .models import ListNode

def isHoliday(date: datetime):
    # Convert to format "%a %m/%d/%y"
    converted_back = date.strftime(date_format)

    if converted_back in national_holidays_2023: # date.strftime(date_format)
        return True
    elif converted_back in national_holidays_2024: # date.strftime(date_format)
        return True
    else:
        return False
    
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