import re
from .models import ListNode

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