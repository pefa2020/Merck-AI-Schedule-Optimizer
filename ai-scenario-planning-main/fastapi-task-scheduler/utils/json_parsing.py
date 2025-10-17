from .models import ListNode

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