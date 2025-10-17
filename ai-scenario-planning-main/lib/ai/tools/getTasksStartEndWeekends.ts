import { tool } from "ai";
import { z } from "zod";

async function getter(month: string, year: string) {
  try {
    const response = await fetch("http://127.0.0.1:8000/get_weekends_se", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        month: month,
        year: year,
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
    console.error("Error getting tasks on weekends:", error);
    return {
      error:
        error instanceof Error
          ? error.message
          : "Unknown error when tasks that land on weekends",
    };
  }
}

export const getTasksStartEndWeekends = tool({
  description:
    "Gets the tasks that start or end on a weekend for a given month and year",
  parameters: z.object({
    month: z.string(),
    year: z.string(),
  }),
  execute: async ({ month, year }) => {
    return getter(month, year); //  { error: "Unkown error. Too bad :(" }
  },
});
