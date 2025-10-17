import { put } from '@vercel/blob';
import { NextResponse } from 'next/server';
import { z } from 'zod';
import { auth } from '@/app/(auth)/auth';


// MPXJ URL (Can change it to a deployed service URL or ngrok)
const microserviceURL = "http://localhost:8080/api/upload"; 

const FileSchema = z.object({
  file: z
    .instanceof(Blob)
    .refine((file) => file.size <= 5 * 1024 * 1024, {
      message: 'File size should be less than 5MB',
    })

    // .refine((file) => file.type === 'application/vnd.ms-project', {
    //   message: 'File type should be MPP',
    // }),
    .refine((file) => {
      const fileName = (file as File).name.toLowerCase();
      return fileName.endsWith(".mpp");
    }, {
      message: "File type should be MPP",
    }),


});

export async function POST(request: Request) {
  try {
    const session = await auth();
    if (!session) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
    }

    if (!request.body) {
      return NextResponse.json({ error: 'Request body is empty' }, { status: 400 });
    }

    const formData = await request.formData();
    const file = formData.get('file') as File;

    if (!file) {
      return NextResponse.json({ error: 'No file uploaded' }, { status: 400 });
    }

    const validatedFile = FileSchema.safeParse({ file });
    if (!validatedFile.success) {
      const errorMessage = validatedFile.error.errors.map((error) => error.message).join(', ');
      return NextResponse.json({ error: errorMessage }, { status: 400 });
    }

    console.log(`Uploading file: ${file.name}`);


    const arrayBuffer = await file.arrayBuffer();
    const buffer = Buffer.from(arrayBuffer);

    // Upload file to Vercel Blob storage
    // const blobData = await put(file.name, buffer, { access: 'public' });
    // console.log("File uploaded successfully to Vercel Blob: ", blobData.url);

    // Send file to MPXJ
    const mppResponse = await fetch(microserviceURL, {
      method: 'POST',
      body: (() => {
        const fd = new FormData();
        fd.append('file', new Blob([buffer], { type: file.type }), file.name);
        return fd;
      })(),
    });

    if (!mppResponse.ok) {
      const errorData = await mppResponse.json();
      console.error('Microservice error:', errorData);
      return NextResponse.json({ error: errorData.error || "Failed to process MPP file" }, { status: 500 });
    }

    const parsedData = await mppResponse.json();
    console.log("Parsed data received from microservice:", parsedData);

    // As soon as JSON is validated, we proceeed to upload JSON to Python Server
    const response = await fetch("http://127.0.0.1:8000/init_json", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(parsedData),
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    console.log("API Response:", data);

    // Next, we proceed to upload json to Vercel Storage Cloud
    // const jsonFilename = `${file.name}.json`;
    // const jsonDataBuffer = Buffer.from(JSON.stringify(parsedData), 'utf-8');
    // const uploadedJsonData = await put(jsonFilename, jsonDataBuffer, {
    //   access: 'public',
    //   contentType: 'application/json'
    // });

    // console.log("Parsed JSON uploaded successfully:", uploadedJsonData.url);
    return NextResponse.json({
      message: 'File processed successfully',
      parsedData,
      // jsonFileUrl: uploadedJsonData.url
    });

  } catch (error) {
    console.error("Unexpected error:", error);
    return NextResponse.json({ error: 'Failed to process request' }, { status: 500 });
  }
}