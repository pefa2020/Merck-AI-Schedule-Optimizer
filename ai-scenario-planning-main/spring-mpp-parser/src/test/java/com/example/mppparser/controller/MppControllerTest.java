package com.example.mppparser.controller;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders;
import org.springframework.http.HttpHeaders;

import java.nio.file.Files;
import java.nio.file.Paths;

import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@ExtendWith(MockitoExtension.class)
@SpringBootTest
@AutoConfigureMockMvc
public class MppControllerTest {

    @Autowired
    private MockMvc mockMvc;

    private MockMultipartFile mockFile;

    @BeforeEach
    void setUp() throws Exception {
        // Load a sample MPP file from resources
        byte[] fileContent = Files.readAllBytes(Paths.get("src/test/resources/test.mpp"));

        mockFile = new MockMultipartFile(
                "file",
                "test.mpp",
                "application/vnd.ms-project",
                fileContent
        );
    }

    @Test
    void testUploadMppFile() throws Exception {
        mockMvc.perform(MockMvcRequestBuilders.multipart("/api/upload")
                .file(mockFile)
                .contentType(MediaType.MULTIPART_FORM_DATA))
                .andExpect(status().isOk()) // Expect 200 status
                .andExpect(jsonPath("$.tasks").isArray()); // Expect tasks in response
    }

    @Test
    void testUploadWithoutFile() throws Exception {
        var result = mockMvc.perform(MockMvcRequestBuilders.multipart("/api/upload")
            .contentType(MediaType.MULTIPART_FORM_DATA)
            .accept(MediaType.APPLICATION_JSON)
            .characterEncoding("UTF-8"))
            .andExpect(status().isBadRequest()) // Ensure we get a 400
            .andReturn(); // Capture the response

        System.out.println("Response: " + result.getResponse().getContentAsString());
    }
}