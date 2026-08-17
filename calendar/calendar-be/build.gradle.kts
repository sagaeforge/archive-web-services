plugins {
    kotlin("jvm") version "1.9.25"
    kotlin("plugin.spring") version "1.9.25"
    id("org.springframework.boot") version "3.4.4"
    id("io.spring.dependency-management") version "1.1.7"
    kotlin("plugin.jpa") version "1.9.25"
}

group = "dev.nugdev"
version = "0.0.1-SNAPSHOT"

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

repositories {
    mavenCentral()
}

dependencies {
    // === 스프링 부트 기본 의존성 ===
    implementation("org.springframework.boot:spring-boot-starter-data-jdbc") // JDBC 데이터 액세스
    implementation("org.springframework.boot:spring-boot-starter-data-jpa") // JPA ORM 지원
    implementation("org.springframework.boot:spring-boot-starter-security") // 보안 및 인증 기능
    implementation("org.springframework.boot:spring-boot-starter-web") // 웹 애플리케이션 지원
    implementation("org.springframework.boot:spring-boot-starter-webflux") // 웹 통신

    // === JSON 및 Kotlin 지원 ===
    implementation("com.fasterxml.jackson.module:jackson-module-kotlin") // Kotlin 객체의 JSON 직렬화
    implementation("org.jetbrains.kotlin:kotlin-reflect") // Kotlin 리플렉션 라이브러리

    // === API 문서화 ===
    implementation("org.springdoc:springdoc-openapi-starter-webmvc-ui:2.8.6") // Swagger/OpenAPI 문서화

    // === 개발 도구 ===
    developmentOnly("org.springframework.boot:spring-boot-devtools") // 개발 편의 기능(자동 재시작 등)

    // === 데이터베이스 관련 ===
    runtimeOnly("org.postgresql:postgresql") // PostgreSQL 드라이버
    implementation("org.flywaydb:flyway-core:11.5.0") // 데이터베이스 마이그레이션

    // === 테스트 의존성 ===
    testImplementation("org.springframework.boot:spring-boot-starter-test") // 스프링 테스트 프레임워크
    testImplementation("org.jetbrains.kotlin:kotlin-test-junit5") // Kotlin JUnit5 테스트 지원
    testImplementation("org.springframework.security:spring-security-test") // 보안 테스트 유틸리티
    testRuntimeOnly("org.junit.platform:junit-platform-launcher") // JUnit 실행기
}

kotlin {
    compilerOptions {
        freeCompilerArgs.addAll("-Xjsr305=strict")
    }
}

allOpen {
    annotation("jakarta.persistence.Entity")
    annotation("jakarta.persistence.MappedSuperclass")
    annotation("jakarta.persistence.Embeddable")
}

tasks.withType<Test> {
    useJUnitPlatform()
}
