// import { tool } from 'ai';
// import { z } from 'zod';
// import { spawn } from 'child_process';
// import path from 'path';
// import fs from 'fs';

// export const queryProjectTasks = tool({
//   description: 'Query project tasks by running a Python script that processes a JSON file.',
//   parameters: z.object({
//     query: z.string(),
//     jsonFileUrl: z.string(),
//   }),
//   execute: async ({ query, jsonFileUrl }) => {
//     return new Promise((resolve, reject) => {
//       if (!jsonFileUrl) {
//         resolve({ message: "No JSON file available. Please upload an MPP file first." });
//         return;
//       }

//       console.log(`Processing query: "${query}" with JSON file: ${jsonFileUrl}`);

//       // Set the correct Python executable
//       const pythonExecutable = path.join(process.cwd(), 'lib', 'ai', 'tools', 'venv', 'bin', 'python3');

//       // Set the correct path to `main.py`
//       const scriptPath = path.join(process.cwd(), 'lib', 'ai', 'tools', 'main.py');

//       // Verify that Python and script exist
//       if (!fs.existsSync(pythonExecutable)) {
//         console.error(`Error: Python executable not found at ${pythonExecutable}`);
//         process.exit(1);
//       }

//       if (!fs.existsSync(scriptPath)) {
//         console.error(`Error: Python script not found at ${scriptPath}`);
//         process.exit(1);
//       }

//       // Log to debug
//       console.log(`Running Python script: ${pythonExecutable} ${scriptPath} "${query}" ${jsonFileUrl}`);

//       // Spawn Python process correctly
//       const pythonProcess = spawn(pythonExecutable, [scriptPath, query, jsonFileUrl]);

//       let output = '';
//       let errorOutput = '';

//       pythonProcess.stdout.on('data', (data) => {
//         output += data.toString();
//       });

//       pythonProcess.stderr.on('data', (data) => {
//         errorOutput += data.toString();
//       });

//       pythonProcess.on('close', (code) => {
//         if (code === 0) {
//           try {
//             const result = JSON.parse(output);
//             resolve(result);
//           } catch (error) {
//             console.error('Failed to parse Python script output:', output);
//             resolve({ error: 'Python script output is not valid JSON.' });
//           }
//         } else {
//           console.error('Python script error:', errorOutput);
//           resolve({ error: `Python script failed with code ${code}: ${errorOutput}` });
//         }
//       });
//     });
//   },
// });
// async function queryProjectTasks(query: string, jsonFileUrl: string) {
//   try {
//     const response = await fetch("http://127.0.0.1:8000/query_json", {
//       method: "POST",
//       headers: { "Content-Type": "application/x-www-form-urlencoded" },
//       body: new URLSearchParams({
//         query: query,
//         file_path: jsonFileUrl
//       })
//     });

//     if (!response.ok) {
//       throw new Error(`API Error: ${response.status} ${response.statusText}`);
//     }

//     const data = await response.json();
//     console.log("API Response:", data);
//     return data;
//   } catch (error) {
//     // ✅ Explicitly cast `error` to `Error` before accessing `.message`
//     if (error instanceof Error) {
//       console.error("Error querying project tasks:", error.message);
//       return { error: error.message };
//     } else {
//       console.error("Unexpected error:", error);
//       return { error: "An unknown error occurred" };
//     }
//   }
// }
// export default queryProjectTasks;
import { tool } from "ai"; // ✅ Import AI tool wrapper
import { z } from "zod";

async function fetchProjectTasks(query: string, jsonFileUrl: string) {
  try {
    const response = await fetch("http://127.0.0.1:8000/query_json", {
      method: "POST",
      headers: { "Content-Type": "application/json" }, // ✅ FIXED: Use JSON format
      body: JSON.stringify({ query, json_url: jsonFileUrl }), // ✅ FIXED: Correct body format
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    console.log("API Response:", data);
    return data;
  } catch (error) {
    console.error("Error querying project tasks:", error);
    return { error: error instanceof Error ? error.message : "Unknown error" };
  }
}

// ✅ Wrap the function using the `tool` utility
export const queryProjectTasks = tool({
  description: "Query project tasks using a JSON file",
  parameters: z.object({
    query: z.string(),
    jsonFileUrl: z.string(),
  }),
  execute: async ({ query, jsonFileUrl }) => {
    return fetchProjectTasks(query, jsonFileUrl); //  { error: "Unkown error. Too bad :(" }
  },
});

