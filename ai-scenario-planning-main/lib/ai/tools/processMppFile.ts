import { tool } from "ai";
import { z } from "zod";
import { put } from "@vercel/blob";


const microserviceURL = "http://localhost:8080/api/upload";

async function processFile(file: File) {
  try {
    // Validate file size and type
    if (file.size > 5 * 1024 * 1024) {
      return { error: "File size should be less than 5MB" };
    }
    if (!file.name.toLowerCase().endsWith(".mpp")) {
      return { error: "File type should be MPP" };
    }

    console.log(`Uploading file: ${file.name}`);
    // const arrayBuffer = await file.arrayBuffer();
    // const buffer = Buffer.from(arrayBuffer);

    // Upload file to Vercel Blob storage
    // const blobData = await put(file.name, buffer, { access: "public" });
    // console.log("File uploaded successfully to Vercel Blob: ", blobData.url);

    // Send file to MPXJ microservice
    const formData = new FormData();
    // formData.append("file", new Blob([buffer], { type: file.type }), file.name);
    const mppResponse = await fetch(microserviceURL, { method: "POST", body: formData });

    if (!mppResponse.ok) {
      return { error: "Failed to process MPP file" };
    }

    const parsedData = await mppResponse.json();
    console.log("Parsed data received from microservice:", parsedData);

    // Store JSON result in Vercel Blob
    // const jsonFilename = `${file.name}.json`;
    // const jsonDataBuffer = Buffer.from(JSON.stringify(parsedData), "utf-8");
    // const uploadedJsonData = await put(jsonFilename, jsonDataBuffer, {
    //   access: "public",
    //   contentType: "application/json",
    // });

    return {
      message: "File processed successfully",
      parsedData,
      // jsonFileUrl: uploadedJsonData.url,
    };
  } catch (error) {
    console.error("Unexpected error:", error);
    return { error: "Failed to process request" };
  }
}

export const processMppFile = tool({
  description: "Upload and process an MPP file using the MPXJ microservice.",
  parameters: z.object({
    file: z.instanceof(File),
  }),
  execute: async ({ file }) => {
    return processFile(file);
  },
});
