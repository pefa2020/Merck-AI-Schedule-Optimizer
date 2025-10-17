package com.example.mppparser.service;

import net.sf.mpxj.ProjectFile;
import net.sf.mpxj.Task;
import net.sf.mpxj.reader.UniversalProjectReader;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.BeforeEach;

import java.io.File;
import java.io.InputStream;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class MppParserTest {

    private ProjectFile project;

    @BeforeEach
    void setUp() throws Exception {
        // Load sample MPP file
        InputStream inputStream = getClass().getClassLoader().getResourceAsStream("test.mpp");
        assertNotNull(inputStream, "Test MPP file should be present in resources");

        // Read file using MPXJ
        UniversalProjectReader reader = new UniversalProjectReader();
        project = reader.read(inputStream);
    }

    @Test
    void testTaskParsing() {
        List<Task> tasks = project.getTasks();
        assertFalse(tasks.isEmpty(), "Task list should not be empty");

        Task firstTask = tasks.get(0);
        assertNotNull(firstTask.getName(), "Task name should not be null");
        assertNotNull(firstTask.getStart(), "Task start date should not be null");
        assertNotNull(firstTask.getFinish(), "Task finish date should not be null");
    }
}
