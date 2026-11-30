package com.example.torqueanalyzer;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.scheduling.annotation.EnableScheduling;

import com.example.torqueanalyzer.config.TorqueProperties;

@SpringBootApplication
@EnableScheduling 
@EnableConfigurationProperties(
        TorqueProperties.class)
public class TorqueAnalyzerApplication {

    public static void main(String[] args) {
        SpringApplication.run(
                TorqueAnalyzerApplication.classs,
                args);
    }

}
