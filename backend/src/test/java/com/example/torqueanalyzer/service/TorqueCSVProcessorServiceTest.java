package com.example.torqueanalyzer.service;

import com.example.torqueanalyzer.TorqueCsvTestFixtures;
import com.example.torqueanalyzer.dto.TorqueLogResponse;
import com.example.torqueanalyzer.parser.TorqueCsvParser;

import io.micrometer.core.instrument.simple.SimpleMeterRegistry;

import org.junit.jupiter.api.Test;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

class TorqueCSVProcessorServiceTest {

    private final TorqueCSVProcessorService service = new TorqueCSVProcessorService(
            new TorqueCsvParser(),
            TorqueCsvTestFixtures.torqueProperties(),
            new EventDetectionService(),
            new SimpleMeterRegistry());

    @Test
    void processesLivianoCsvAndConvertsGpsSpeedToKilometersPerHour() throws Exception {
        TorqueLogResponse response = service.processCsv(TorqueCsvTestFixtures.livianoCsv());

        assertEquals(21, response.getColumns().size());
        assertEquals(2316, response.getRecords().size());
        assertEquals("Device Time", response.getConfig().getTimeField());
        assertFalse(response.getRecords().isEmpty());

        Map<String, Object> firstRecord = response.getRecords().get(0);
        assertEquals(0.0, (double) firstRecord.get("elapsedSeconds"), 0.0);
        assertEquals(
                0.9629023075103759,
                Double.parseDouble(String.valueOf(firstRecord.get("GPS Speed (Meters/second)"))),
                1e-12);
    }

}
