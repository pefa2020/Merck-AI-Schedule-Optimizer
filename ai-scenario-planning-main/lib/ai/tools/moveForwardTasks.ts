import { tool } from "ai";
import { z } from "zod";
// import { Blob } from "@vercel/blob";
import { put } from '@vercel/blob';

async function move_forward(id: string, days_forward: string) {
  try {
    const response = await fetch("http://127.0.0.1:8000/forward_request", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ component_id: id, offset: days_forward }),
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    // console.log("API Response:", data);

    // Will get the JSON response. Will proceed to upload file to Vercel Cloud and will give the link to the user.
    
    // Check if data has new_arr_of_task_nodes in response
    // if (!data.new_arr_of_task_nodes) {
    //   // Upload file to Vercel Cloud using put()
    //   return {"error": "Did not receive new array of task nodes"}
    // }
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
    //return {"all good": uploadedJsonData.url};// {"new_arr_of_task_nodes": "It went well"} // data;
    const updatedTasks = data.new_arr_of_task_nodes;

    // return updatedTasks;
    // Return both structured task data + blob URL
    return {
      //summary: data.summary,
      updatedTasks: data.updatedTasks,
      // blobUrl: uploadedJsonData.url,
    };


  } catch (error) {
    console.error("Error moving a task forward:", error);
    return { error: error instanceof Error ? error.message : "Unknown error when moving a task forward" };
  }
}

export const moveForwardTask = tool({
  description: "Move a task forward n amount of days",
  parameters: z.object({
    id: z.string(),
    days_forward: z.string(),
  }),
  execute: async ({ id, days_forward }) => {
    const result = await move_forward(id, days_forward);

    if ('error' in result) {
      return `Error: ${result.error}`;
    }

    // You can now use `result.blobUrl` later for download, sharing, or linking
    // return {
    //   summary: result.summary,
    //   updatedTasks: result.updatedTasks,
    //   blobUrl: result.blobUrl,
    // };
    return result;
    // return move_forward(id, days_forward); //  { error: "Unkown error. Too bad :(" }
  },
});
