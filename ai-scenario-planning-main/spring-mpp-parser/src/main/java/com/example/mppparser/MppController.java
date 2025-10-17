package com.example.mppparser.controller;

import net.sf.mpxj.ProjectFile;
import net.sf.mpxj.Task;
import net.sf.mpxj.reader.UniversalProjectReader;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;

import java.util.*;

@RestController
@RequestMapping("/api")
public class MppController {

    @PostMapping("/upload")
    public ResponseEntity<?> uploadFile(@RequestParam("file") MultipartFile file) {
        if (file == null || file.isEmpty()) {
            return ResponseEntity.status(400)
                .header(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_JSON_VALUE) // Explicitly set response content type
                .body(Map.of("error", "No file uploaded"));
        }

        try {
            // Read the MPP file using MPXJ
            UniversalProjectReader reader = new UniversalProjectReader();
            ProjectFile project = reader.read(file.getInputStream());

            // Extract tasks and convert them into a JSON-friendly format
            List<Map<String, Object>> tasks = new ArrayList<>();

            for (Task task : project.getTasks()) {
                if (task.getName() != null) {
                    Map<String, Object> taskMap = new HashMap<>();
                    
                    taskMap.put("component_id", task.getID());
                    taskMap.put("task_name", task.getName());
                    taskMap.put("duration", task.getDuration());
                    taskMap.put("start", task.getStart());
                    taskMap.put("finish", task.getFinish());
                    taskMap.put("actual_start", task.getActualStart());
                    taskMap.put("actual_finish", task.getActualFinish());
                    
                    taskMap.put("predecessors", (task.getPredecessors() != null) ? task.getPredecessors().toString() : "N/A");
                    
                    taskMap.put("successors", (task.getSuccessors() != null) ? task.getSuccessors().toString() : "N/A");
                    
                    taskMap.put("responsible", (task.getResourceNames() != null) ? task.getResourceNames() : "N/A");
                    
                    taskMap.put("file_name", "ScenarioPlanningExample_Blank.mpp");
                    
                    taskMap.put("lcm", "N/A");
                    taskMap.put("component_source", "N/A");
                    
                    taskMap.put("planner_comments", (task.getNotes() != null) ? task.getNotes() : "N/A");
                    
                    tasks.add(taskMap);
                }
            }

            return ResponseEntity.ok(Map.of("tasks", tasks));
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.badRequest().body(Map.of("error", "Failed to parse MPP file"));
        }
    }
}