import { tool } from "ai";
import { z } from "zod";

async function getterByComponentId(component_id: string) {
  try {
    const response = await fetch("http://127.0.0.1:8000/see_task_lands_or_not_holiday", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        component_id: component_id,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      //   throw new Error(`API Error: ${response.status} ${response.statusText}`);
      throw new Error(`API Error: ${response.status} ${errorData.message}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Error seeing if task lands or not on holiday", error);
    return {
      error:
        error instanceof Error
          ? error.message
          : "Unknown error when tasks that land on holiday by component_id.",
    };
  }
}

export const seeTaskLandsOrNotHoliday = tool({
  description:
    "Identifies if a task lands or not lands on a holiday in a given a single component_id",
  parameters: z.object({
    component_id: z.string(),
  }),
  execute: async ({ component_id }) => {
    return getterByComponentId(component_id); //  { error: "Unkown error. Too bad :(" }
  },
});