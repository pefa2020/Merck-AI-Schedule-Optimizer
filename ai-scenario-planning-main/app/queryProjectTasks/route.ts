import { NextRequest, NextResponse } from "next/server";
import { queryProjectTasks } from "@/lib/ai/tools/queryProjectTasks";

export async function POST(req: NextRequest) {
    try {
        // Explicitly type the request JSON body
        const body = await req.json() as { query: string, jsonFileUrl: string };
        const { query, jsonFileUrl } = body;
        
        if (!query || !jsonFileUrl) {
            return NextResponse.json(
                { error: "Missing required parameters" }, 
                { status: 400 }
            );
        }

        // Fix: Provide the required ToolExecutionOptions
        const result = await queryProjectTasks.execute(
            { query, jsonFileUrl },
            { 
                toolCallId: "task-query-123",  // Unique ID
                messages: [],  // Provide the actual conversation context (or keep empty if not needed)
                abortSignal: undefined  // Optional, use `req.signal` if applicable
            }
        );

        return NextResponse.json(
            { success: true, data: result }, 
            { status: 200 }
        );
    } catch (error: any) {  
        return NextResponse.json(
            { error: "Internal Server Error", details: error?.message || String(error) }, 
            { status: 500 }
        );
    }
}
