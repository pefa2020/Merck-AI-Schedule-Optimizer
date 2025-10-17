import win32com.client
import json
import os
import sys
from datetime import datetime

def serialize_datetime(dt):
    if isinstance(dt, datetime):
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    return dt

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("No filename provided.")
        sys.exit(1)

    current_directory = os.getcwd()
    filename = sys.argv[1]
    # print("Filename is: ", filename)
    mpp_file_path = os.path.join(current_directory, str(filename))

    try:
        # Connect to MS Project
        ms_project = win32com.client.Dispatch("MSProject.Application")
        ms_project.FileOpen(mpp_file_path, ReadOnly=True)

        # Check if project is opened
        if ms_project.ActiveProject is None:
            print("No active project found.")
            exit()

        # Initialize an empty structure to hold the project data
        project_data = {
            "tasks": []
        }

        # Extract tasks and their relevant fields
        for task in ms_project.ActiveProject.Tasks:
            task_info = {
                "component_id": task.ID,
                "task_name": task.Name,
                "duration": task.Duration,
                "start": serialize_datetime(task.Start),
                "finish": serialize_datetime(task.Finish),
                "actual_start": serialize_datetime(task.ActualStart),
                "actual_finish": serialize_datetime(task.ActualFinish),
                "predecessors": task.Predecessors,
                "successors": task.Successors,
                "responsible": task.ResourceNames,
                "file_name": "ScenarioPlanningExample_Blank.mpp",
                "lcm": "N/A",  # Placeholder, define logic to extract if needed
                "planner_comments": task.Notes,
                "component_source": "N/A"  # Placeholder, define logic to extract if needed
            }
            project_data["tasks"].append(task_info)

        # Convert to JSON
        json_data = json.dumps(project_data, default=serialize_datetime, indent=4)
        
        print(json_data)
        # Save the data to a JSON file
        # with open('project_data.json', 'w') as json_file:
        #     json_file.write(json_data)

        # print("Data has been successfully converted to JSON and saved.")

    except Exception as e:
        print(f"An error occurred: {e}")
# import win32com.client
# import json
# import os
# from datetime import datetime

# def serialize_datetime(dt):
#     if isinstance(dt, datetime):
#         return dt.strftime("%Y-%m-%d %H:%M:%S")
#     return dt

# try:
#     print("Inside python script")
#     # Get the current working directory
#     current_directory = os.getcwd()
#     mpp_file_path = os.path.join(current_directory, "Scenario_Planning_Sample.mpp")
#     print(mpp_file_path)

#     # Connect to MS Project
#     ms_project = win32com.client.Dispatch("MSProject.Application")
#     ms_project.FileOpen(mpp_file_path, ReadOnly=True)

#     # Check if project is opened
#     if ms_project.ActiveProject is None:
#         print("No active project found.")
#         exit()

#     # Initialize an empty structure to hold the project data
#     project_data = {
#         "tasks": []
#     }

#     # Extract tasks and their relevant fields
#     for task in ms_project.ActiveProject.Tasks:
#         task_info = {
#             "component_id": task.ID,
#             "task_name": task.Name,
#             "duration": task.Duration,
#             "start": serialize_datetime(task.Start),
#             "finish": serialize_datetime(task.Finish),
#             "actual_start": serialize_datetime(task.ActualStart),
#             "actual_finish": serialize_datetime(task.ActualFinish),
#             "predecessors": task.Predecessors,
#             "successors": task.Successors,
#             "responsible": task.ResourceNames,
#             "file_name": "ScenarioPlanningExample_Blank.mpp",
#             "lcm": "N/A",  # Placeholder, define logic to extract if needed
#             "planner_comments": task.Notes,
#             "component_source": "N/A"  # Placeholder, define logic to extract if needed
#         }
#         project_data["tasks"].append(task_info)

#     # Convert to JSON
#     json_data = json.dumps(project_data, default=serialize_datetime, indent=4)

#     # Save the data to a JSON file
#     with open('project_data.json', 'w') as json_file:
#         json_file.write(json_data)

#     print("Data has been successfully converted to JSON and saved.")

# except Exception as e:
#     print(f"An error occurred: {e}")