import { tool } from "ai";
import { z } from "zod";
import { saveMessages } from "@/lib/db/queries";
import { generateUUID } from "@/lib/utils"; // ✅ Import function to generate unique IDs

export const storeJsonUrl = tool({
  description: "Store the parsed JSON file URL for future reference.",
  parameters: z.object({
    jsonFileUrl: z.string().url(),
    chatId: z.string(),
  }),
  execute: async ({ jsonFileUrl, chatId }) => {
    try {
      await saveMessages({
        messages: [
          {
            id: generateUUID(), // ✅ Generate a unique message ID
            chatId,
            role: "assistant",
            content: `Your project file has been processed and stored. You can access it here: ${jsonFileUrl}`,
            createdAt: new Date(),
          },
        ],
      });

      return { message: "JSON file URL stored successfully." };
    } catch (error) {
      console.error("Error storing JSON file URL:", error);
      return { error: "Failed to store JSON file URL." };
    }
  },
});
