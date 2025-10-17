import { tool } from "ai";
import { z } from "zod";

async function getterByYear(year: string) {
  try {
    const response = await fetch("http://127.0.0.1:8000/get_weekends_by_year_se", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        year: year,
      }),
    });

    if (!response.ok) {
      // const errorData = await response.json();
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      // throw new Error(`API Error: ${response.status} ${errorData.message}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Error getting tasks on weekends by year:", error);
    return {
      error:
        error instanceof Error
          ? error.message
          : "Unknown error when tasks that land on weekends by year",
    };
  }
}

export const getTasksWeekendsYearOnly = tool({
  description:
    "Gets the tasks that start or end on a weekend only for a given year and no other information.",
  parameters: z.object({
    year: z.string(),
  }),
  execute: async ({ year }) => {
    return getterByYear(year); //  { error: "Unkown error. Too bad :(" }
  },
});
