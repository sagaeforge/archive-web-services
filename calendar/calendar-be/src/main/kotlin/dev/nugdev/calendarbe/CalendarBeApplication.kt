package dev.nugdev.calendarbe

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication
import org.springframework.data.jpa.repository.config.EnableJpaAuditing

@SpringBootApplication
@EnableJpaAuditing
class CalendarBeApplication

fun main(args: Array<String>) {
    runApplication<CalendarBeApplication>(args = args)
}
