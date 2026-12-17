package com.example.torqueanalyzer.security;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.annotation.Order;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.provisioning.InMemoryUserDetailsManager;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

/**
 * Configuración principal de seguridad HTTP del backend.
 *
 * Aquí se definen los endpoints públicos, se habilita JWT para proteger las
 * peticiones restantes y se declara que cualquier ruta no explícitamente pública
 * debe requerir autenticación. También se aplica el `JwtFilter` antes del
 * `UsernamePasswordAuthenticationFilter` para validar cada request.
 *
 * Puntos importantes:
 * - `/v3/api-docs/**`, `/swagger-ui/**` y `/swagger-ui.html` quedan con
 *   `permitAll()` para permitir ver la documentación sin autenticación.
 * - `/api/auth/login` y `/api/log/**` también están abiertos.
 * - El resto usa `anyRequest().authenticated()`, por lo que exige JWT válido.
 */
@Configuration
@EnableWebSecurity
public class SecurityConfig {

    @Value("${monitoring.prometheus.username}")
    private String prometheusUser;

    @Value("${monitoring.prometheus.password}")
    private String prometheusPassword;

    private final JwtFilter jwtFilter;

    public SecurityConfig(JwtFilter jwtFilter) {
        this.jwtFilter = jwtFilter;
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    @Order(1)
    public SecurityFilterChain prometheusFilterChain(HttpSecurity http, PasswordEncoder passwordEncoder) throws Exception {
        UserDetails prometheusScraper = User.builder()
            .username(prometheusUser)
            .password(passwordEncoder.encode(prometheusPassword))
            .roles("PROMETHEUS")
            .build();

        http
            .securityMatcher("/actuator/prometheus")
            .csrf(csrf -> csrf.disable())
            .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(auth -> auth.anyRequest().hasRole("PROMETHEUS"))
            .httpBasic(Customizer.withDefaults())
            .userDetailsService(new InMemoryUserDetailsManager(prometheusScraper));

        return http.build();
    }


    @Bean
    @Order(2)
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
            .csrf(csrf -> csrf.disable()) // Requerido para APIs REST
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/v3/api-docs/**", "/swagger-ui/**", "/swagger-ui.html", "/actuator/health", "/error").permitAll()
                .requestMatchers("/api/auth/login","/api/log/**").permitAll() 
                .requestMatchers("/api/admin/**").hasRole("ADMIN") 
                .anyRequest().authenticated()
            )
            .addFilterBefore(jwtFilter, UsernamePasswordAuthenticationFilter.class); 

        return http.build();
    }
}
