import { tool } from "ai";
import { z } from "zod";
// import { Blob } from "@vercel/blob";
import { put } from '@vercel/blob';

async function move_backward(id: string, days_backwards: string, move_successors: boolean) {
  try {
    const response = await fetch("http://127.0.0.1:8000/backward_request", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ component_id: id, offset: days_backwards, move_successors: move_successors }),
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    console.log("API Response:", data);

    // Will get the JSON response. Will proceed to upload file to Vercel Cloud and will give the link to the user.
    
    // Check if data has new_arr_of_task_nodes in response
    // if (!data.new_arr_of_task_nodes) {
    //   // Upload file to Vercel Cloud using put()
    //   return {"error": "Did not receive new array of task nodes"}
    // }
    //Updated structure check like moveForwardTask
    if (!data.updatedTasks || !Array.isArray(data.updatedTasks)) {
      return { error: "Did not receive updated task data from API" };
    }

    // const jsonFilename = `new_tasks.json`;
    // const jsonDataBuffer = Buffer.from(JSON.stringify(data), 'utf-8');
    // const uploadedJsonData = await put(jsonFilename, jsonDataBuffer, {
    //   access: 'public',
    //   contentType: 'application/json'
    // });

    // console.log("NEW TASK NODES JSON uploaded successfully:", uploadedJsonData.url);
    // return {"all good": uploadedJsonData.url};// {"new_arr_of_task_nodes": "It went well"} // data;
    return {
      // summary: data.summary, // Uncomment if summary is included in backend response
      updatedTasks: data.updatedTasks,
      // blobUrl: uploadedJsonData.url,
    };
  } catch (error) {
    console.error("Error moving a task backwards:", error);
    return { error: error instanceof Error ? error.message : "Unknown error when moving a task backward" };
  }
}

export const moveBackwardTask = tool({
  description: "Move a task backwards n amount of days",
  parameters: z.object({
    id: z.string(),
    days_backwards: z.string(),
    move_successors: z.boolean(),
  }),
  execute: async ({ id, days_backwards, move_successors }) => {
    // return move_backward(id, days_backwards, move_successors); //  { error: "Unkown error. Too bad :(" }
    const result = await move_backward(id, days_backwards, move_successors);

    if ('error' in result) {
      return `Error: ${result.error}`;
    }

    // Structured return for UI rendering
    return result;
  },
});
