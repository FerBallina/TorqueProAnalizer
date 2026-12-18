package com.example.torqueanalyzer;

import com.example.torqueanalyzer.config.FieldConfig;
import com.example.torqueanalyzer.config.TorqueProperties;
import org.springframework.core.io.ClassPathResource;
import org.springframework.mock.web.MockMultipartFile;

import java.io.IOException;

public final class TorqueCsvTestFixtures {

    private TorqueCsvTestFixtures() {
    }

    public static MockMultipartFile livianoCsv() throws IOException {
        try (var input = new ClassPathResource("liviano.csv").getInputStream()) {
            return new MockMultipartFile("file", "liviano.csv", "text/csv", input.readAllBytes());
        }
    }

    public static TorqueProperties torqueProperties() {
        FieldConfig fields = new FieldConfig();
        fields.setTime("Device Time");
        fields.setRpm("Engine RPM(rpm)");
        fields.setSpeed("GPS Speed (Meters/second)");
        fields.setCoolant("Engine Coolant Temperature(°C)");
        fields.setLatitude("Latitude");
        fields.setLongitude("Longitude");

        TorqueProperties properties = new TorqueProperties();
        properties.setFields(fields);
        return properties;
    }
}
