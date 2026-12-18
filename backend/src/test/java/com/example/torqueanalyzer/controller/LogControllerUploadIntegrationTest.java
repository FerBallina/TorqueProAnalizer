package com.example.torqueanalyzer.controller;

import com.example.torqueanalyzer.TorqueCsvTestFixtures;
import com.example.torqueanalyzer.config.TorqueProperties;
import com.example.torqueanalyzer.parser.TorqueCsvParser;
import com.example.torqueanalyzer.security.JwtFilter;
import com.example.torqueanalyzer.security.SecurityConfig;
import com.example.torqueanalyzer.service.EventDetectionService;
import com.example.torqueanalyzer.service.TorqueCSVProcessorService;
import com.example.torqueanalyzer.service.TorqueDBTelemetryService;
import com.example.torqueanalyzer.service.TorqueODB2TelemetryService;

import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.FilterType;
import org.springframework.context.annotation.Import;
import org.springframework.context.annotation.Primary;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.multipart;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(controllers = LogController.class, excludeFilters = {
        @ComponentScan.Filter(type = FilterType.ASSIGNABLE_TYPE, classes = { JwtFilter.class, SecurityConfig.class }) })
@AutoConfigureMockMvc(addFilters = false)
@Import({
        TorqueCSVProcessorService.class,
        TorqueCsvParser.class,
        EventDetectionService.class,
        LogControllerUploadIntegrationTest.UploadTestConfiguration.class
})
class LogControllerUploadIntegrationTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private TorqueODB2TelemetryService torqueODB2TelemetryService;

    @MockitoBean
    private TorqueDBTelemetryService torqueDBTelemetryService;

    @Test
    void uploadsLivianoCsvThroughLogUploadEndpoint() throws Exception {
        mockMvc.perform(multipart("/api/log/upload")
                .file(TorqueCsvTestFixtures.livianoCsv()))
                .andExpect(status().isOk())
                .andExpect(content().contentTypeCompatibleWith("application/json"))
                .andExpect(jsonPath("$.config.timeField").value("Device Time"))
                .andExpect(jsonPath("$.columns.length()").value(21))
                .andExpect(jsonPath("$.records.length()").value(2316));
    }

    @TestConfiguration
    static class UploadTestConfiguration {

        @Bean
        @Primary
        TorqueProperties torqueProperties() {
            return TorqueCsvTestFixtures.torqueProperties();
        }

        @Bean
        public MeterRegistry meterRegistry() {
            return new SimpleMeterRegistry();
        }
    }
}
